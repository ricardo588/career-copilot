#!/usr/bin/env python3
"""Record user-supplied vacancy observations in the existing private CSV; no network."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import stat
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from pipeline import (
    RADAR_FRESH_DAYS, TERMINAL_TRACKER_STATUSES, TRACKER_FIELDS, atomic_write_tracker,
    tracker_lock, tracker_snapshot,
)
from provider_selection import SelectionError, _ensure_workspace_not_git
from readiness import MAX_METADATA, workspace_access

MAX_INPUT = 64 * 1024
MAX_SOURCES = 20
MAX_BATCH = 25
TRACKER = 'tracker.csv'
SOURCES = ('official_ats', 'company_site', 'job_board', 'recruiter_post', 'other_public')
OFFICIAL_SOURCES = SOURCES[:2]
CHECKS = ('open', 'closed', 'inaccessible')


class Invalid(ValueError):
    """Keep validation errors separate from private evidence values."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def no_duplicate_fields(items):
    result = {}
    for name, value in items:
        require(name not in result, 'duplicate JSON field')
        result[name] = value
    return result


def shape(obj, fields, optional=()):
    require(isinstance(obj, dict) and set(fields) <= obj.keys() <= set(fields) | set(optional), 'unexpected or missing input fields')


def text(value, name, max_chars=180):
    require(isinstance(value, str) and value == value.strip() and 0 < len(value) <= max_chars, name)
    require(value[0] not in '=+-@' and all(c.isprintable() for c in value), name)
    return value


def calendar(value):
    require(isinstance(value, str) and re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value), 'expected ISO date')
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise Invalid('invalid calendar date') from None


def url(value):
    require(isinstance(value, str) and 0 < len(value) <= 1500
            and all(c.isascii() and c.isprintable() and not c.isspace() and c != '\\' for c in value), 'invalid public URL')
    parsed = urlsplit(value)
    require(parsed.scheme in ('http', 'https') and parsed.hostname and '.' in parsed.hostname
            and parsed.username is None and parsed.password is None and parsed.port in (None, 80, 443), 'invalid public URL')
    # No lossy normalization; query parameters and fragments can be job identity.
    return value


def country(value):
    require(isinstance(value, str) and re.fullmatch(r'[A-Z]{2}', value), 'expected two-letter country code')
    return value


def sighting(item, as_of):
    shape(item, ('url', 'source', 'detected_on'), ('observed_official_url',))
    url(item['url'])
    require(item['source'] in SOURCES, 'unknown source kind')
    require(calendar(item['detected_on']) <= as_of, 'future detection date')
    if 'observed_official_url' in item:
        url(item['observed_official_url'])
    return item


def check_evidence(item, as_of):
    shape(item, ('url', 'checked_on', 'state'), ('issuer', 'requisition_id', 'eligible_countries', 'published_on', 'basis'))
    url(item['url'])
    require(item['state'] in CHECKS, 'unknown verification state')
    checked = calendar(item['checked_on'])
    require(checked <= as_of, 'future verification date')
    if item['state'] == 'inaccessible':
        require(set(item) == {'url', 'checked_on', 'state'}, 'inaccessible does not establish identity or dates')
    else:
        require('basis' not in item or (item['basis'] == 'public_board_listing' and item['state'] == 'open'
                and item.get('eligible_countries') is None), 'invalid listing evidence basis')
        require(isinstance(item.get('issuer'), str) and re.fullmatch(r'[a-z0-9][a-z0-9._/-]{0,119}', item['issuer']), 'missing or invalid employer-specific ATS issuer')
        text(item.get('requisition_id'), 'missing or invalid requisition ID')
        if item.get('eligible_countries') is not None:
            nations = item['eligible_countries']
            require(isinstance(nations, list) and 0 < len(nations) <= 64, 'use null for unknown eligibility')
            require(len({country(x) for x in nations}) == len(nations), 'duplicate eligible country')
            item = {**item, 'eligible_countries': sorted(nations)}
        if item.get('published_on') is not None:
            require(calendar(item['published_on']) <= checked, 'publication after verification')
        item = {**item, 'eligible_countries': item.get('eligible_countries'), 'published_on': item.get('published_on')}
    return item


def parse_entry(item, as_of):
    shape(item, ('company', 'role', 'sightings'), ('location', 'verification'))
    text(item['company'], 'company')
    text(item['role'], 'role')
    if item.get('location', '') != '':
        text(item['location'], 'location')
    sightings = item['sightings']
    require(isinstance(sightings, list) and 1 <= len(sightings) <= MAX_SOURCES, 'invalid sightings list')
    sightings = [sighting(x, as_of) for x in sightings]
    by_url = {x['url']: x for x in sightings}
    require(len(by_url) == len(sightings), 'duplicate sighting URL')
    evidence = check_evidence(item['verification'], as_of) if 'verification' in item else None
    if evidence and evidence['state'] != 'inaccessible':
        canonical = by_url.get(evidence['url'])
        require(canonical and canonical['source'] in OFFICIAL_SOURCES, 'official verification requires an exact official sighting')
        require(all(x['url'] == canonical['url'] or x.get('observed_official_url') == canonical['url'] for x in sightings),
                'sightings require an observed link to the exact official vacancy')
    else:
        require(len(sightings) == 1, 'no equivalence without official verification')
        if evidence:
            require(sightings[0]['source'] in OFFICIAL_SOURCES and sightings[0]['url'] == evidence['url'], 'inaccessible needs the exact official URL')
    return {**item, 'sightings': sightings, 'verification': evidence}


def row_evidence(row):
    if not row['radar_evidence']:
        return {'schema_version': 1, 'sources': [], 'check': None, 'last_confirmation': None}
    evidence = json.loads(row['radar_evidence'], object_pairs_hook=no_duplicate_fields)
    shape(evidence, ('schema_version', 'sources', 'check', 'last_confirmation'))
    require(type(evidence['schema_version']) is int and evidence['schema_version'] == 1, 'unknown stored evidence version')
    sources = evidence['sources']
    require(isinstance(sources, list) and 1 <= len(sources) <= MAX_SOURCES, 'invalid stored sources')
    require(len({sighting(x, date.max)['url'] for x in sources}) == len(sources), 'duplicate stored source URL')
    check, confirmation = evidence['check'], evidence['last_confirmation']
    for item in (check, confirmation):
        if item is not None:
            check_evidence(item, date.max)
            require(any(s['url'] == item['url'] and s['source'] in OFFICIAL_SOURCES for s in sources), 'stored check lacks official sighting')
    if confirmation is not None:
        require(scope(confirmation) and row['canonical_url'] == confirmation['url']
                and row['external_job_id'] == confirmation['requisition_id'], 'conflicting stored official identity')
    require(not check or check['state'] == 'inaccessible' or check == confirmation, 'inconsistent current check')
    return evidence


def scope(evidence):
    return (evidence['issuer'], evidence['requisition_id']) if evidence and evidence['state'] != 'inaccessible' else None


def identify(rows, entry):
    incoming = entry['verification']
    confirmed = scope(incoming)
    urls = {x['url'] for x in entry['sightings']}
    linked = {x['observed_official_url'] for x in entry['sightings'] if x.get('observed_official_url')}
    matches = []
    for row in rows:
        evidence = row_evidence(row)
        known = {x['url'] for x in evidence['sources']}
        if row['canonical_url']:
            known.add(row['canonical_url'])
        confirmation = evidence['last_confirmation']
        previously_linked = incoming and confirmed and any(x.get('observed_official_url') == incoming['url'] for x in evidence['sources'])
        links_to_confirmed = confirmation and confirmation['url'] in linked
        if urls & known or (confirmed and confirmed == scope(confirmation)) or previously_linked or links_to_confirmed:
            matches.append((row, evidence))
    require(len(matches) <= 1, 'conflicting tracker identities; nothing written')
    return matches[0] if matches else (None, None)


def reconcile(rows, entry):
    row, evidence = identify(rows, entry)
    before = row.copy() if row else None
    incoming = entry['verification']
    confirmed = scope(incoming)
    if row is None:
        # The first verified or potential row gets a local ID that never changes.
        token = hashlib.sha256(encode(sorted(x['url'] for x in entry['sightings'])).encode()).hexdigest()[:24]
        identity = f'radar-{token}'
        require(all(r['id'] != identity for r in rows), 'conflicting local tracker identity')
        row = dict.fromkeys(TRACKER_FIELDS, '')
        row.update(id=identity, company=entry['company'], role=entry['role'], location=entry.get('location', ''))
        evidence = row_evidence(row)
        rows.append(row)
    else:
        require(not row['company'] or entry['company'].casefold() == row['company'].casefold(), 'conflicting employer for the same identity')
    assert evidence is not None
    prior = evidence['last_confirmation']
    previous = evidence['check']
    if confirmed:
        require(not prior or scope(prior) == confirmed, 'conflicting scoped requisition')
        require(not row['canonical_url'] or row['canonical_url'] == incoming['url'], 'conflicting official vacancy URL')
        require(not row['external_job_id'] or row['external_job_id'] == incoming['requisition_id'], 'conflicting existing requisition ID')
    if incoming and incoming['state'] == 'inaccessible':
        require(not row['canonical_url'] or row['canonical_url'] == incoming['url'], 'inaccessible report must target the canonical vacancy')

    # Listing-only evidence cannot replace a same-day direct check or reopen an explicitly closed posting.
    if (incoming and confirmed and incoming.get('basis') == 'public_board_listing'
            and ((previous and incoming['checked_on'] == previous['checked_on'] and not previous.get('basis'))
                 or (prior and prior['state'] == 'closed'))):
        incoming = None
        confirmed = None

    # Preserve source provenance while accepting idempotent replays and older detections.
    sources = {x['url']: x for x in evidence['sources']}
    for item in entry['sightings']:
        existing = sources.get(item['url'])
        if existing:
            require(existing['source'] == item['source'], 'conflicting source for same URL')
            old_link = existing.get('observed_official_url')
            new_link = item.get('observed_official_url')
            require(not old_link or not new_link or old_link == new_link, 'conflicting observed official link')
            links = {'observed_official_url': old_link or new_link} if old_link or new_link else {}
            sources[item['url']] = {**existing, **links, 'detected_on': min(existing['detected_on'], item['detected_on'])}
        else:
            sources[item['url']] = item
    require(len(sources) <= MAX_SOURCES, 'source limit reached; nothing written')
    official_url = incoming['url'] if incoming and confirmed else (prior or {}).get('url')
    if official_url:
        require(all(not item.get('observed_official_url') or item['observed_official_url'] == official_url for item in sources.values()),
                'conflicting official links in stored evidence; nothing written')
    evidence['sources'] = [sources[key] for key in sorted(sources)]
    first_seen = min(s['detected_on'] for s in sources.values())
    row['date_discovered'] = min(row['date_discovered'], first_seen) if row['date_discovered'] else first_seen
    direct_check = bool(incoming and 'basis' not in incoming and incoming['state'] != 'inaccessible')
    if incoming and (not previous or incoming['checked_on'] >= previous['checked_on']):
        require(not previous or incoming['checked_on'] != previous['checked_on'] or incoming == previous
                or (direct_check and previous.get('basis') == 'public_board_listing'),
                'conflicting checks on the same day; nothing written')
        evidence['check'] = incoming
    if incoming and confirmed and (not prior or incoming['checked_on'] >= prior['checked_on']):
        require(not prior or incoming['checked_on'] != prior['checked_on'] or incoming == prior
                or (direct_check and prior.get('basis') == 'public_board_listing'),
                'conflicting confirmation on the same day; nothing written')
        evidence['last_confirmation'] = incoming
        row['canonical_url'] = incoming['url']
        row['external_job_id'] = incoming['requisition_id']
        row['source'] = sources[incoming['url']]['source']
        row['vacancy_last_verified'] = max(row['vacancy_last_verified'], incoming['checked_on'])
        if incoming.get('published_on'):
            row['date_posted'] = incoming['published_on']
    if not row['source']:
        row['source'] = sources[entry['sightings'][0]['url']]['source']
    row['radar_evidence'] = encode(evidence)
    action = 'added' if before is None else ('no_change' if row == before else 'updated_existing')
    changes = {k: {'before': (before or {}).get(k, ''), 'after': row[k]}
               for k in TRACKER_FIELDS if row[k] != (before or {}).get(k, '') and k != 'radar_evidence'}
    return {'action': action, 'id': row['id'], 'changes': changes,
            'evidence_before': row_evidence(before) if before else None, 'evidence_after': evidence}


def list_view(rows, as_of, market, requested):
    result = []
    for row in rows:
        evidence = row_evidence(row)
        check = evidence['check']
        checked = calendar(check['checked_on']) if check else None
        if not check or checked > as_of:
            state = 'unverified'
        elif check['state'] == 'inaccessible':
            state = 'inaccessible'
        elif check['state'] == 'closed':
            state = 'closed_verified'
        else:
            state = 'open_verified' if (as_of - checked).days <= RADAR_FRESH_DAYS else 'stale'
        countries = check.get('eligible_countries') if state == 'open_verified' else None
        eligibility = 'unknown' if market is None or countries is None else ('eligible' if market in countries else 'ineligible')
        if requested == 'potential' and state not in ('unverified', 'inaccessible', 'stale'):
            continue
        if requested == 'verified' and state != 'open_verified':
            continue
        if requested == 'in_process' and (not row['status'].strip() or row['status'].strip().casefold() in TERMINAL_TRACKER_STATUSES):
            continue
        result.append({k: row[k] for k in ('id', 'company', 'role', 'location', 'status', 'date_discovered', 'date_posted', 'canonical_url')}
                      | {'verification': state, 'eligibility': eligibility, 'evidence': evidence})
    return {'view': requested, 'as_of': as_of.isoformat(), 'country': market, 'read_only': True, 'count': len(result), 'rows': result}


def read_tracker_bytes(fd, name):
    descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    with os.fdopen(descriptor, 'rb') as handle:
        info = os.fstat(handle.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'tracker must be a private regular file')
        raw = handle.read(MAX_METADATA + 1)
        require(len(raw) <= MAX_METADATA, 'tracker size limit')
        return raw


def record(ws, args, entries, as_of):
    def plan(fd, name):
        snapshot = read_tracker_bytes(fd, name)
        rows, fields = tracker_snapshot(snapshot.decode('utf-8-sig'))
        changes = [reconcile(rows, entry) for entry in entries]
        delta = changes[0] if args.mode == 'record' else {'changes': changes, 'count': len(changes)}
        migrate = fields != TRACKER_FIELDS
        digest = hashlib.sha256(snapshot).hexdigest()
        sha = hashlib.sha256(encode(['career-copilot-radar-v2', args.mode, str(ws.root), digest, as_of.isoformat(), entries, delta, migrate]).encode()).hexdigest()
        changed = migrate or any(x['action'] != 'no_change' for x in changes)
        return rows, delta, migrate, sha, snapshot, changed

    if args.apply_sha256 is None:
        with ws.parent(TRACKER) as (fd, name):
            _, delta, migrate, sha, _, _ = plan(fd, name)
        return {**delta, 'migration': migrate, 'plan_sha256': sha, 'applied': False, 'external_actions': 0}
    with ws.parent(TRACKER) as (fd, name), tracker_lock(ws.root, fd):
        rows, delta, migrate, sha, snapshot, changed = plan(fd, name)
        require(args.apply_sha256 == sha, 'plan no longer matches input or tracker snapshot; nothing written')
        if changed:
            # The prospective CSV must remain readable by the same bounded workspace reader.
            buffer = io.StringIO(newline='')
            writer = csv.DictWriter(buffer, fieldnames=TRACKER_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
            require(len(buffer.getvalue().encode()) <= MAX_METADATA, 'tracker size limit; nothing written')
            require(read_tracker_bytes(fd, name) == snapshot, 'tracker changed before write; nothing written')
            _ensure_workspace_not_git(fd)
            atomic_write_tracker(Path(name), rows, directory_fd=fd)
        actual, actual_fields = tracker_snapshot(read_tracker_bytes(fd, name).decode('utf-8-sig'))
        require(actual == rows and actual_fields == TRACKER_FIELDS, 'tracker readback verification failed')
        return {**delta, 'migration': migrate, 'plan_sha256': sha, 'applied': changed, 'verified_readback': True, 'external_actions': 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', required=True, help='Existing private workspace with tracker.csv')
    parser.add_argument('--as-of', required=True, help='ISO calendar date')
    modes = parser.add_subparsers(dest='mode', required=True)
    write = modes.add_parser('record', help='Read one vacancy observation bundle from stdin')
    write.add_argument('--apply-sha256', help='Apply only the exact previously previewed plan')
    batch = modes.add_parser('record-batch', help='Preview or apply an atomic batch of observations from stdin')
    batch.add_argument('--apply-sha256', help='Apply only the exact previously previewed batch')
    view = modes.add_parser('view', help='Read a filtered view of the same CSV')
    view.add_argument('--filter', choices=('all', 'potential', 'verified', 'in_process'), default='all')
    view.add_argument('--country', help='Compare with a stated country code, e.g. MX')
    args = parser.parse_args()
    try:
        as_of = calendar(args.as_of)
        entries = []
        if args.mode in ('record', 'record-batch'):
            raw = sys.stdin.buffer.read(MAX_INPUT + 1)
            require(0 < len(raw) <= MAX_INPUT, 'stdin observations required within size limit')
            payload = json.loads(raw, object_pairs_hook=no_duplicate_fields)
            if args.mode == 'record-batch':
                shape(payload, ('observations',))
                items = payload['observations']
                require(isinstance(items, list) and 1 <= len(items) <= MAX_BATCH, 'invalid observation batch size')
            else:
                items = [payload]
            entries = [parse_entry(item, as_of) for item in items]
        with workspace_access(args.workspace) as ws:
            if ws is None:
                raise Invalid('existing private tracker workspace required')
            if args.mode in ('record', 'record-batch'):
                result = record(ws, args, entries, as_of)
            else:
                rows, _ = tracker_snapshot(ws.read(TRACKER))
                result = list_view(rows, as_of, country(args.country) if args.country else None, args.filter)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Invalid as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
    except (OSError, ValueError, KeyError, TypeError, RecursionError, csv.Error, SelectionError) as exc:
        # Do not print private paths, malformed values or input lines.
        print(f'ERROR: invalid or unsafe local tracker/input ({type(exc).__name__})', file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
