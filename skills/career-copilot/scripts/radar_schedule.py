#!/usr/bin/env python3
"""Run a configured public Radar search at most once per due local day."""
from __future__ import annotations

import argparse
import errno
import fcntl
import hashlib
import json
import os
import plistlib
import re
import stat
import sys
from contextlib import contextmanager
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from provider_selection import _ensure_workspace_not_git
from radar_search import MAX_SETTINGS, search, settings
from radar_tracker import Invalid, calendar, encode, no_duplicate_fields, require, shape
from readiness import workspace_access

DIRECTORY = '.radar-schedule'
CONFIG = 'config.json'
STATE = 'state.json'
MAX_CONFIG = MAX_SETTINGS + 2048
MAX_STATE = 256 * 1024
POLL_SECONDS = 300
MIN_INTERVAL = timedelta(hours=20)
CLOCK = re.compile(r'(?:[01][0-9]|2[0-3]):[0-5][0-9]')
ZONE = re.compile(r'(?:UTC|[A-Za-z][A-Za-z0-9_+-]*(?:/[A-Za-z][A-Za-z0-9_+-]*){1,3})')


def read_json(raw):
    return json.loads(raw, object_pairs_hook=no_duplicate_fields)


def config(raw):
    shape(raw, ('timezone', 'time', 'weekdays', 'enabled', 'search'))
    zone = raw['timezone']
    require(isinstance(zone, str) and len(zone) <= 100 and ZONE.fullmatch(zone), 'invalid timezone; use an IANA name')
    try:
        tz = ZoneInfo(zone)
    except ZoneInfoNotFoundError:
        raise Invalid('timezone not available on this system') from None
    hour = raw['time']
    require(isinstance(hour, str) and CLOCK.fullmatch(hour), 'invalid local time; use HH:MM')
    weekdays = raw['weekdays']
    require(isinstance(weekdays, list) and 1 <= len(weekdays) <= 7
            and all(type(x) is int and 1 <= x <= 7 for x in weekdays)
            and len(set(weekdays)) == len(weekdays), 'invalid weekdays; use unique ISO days 1–7')
    require(type(raw['enabled']) is bool, 'enabled must be boolean')
    return {**raw, 'weekdays': sorted(weekdays)}, tz, settings(raw['search'])


def read_file(fd, name, size):
    try:
        src = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    except FileNotFoundError:
        return None
    with os.fdopen(src, 'rb') as handle:
        meta = os.fstat(handle.fileno())
        require(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1 and meta.st_uid == os.getuid()
                and meta.st_mode & 0o077 == 0, 'schedule files must be private, owned, regular files')
        data = handle.read(size + 1)
        require(len(data) <= size, 'schedule file exceeds size limit')
        return data


def write_file(fd, name, value, size):
    data = (encode(value) + '\n').encode('utf-8')
    require(len(data) <= size, 'schedule output exceeds size limit')
    _ensure_workspace_not_git(fd)
    temp = '.radar-' + os.urandom(16).hex() + '.tmp'
    handle = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=fd)
    try:
        with os.fdopen(handle, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, name, src_dir_fd=fd, dst_dir_fd=fd)
        os.fsync(fd)
        require(read_file(fd, name, size) == data, 'schedule write could not be verified')
    finally:
        try:
            os.unlink(temp, dir_fd=fd)
        except FileNotFoundError:
            pass


@contextmanager
def directory(ws, create=False):
    with ws.parent(DIRECTORY) as (parent, name):
        try:
            fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        except FileNotFoundError:
            if not create:
                yield None
                return
            try:
                os.mkdir(name, 0o700, dir_fd=parent)
            except FileExistsError:
                pass
            fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        try:
            metadata = os.fstat(fd)
            require(metadata.st_uid == os.getuid() and metadata.st_mode & 0o077 == 0,
                    'schedule directory must be private and owned')
            _ensure_workspace_not_git(fd)
            yield fd
        finally:
            os.close(fd)


@contextmanager
def locked(fd, wait=True):
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | (0 if wait else fcntl.LOCK_NB))
    except OSError as exc:
        if wait or exc.errno not in (errno.EAGAIN, errno.EWOULDBLOCK):
            raise
        yield False
        return
    try:
        yield True
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)


def parse_instant(value):
    require(isinstance(value, str), 'invalid scheduler timestamp')
    instant = datetime.fromisoformat(value)
    require(instant.utcoffset() == timedelta(), 'scheduler timestamp must be UTC')
    return instant


def state(raw):
    if raw is None:
        return None
    payload = read_json(raw)
    shape(payload, ('schema_version', 'local_day', 'started_at_utc', 'phase', 'latest_report'))
    require(type(payload['schema_version']) is int and payload['schema_version'] == 1, 'invalid scheduler state version')
    calendar(payload['local_day'])
    parse_instant(payload['started_at_utc'])
    require(payload['phase'] in ('started', 'finished'), 'invalid scheduler state phase')
    result = payload['latest_report']
    require(result is None or (isinstance(result, dict) and isinstance(result.get('observations'), list)), 'invalid stored search report')
    require(payload['phase'] != 'finished' or result is not None, 'finished run has no report')
    return payload


def loaded_config(fd):
    latest = read_file(fd, CONFIG, MAX_CONFIG) if fd is not None else None
    return config(read_json(latest)) if latest is not None else None


def config_digest(ws, prior, proposed):
    return hashlib.sha256(encode(['career-copilot-schedule-v1', str(ws.root), hashlib.sha256(prior).hexdigest() if prior else None, proposed]).encode()).hexdigest()


def configure(ws, proposed, approval):
    value, _, search_settings = proposed
    with directory(ws) as fd:
        prior = read_file(fd, CONFIG, MAX_CONFIG) if fd is not None else None
        digest = config_digest(ws, prior, value)
    if approval is None:
        return {'status': 'planned', 'plan_sha256': digest, 'enabled': value['enabled'],
                'timezone': value['timezone'], 'time': value['time'], 'weekdays': value['weekdays'],
                'endpoints': [b['endpoint'] for b in search_settings[0]], 'outbound_get_attempts': 0}
    require(approval == digest, 'schedule plan no longer matches; nothing written')
    with directory(ws, create=True) as fd:
        assert fd is not None
        with locked(fd):
            current = read_file(fd, CONFIG, MAX_CONFIG)
            require(approval == config_digest(ws, current, value), 'schedule plan no longer matches; nothing written')
            data = (encode(value) + '\n').encode('utf-8')
            if data != current:
                write_file(fd, CONFIG, value, MAX_CONFIG)
            return {'status': 'configured' if data != current else 'no_change', 'enabled': value['enabled'],
                    'verified_readback': True, 'outbound_get_attempts': 0}


def pause(ws):
    with directory(ws) as fd:
        if fd is None:
            return {'status': 'not_configured', 'outbound_get_attempts': 0}
        with locked(fd):
            cfg = loaded_config(fd)
            if cfg is None:
                return {'status': 'not_configured', 'outbound_get_attempts': 0}
            value = cfg[0]
            if value['enabled']:
                write_file(fd, CONFIG, {**value, 'enabled': False}, MAX_CONFIG)
            return {'status': 'paused', 'verified_readback': True, 'outbound_get_attempts': 0}


def due(value, tz, previous, now):
    local = now.astimezone(tz)
    day = local.date().isoformat()
    if not value['enabled']:
        return 'paused', day
    if local.isoweekday() not in value['weekdays'] or local.time() < time.fromisoformat(value['time']):
        return 'not_due', day
    if previous and day <= previous['local_day']:
        return 'already_claimed', day
    if previous and now - parse_instant(previous['started_at_utc']) < MIN_INTERVAL:
        return 'interval_guard', day
    return 'due', day


def tick(ws, allow_fetch, clock=None, run_search=search):
    if clock is None:
        clock = lambda: datetime.now(timezone.utc)
    result = {'status': 'not_configured', 'outbound_get_attempts': 0}
    with directory(ws) as fd:
        if fd is None:
            return result
        # Preview never claims a day, even when the schedule is due.
        if not allow_fetch:
            cfg = loaded_config(fd)
            if cfg is None:
                return result
            prior = state(read_file(fd, STATE, MAX_STATE))
            status, day = due(cfg[0], cfg[1], prior, clock())
            return {**result, 'status': status, 'local_day': day}
        with locked(fd, wait=False) as acquired:
            if not acquired:
                return {**result, 'status': 'busy'}
            cfg = loaded_config(fd)
            if cfg is None:
                return result
            prior = state(read_file(fd, STATE, MAX_STATE))
            instant = clock().astimezone(timezone.utc)
            status, day = due(cfg[0], cfg[1], prior, instant)
            if status != 'due':
                return {**result, 'status': status, 'local_day': day}
            claim = {'schema_version': 1, 'local_day': day, 'started_at_utc': instant.isoformat(timespec='seconds'),
                     'phase': 'started', 'latest_report': prior['latest_report'] if prior else None}
            write_file(fd, STATE, claim, MAX_STATE)  # Persist the claim before the first GET.
            report = run_search(cfg[2], instant.date())
            write_file(fd, STATE, {**claim, 'phase': 'finished', 'latest_report': report}, MAX_STATE)
            return {'status': 'finished', 'local_day': day, 'search_status': report['status'],
                    'outbound_get_attempts': report['outbound_get_attempts'], 'returned': report['returned']}


def inspect(ws, include_report=False):
    with directory(ws) as fd:
        cfg = loaded_config(fd)
        if cfg is None or fd is None:
            return {'status': 'not_configured'}
        prior = state(read_file(fd, STATE, MAX_STATE))
        if include_report:
            if not prior or prior['latest_report'] is None:
                return {'status': 'no_report', 'observations': []}
            return prior['latest_report']
        return {'status': 'enabled' if cfg[0]['enabled'] else 'paused',
                **{k: cfg[0][k] for k in ('timezone', 'time', 'weekdays')},
                'last_run': {k: prior[k] for k in ('local_day', 'started_at_utc', 'phase')} if prior else None,
                'report_as_of': prior['latest_report'].get('as_of') if prior and prior['latest_report'] else None}


def launchd_plist(ws):
    identifier = hashlib.sha256(str(ws.root).encode()).hexdigest()[:16]
    return plistlib.dumps({'Label': f'org.career-copilot.radar.{identifier}',
                           'ProgramArguments': [sys.executable, '-B', str(Path(__file__).resolve()),
                                                '--workspace', str(ws.root), 'tick', '--fetch'],
                           'StartInterval': POLL_SECONDS, 'RunAtLoad': True}, sort_keys=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', required=True)
    modes = parser.add_subparsers(dest='mode', required=True)
    setup = modes.add_parser('configure', help='Preview a schedule supplied on stdin; optionally apply its exact plan')
    setup.add_argument('--apply-sha256')
    runner = modes.add_parser('tick', help='Check whether the search is due; preview unless --fetch is present')
    runner.add_argument('--fetch', action='store_true')
    modes.add_parser('pause')
    modes.add_parser('status')
    modes.add_parser('report', help='Read the latest completed local search report')
    modes.add_parser('launchd-plist', help='Print a macOS LaunchAgent plist; does not register it')
    args = parser.parse_args()
    try:
        with workspace_access(args.workspace) as ws:
            if ws is None:
                raise Invalid('existing private workspace required')
            if args.mode == 'configure':
                data = sys.stdin.buffer.read(MAX_CONFIG + 1)
                require(0 < len(data) <= MAX_CONFIG, 'bounded schedule configuration required on stdin')
                output = configure(ws, config(read_json(data)), args.apply_sha256)
            elif args.mode == 'tick':
                output = tick(ws, args.fetch)
            elif args.mode == 'pause':
                output = pause(ws)
            elif args.mode == 'launchd-plist':
                sys.stdout.buffer.write(launchd_plist(ws))
                return 0
            else:
                output = inspect(ws, include_report=args.mode == 'report')
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0
    except Invalid as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        print(f'ERROR: invalid or unsafe local schedule ({type(exc).__name__})', file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
