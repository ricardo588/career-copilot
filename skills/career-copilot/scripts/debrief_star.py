#!/usr/bin/env python3
"""Resume interview evidence gaps and explicitly resolve them in a private workspace."""
import argparse
from contextlib import nullcontext
import csv
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from confirmed_events import bounded_text, calendar_date, identifier, require, require_fields, unique_object
from factual_close import atomic_save, decode, encode, LIMIT
from pipeline import DEBRIEF_OUTCOMES, tracker_lock, tracker_snapshot
from readiness import MAX_METADATA, _ensure_workspace_not_git, workspace_access
from story_bank import _validate_story
from story_capture import build_capture_proposal, confirm_capture_proposal

PENDING = 'debrief-star.json'
BANK = 'stories.jsonl'
PROVENANCE = 'debrief_star'
NOTES = {'en': 'Private only. No interview status, application, CV, or external action is changed.',
         'es': 'Sólo local y privado. No cambia entrevista, postulación ni CV, ni realiza acciones externas.'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_snapshot(fd, name, limit, *, optional=False, private=False):
    try:
        file_fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    except FileNotFoundError:
        if optional:
            return None, None
        raise
    with os.fdopen(file_fd, 'rb') as handle:
        meta = os.fstat(handle.fileno())
        require(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1 and meta.st_uid == os.getuid(), 'local regular file')
        require(not private or meta.st_mode & 0o077 == 0, 'private file permissions')
        data = handle.read(limit + 1)
        require(len(data) <= limit, 'file size')
        return data, (meta.st_dev, meta.st_ino, meta.st_mtime_ns, meta.st_ctime_ns)


def strict_text(value):
    bounded_text(value, 'plain candidate-supplied text')
    require(value == value.strip(), 'trimmed text')
    return value


def seed(record):
    return [record['opportunity_id'], record['round_id'], record['interview_on'],
            ' '.join(record['question'].split()).casefold()]


def pending_id(record):
    return 'gap-' + sha(encode(seed(record)))[:24]


def pending_records(raw):
    data = {'schema_version': 1, 'items': []} if raw is None else decode(raw)
    require_fields(data, {'schema_version', 'items'}, 'pending ledger')
    require(type(data['schema_version']) is int and data['schema_version'] == 1, 'ledger version')
    items = data['items']
    if not isinstance(items, list) or len(items) > 250:
        raise ValueError('ledger length')
    out = {}
    for item in items:
        require_fields(item, {'id', 'opportunity_id', 'round_id', 'interview_on', 'debrief', 'question', 'resolution'}, 'pending fields')
        identifier(item['opportunity_id'], 'opportunity ID')
        identifier(item['round_id'], 'round ID')
        require(calendar_date(item['interview_on'], 'interview date') <= date.today(), 'past interview date')
        strict_text(item['debrief'])
        strict_text(item['question'])
        key = item['id']
        require(key == pending_id(item) and key not in out, 'unique pending identity')
        r = item['resolution']
        if r is not None:
            if isinstance(r, dict) and r.get('kind') == 'existing_story':
                require_fields(r, {'kind', 'story_id'}, 'link fields')
                identifier(r['story_id'], 'story ID')
            else:
                require_fields(r, {'kind', 'reason'}, 'close fields')
                require(r['kind'] == 'closed_without_story', 'close kind')
                strict_text(r['reason'])
        out[key] = item
    return out


def bank_records(raw):
    out = {}
    for line in (raw or b'').decode('utf-8').split('\n'):
        if not line.strip():
            continue
        story = json.loads(line, object_pairs_hook=unique_object)
        require(isinstance(story, dict), 'story record')
        key = identifier(story.get('id'), 'story ID')
        require(key not in out, 'duplicate story')
        _validate_story(story)
        out[key] = story
    return out


def reusable(story):
    if not story or story.get('user_confirmed') is not True:
        return False
    normalized = _validate_story(story)
    return (normalized['confidentiality'] in {'shareable', 'candidate_private'}
            and bool(normalized['context'] and normalized['challenge'] and normalized['actions'] and normalized['results']['facts'])
            and normalized['provenance'].get('source_kind') != 'legacy_profile')


def linked_story(story):
    canonical = _validate_story(story)
    return {k: canonical[k] for k in ('id', 'title', 'user_confirmed')} | {'snapshot_sha256': sha(encode(story))}


def current(record, bank):
    resolution = record['resolution']
    new = [story for story in bank.values()
           if story.get('provenance', {}).get('source_kind') == PROVENANCE
           and story['provenance'].get('pending_id') == record['id']]
    require(len(new) <= 1 and not (new and resolution), 'conflicting resolution')
    if new:
        require(reusable(new[0]) and new[0]['provenance'].get('pending_sha256') == sha(encode(record)), 'invalid confirmed link')
        return record | {'status': 'resolved_new_story', 'story_id': new[0]['id']}
    if resolution is None:
        return record | {'status': 'pending'}
    if resolution['kind'] == 'existing_story':
        key = resolution['story_id']
        return record | {'status': 'resolved_existing_story' if reusable(bank.get(key)) else 'linked_story_unavailable', 'story_id': key}
    return record | {'status': 'closed_without_story'}


def source_gap(ws, value):
    require_fields(value, {'debrief', 'question'}, 'select one debrief question')
    path = strict_text(value['debrief'])
    rel = ws.inside(path)
    require(not Path(path).is_absolute() and str(rel) == path and rel.suffix == '.json' and rel.name != PENDING,
            'relative private debrief JSON')
    with ws.parent(path) as (fd, leaf):
        snapshot = file_snapshot(fd, leaf, LIMIT, private=True)
    raw = snapshot[0]
    require(raw is not None, 'existing debrief')
    document = decode(raw)
    require(isinstance(document, dict) and document.get('outcome') in DEBRIEF_OUTCOMES, 'debrief outcome')
    opportunity = identifier(document['opportunity_id'], 'opportunity ID')
    round_id = identifier(document['round_id'], 'round ID')
    on = document['interview_on']
    require(calendar_date(on, 'interview date') <= date.today(), 'past interview date')
    gaps = document['star_gaps']
    require(isinstance(gaps, list) and 1 <= len(gaps) <= 24, 'candidate evidence gaps')
    for gap in gaps:
        strict_text(gap)
    question = strict_text(value['question'])
    require(gaps.count(question) == 1, 'selected exact evidence gap')
    tracker = 'tracker.csv'
    with ws.parent(tracker) as (fd, leaf):
        tracked = file_snapshot(fd, leaf, MAX_METADATA)
    tracked_raw = tracked[0]
    if tracked_raw is None:
        raise ValueError('existing tracker')
    rows, _ = tracker_snapshot(tracked_raw.decode('utf-8-sig'))
    require(any(r['id'] == opportunity for r in rows), 'known tracked opportunity')
    record = {'opportunity_id': opportunity, 'round_id': round_id, 'interview_on': on,
              'debrief': path, 'question': question, 'resolution': None}
    record['id'] = pending_id(record)
    return record, {path: snapshot, tracker: tracked}


def proposed_story(request, record, *, complete):
    require_fields(request, {'title', 'context', 'challenge', 'actions', 'results', 'evidence_reference'}, 'candidate story fields')
    strict_text(request['title'])
    for k in ('context', 'challenge', 'evidence_reference'):
        if complete or request[k] != '':
            strict_text(request[k])
    require_fields(request['results'], {'facts', 'unknowns'}, 'story results fields')
    for values, minimum in ((request['actions'], int(complete)), (request['results']['facts'], int(complete)), (request['results']['unknowns'], 0)):
        require(isinstance(values, list) and minimum <= len(values) <= 12, 'bounded story facts')
        for text in values:
            strict_text(text)
    capture = build_capture_proposal({k: request[k] for k in ('title', 'context', 'challenge', 'actions', 'results')})
    entry = capture['story']
    entry['id'] = 'story-' + sha(encode([PROVENANCE, record['id'], request['title']]))[:24]
    entry['provenance'].update(source_kind=PROVENANCE, pending_id=record['id'], pending_sha256=sha(encode(record)))
    if request['evidence_reference']:
        entry['evidence_sources'] = [{'kind': 'candidate_attestation', 'label': 'Private evidence reference',
                                      'reference': request['evidence_reference'], 'confirmed_by_user': False}]
    return capture


def confirmed_record(capture):
    confirmed = confirm_capture_proposal(capture, True)
    confirmed['evidence_sources'][0]['confirmed_by_user'] = True
    return _validate_story(confirmed)


def run(ws, args, value):
    applying = args.apply_sha256 is not None
    with ws.parent(PENDING) as (fd, leaf), (tracker_lock(ws.root, fd) if applying else nullcontext()):
        ledger = file_snapshot(fd, leaf, LIMIT, optional=True, private=True)
        bank_file = file_snapshot(fd, BANK, MAX_METADATA, optional=True, private=True)
        records = pending_records(ledger[0])
        bank = bank_records(bank_file[0])
        statuses = {key: current(r, bank) for key, r in records.items()}
        report = {'note': NOTES[args.lang], 'external_actions': 0, 'applied': False,
                  'pending_writes': 0, 'story_writes': 0}
        if args.mode == 'view':
            wanted = args.pending_id
            require(wanted is None or identifier(wanted, 'pending ID') in records, 'existing pending')
            if args.opportunity_id is not None:
                identifier(args.opportunity_id, 'opportunity ID')
            return report | {'records': [statuses[key] for key in sorted(statuses) if wanted in (None, key)
                                         and args.opportunity_id in (None, statuses[key]['opportunity_id'])]}

        checks = {}
        new_story = None
        if args.mode == 'record':
            record, checks = source_gap(ws, value)
            key = record['id']
            before = statuses.get(key)
            if before is not None:
                return report | {'status': 'no_change', 'before': before, 'after': before, 'plan_sha256': None}
        else:
            mode_field = {'link': 'story_id', 'close': 'reason', 'draft': 'capture', 'confirm-story': 'capture'}[args.mode]
            require_fields(value, {'pending_id', mode_field}, 'record operation fields')
            key = identifier(value['pending_id'], 'pending ID')
            before = statuses[key]
            require(before['status'] == 'pending', 'pending is not open')
            record = dict(records[key])
            if args.mode == 'link':
                sid = identifier(value['story_id'], 'story ID')
                require(reusable(bank.get(sid)), 'confirmed complete story required')
                record['resolution'] = {'kind': 'existing_story', 'story_id': sid}
                report['story'] = linked_story(bank[sid])
            elif args.mode == 'close':
                record['resolution'] = {'kind': 'closed_without_story', 'reason': strict_text(value['reason'])}
            else:
                capture = proposed_story(value['capture'], record, complete=args.mode == 'confirm-story')
                draft = capture['story']
                if args.mode == 'draft':
                    missing = [k for k, v in (('context', draft['context']), ('challenge', draft['challenge']),
                                              ('actions', draft['actions']), ('results.facts', draft['results']['facts']),
                                              ('evidence_reference', draft['evidence_sources'])) if not v]
                    return report | {'status': 'draft_only', 'pending': before, 'story': draft,
                                     'missing': missing, 'plan_sha256': None}
                require(draft['id'] not in bank, 'existing story ID')
                new_story = confirmed_record(capture)  # expected bytes, not written or authorized by preview
                report['story'] = draft

        target = BANK if new_story is not None else PENDING
        if new_story is not None:
            base = bank_file[0] or b''
            payload = base + (b'\n' if base and not base.endswith(b'\n') else b'') + encode(new_story) + b'\n'
            require(len(payload) <= MAX_METADATA, 'story bank size')
            after = current(record, bank_records(payload))
        else:
            records[key] = record
            payload = encode({'schema_version': 1, 'items': list(records.values())}) + b'\n'
            pending_records(payload)
            after = current(record, bank)
        snapshots = {PENDING: ledger, BANK: bank_file} | checks
        snapshot_signatures = {k: [sha(v[0]) if v[0] is not None else None, v[1]] for k, v in snapshots.items()}
        info = os.fstat(fd)
        plan = sha(encode([PROVENANCE, 1, args.mode, str(ws.root), info.st_dev, info.st_ino,
                           snapshot_signatures, before, after, sha(payload), value]))
        report.update(status='preview_only', before=before, after=after, plan_sha256=plan, target=target)
        if not applying:
            return report
        require(args.apply_sha256 == plan, 'stale approval')
        _ensure_workspace_not_git(fd)
        for name, snap in snapshots.items():
            with ws.parent(name) as (parent, filename):
                priv = name != 'tracker.csv'
                limit = MAX_METADATA if name in (BANK, 'tracker.csv') else LIMIT
                require(file_snapshot(parent, filename, limit, optional=name in (PENDING, BANK), private=priv) == snap,
                        'concurrent workspace change')
        atomic_save(fd, target, payload)
        written, _ = file_snapshot(fd, target, MAX_METADATA if target == BANK else LIMIT, private=True)
        require(written == payload, 'write not verified; inspect workspace before retrying')
        return report | {'status': 'applied_verified', 'applied': True,
                         'story_writes': int(target == BANK), 'pending_writes': int(target == PENDING)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('view', 'record', 'link', 'close', 'draft', 'confirm-story'))
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--lang', choices=NOTES, default='en')
    parser.add_argument('--apply-sha256')
    parser.add_argument('--pending-id', help='Limit a read-only view to one pending item')
    parser.add_argument('--opportunity-id', help='Limit a read-only view to one tracked opportunity')
    args = parser.parse_args()
    try:
        require((args.pending_id is None and args.opportunity_id is None) or args.mode == 'view', 'filter only applies to views')
        require(args.apply_sha256 is None or (args.mode not in ('view', 'draft') and
                re.fullmatch(r'[0-9a-f]{64}', args.apply_sha256)), 'exact approval only for mutation')
        entry = decode(sys.stdin.buffer.read(LIMIT + 1)) if args.mode != 'view' else None
        with workspace_access(args.workspace) as ws:
            require(ws is not None, 'existing workspace')
            print(json.dumps(run(ws, args, entry), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError, csv.Error):
        print({'en': 'Invalid or unsafe input, unavailable record, or stale approval. If a write was attempted, check the private view before retrying.',
               'es': 'Entrada inválida o no segura, registro no disponible o aprobación desactualizada. Si intentaste guardar, verifica la vista privada antes de repetir.'}[args.lang], file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
