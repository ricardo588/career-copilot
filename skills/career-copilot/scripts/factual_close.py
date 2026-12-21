#!/usr/bin/env python3
"""Review and explicitly record local, dated job-search milestones."""
import argparse
import hashlib
import json
import os
import secrets
import stat
import sys
from contextlib import nullcontext
from datetime import date

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from confirmed_events import (EVIDENCE_KINDS, bounded_text, calendar_date,
                              identifier, require, require_fields, unique_object)
from pipeline import tracker_lock
from readiness import _ensure_workspace_not_git, workspace_access

NAME = 'factual-close.json'
KINDS = ('offer_received', 'offer_accepted', 'start_planned', 'employment_started')
SEQUENCE = ('offer_received', 'offer_accepted', 'employment_started')
FIELDS = {'opportunity_id', 'milestone', 'date', 'confirmed_on', 'evidence', 'supersedes'}
LIMIT = 128 * 1024
EMPTY = {'schema_version': 1, 'entries': []}


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


def decode(raw):
    require(len(raw) <= LIMIT, 'input size')
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object)


def ledger_bytes(fd, name):
    try:
        handle = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    except FileNotFoundError:
        return None
    with os.fdopen(handle, 'rb') as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'private regular file')
        return stream.read(LIMIT + 1)


def entry_valid(e):
    require_fields(e, FIELDS, 'entry fields')
    identifier(e['opportunity_id'], 'opportunity id')
    kind = e['milestone']
    require(kind in KINDS, 'milestone')
    occurred, known = calendar_date(e['date'], 'date'), calendar_date(e['confirmed_on'], 'confirmed date')
    require(kind == 'start_planned' or occurred <= known, 'non-planned milestone cannot be future at confirmation')
    require(e['supersedes'] is None or (type(e['supersedes']) is int and e['supersedes'] > 0), 'revision')
    evidence = e['evidence']
    require_fields(evidence, {'kind', 'reference'}, 'evidence fields')
    require(evidence['kind'] in EVIDENCE_KINDS, 'evidence kind')
    bounded_text(evidence['reference'], 'local evidence reference')


def review(data):
    require_fields(data, {'schema_version', 'entries'}, 'history fields')
    require(type(data['schema_version']) is int and data['schema_version'] == 1, 'schema version')
    entries = data['entries']
    require(isinstance(entries, list) and len(entries) <= 250, 'history size')
    current = {}
    last_known = {}
    for revision, e in enumerate(entries, 1):
        entry_valid(e)
        opp = e['opportunity_id']
        known = e['confirmed_on']
        require(known >= last_known.get(opp, known), 'confirmation chronology')
        last_known[opp] = known
        key = (opp, e['milestone'])
        prior = current.get(key)
        require(e['supersedes'] == (prior['revision'] if prior else None), 'supersedes must name current revision')
        current[key] = dict(e, revision=revision)
        dates = [current[(opp, k)]['date'] for k in SEQUENCE if (opp, k) in current]
        require(dates == sorted(dates), 'observed milestone chronology')
    return entries


def view(entries, cutoff=None):
    history = [dict(e, revision=i) for i, e in enumerate(entries, 1) if cutoff is None or e['confirmed_on'] <= cutoff]
    current = {(e['opportunity_id'], e['milestone']): e for e in history}
    return {'as_of': cutoff, 'history': history, 'current': [current[k] for k in sorted(current)]}


def atomic_save(fd, name, payload):
    tmp = f'.{name}.{secrets.token_hex(12)}.tmp'
    out = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd)
    try:
        with os.fdopen(out, 'wb') as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, name, src_dir_fd=fd, dst_dir_fd=fd)
        os.fsync(fd)
    finally:
        try:
            os.unlink(tmp, dir_fd=fd)
        except FileNotFoundError:
            pass


def run(ws, args, entry):
    with ws.parent(NAME) as (fd, name), (tracker_lock(ws.root, fd) if args.apply_sha256 else nullcontext()):
        raw = ledger_bytes(fd, name)
        entries = review(EMPTY if raw is None else decode(raw))
        if args.mode == 'view':
            return view(entries, args.as_of)
        current = next((e for e in reversed(entries) if (e['opportunity_id'], e['milestone']) ==
                        (entry['opportunity_id'], entry['milestone'])), None)
        changed = current != entry
        data = {'schema_version': 1, 'entries': entries + ([entry] if changed else [])}
        after = review(data)
        payload = encode(data) + b'\n'
        require(len(payload) <= LIMIT, 'history size')
        snapshot = None if raw is None else hashlib.sha256(raw).hexdigest()
        info = os.fstat(fd)
        plan = hashlib.sha256(encode(['career-copilot-factual-close-v1', str(ws.root / NAME),
                                      info.st_dev, info.st_ino, snapshot, entry, changed])).hexdigest()
        applied = False
        if args.apply_sha256:
            require(args.apply_sha256 == plan, 'plan changed; nothing written')
            if changed:
                _ensure_workspace_not_git(fd)
                require(ledger_bytes(fd, name) == raw, 'history changed; nothing written')
                atomic_save(fd, name, payload)
                require(ledger_bytes(fd, name) == payload, 'readback mismatch')
                applied = True
        return {'target': str(ws.root / NAME), 'before': view(entries), 'after': view(after),
                'plan_sha256': plan, 'change': 'record' if changed else 'no_change', 'applied': applied,
                'external_actions': 0}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('view', 'record'))
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--apply-sha256')
    parser.add_argument('--as-of')
    parser.add_argument('--lang', choices=('en', 'es'), default='en')
    args = parser.parse_args(argv)
    try:
        require(not (args.mode == 'view' and args.apply_sha256 is not None), 'view does not apply')
        require(not (args.mode == 'record' and args.as_of is not None), 'cutoff is for view only')
        require(args.apply_sha256 is None or (len(args.apply_sha256) == 64 and
                all(c in '0123456789abcdef' for c in args.apply_sha256)), 'approval token')
        if args.as_of is not None:
            calendar_date(args.as_of, 'cutoff')
        entry = None
        if args.mode == 'record':
            entry = decode(sys.stdin.buffer.read(LIMIT + 1))
            entry_valid(entry)
            require(calendar_date(entry['confirmed_on'], 'confirmed date') <= date.today(), 'confirmation cannot be future')
        with workspace_access(args.workspace) as ws:
            require(ws is not None, 'existing private workspace required')
            result = run(ws, args, entry)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, TypeError, RecursionError):
        print('Entrada inválida o plan desactualizado.' if args.lang == 'es' else
              'Invalid input, unsafe workspace, or stale plan.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
