#!/usr/bin/env python3
"""Preview and record a manual introduction for an existing private opportunity."""
import argparse
from contextlib import nullcontext
import csv
from datetime import date
import hashlib
import json
import os
import sys
from urllib.parse import urlsplit

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from confirmed_events import bounded_text, calendar_date, require, require_fields
from factual_close import atomic_save, decode, encode, ledger_bytes, LIMIT
from pipeline import summarize_human_path, tracker_lock, tracker_snapshot
from radar_tracker import read_tracker_bytes
from readiness import _ensure_workspace_not_git, workspace_access

NAME = 'ally-introductions.json'
BASE = {'opportunity_id', 'stage', 'on'}
PROPOSAL = {'ally', 'relationship', 'bridge', 'human_path'}
SAVED = {'ally', 'relationship', 'bridge', 'source_url', 'verified_on', 'company', 'role', 'draft', 'lang'}
STEPS = {'proposed': SAVED, 'authorized': {'draft'}, 'introduced': {'evidence'},
         'responded': {'evidence'}, 'closed': {'reason'}}
NEXT = {None: {'proposed'}, 'proposed': {'authorized', 'closed'},
        'authorized': {'introduced', 'closed'}, 'introduced': {'responded', 'closed'},
        'responded': {'closed'}, 'closed': set()}
REASONS = {'candidate_declined', 'ally_declined', 'no_response', 'took_other_route'}
LANG = {
    'en': {'note': 'Manual only. No message, CV, referral, or tracker status is sent or changed.',
           'missing': 'Continue with the normal application route if no suitable ally is available.',
           'invalid': 'Invalid evidence or transition, unsafe workspace, or stale approval.'},
    'es': {'note': 'Sólo registro manual. No envía mensajes ni CV, no pide referidos ni cambia el tracker.',
           'missing': 'Si no tienes un aliado adecuado, puedes continuar por la vía normal.',
           'invalid': 'Evidencia o transición inválida, carpeta no segura o aprobación desactualizada.'},
}


def text(value, label):
    bounded_text(value, label)
    require(value.strip() == value, label)
    return value


def draft_for(lang, ally, company, role):
    if lang == 'es':
        return (f'Hola, {ally}. Estoy explorando el puesto de {role} en {company}. '
                '¿Te sentirías a gusto presentándome con alguien del equipo para entender mejor el rol? '
                'Si no te queda cómodo, no hay problema. ¡Gracias!')
    return (f'Hi {ally}, I’m exploring the {role} role at {company}. '
            'Would you feel comfortable introducing me to someone on the team so I can learn more about the role? '
            'No worries if not. Thank you!')


def proposal(entry, row, lang):
    require_fields(entry, BASE | PROPOSAL, 'proposal fields')
    name = text(entry['ally'], 'ally')
    relationship = text(entry['relationship'], 'candidate-owned relationship')
    bridge = text(entry['bridge'], 'relevance to this opportunity')
    research = entry['human_path']
    require(isinstance(research, dict) and isinstance(research.get('relationships'), list), 'explicit Human Path relationships')
    # Explicit selection only. Do not choose a suggested recruiter, fuzzy match, or legacy contact.
    matches = [r for r in research['relationships'] if isinstance(r, dict) and r.get('name') == name]
    require(len(matches) == 1, 'one named ally')
    selected = matches[0]
    require(selected.get('relationship_role') in ('contact', 'advocate', 'connector'), 'ally role')
    day = calendar_date(entry['on'], 'entry date')
    retrieved = calendar_date(research.get('retrieved_at'), 'Human Path retrieval date')
    verified = calendar_date(selected.get('freshness'), 'Human Path evidence date')
    require(verified <= retrieved <= day and (day - verified).days <= 90, 'recent dated evidence')
    company = text(row['company'], 'company')
    role = text(row['role'], 'role')
    require(row['status'].strip() != '', 'tracked opportunity, not a radar-only lead')
    result = summarize_human_path({'company': company}, {'relationships': [selected]})
    require(len(result['confirmed_paths']) == 1, 'confirmed identity and company')
    source = text(selected.get('source_url'), 'source link')
    url = urlsplit(source)
    require(url.scheme in ('https', 'http') and url.hostname and not url.username and
            not url.password and not url.query and not url.fragment and not any(c.isspace() for c in source),
            'direct source link without tracking or credentials')
    return {k: entry[k] for k in BASE} | {
        'ally': name, 'relationship': relationship, 'bridge': bridge, 'source_url': source,
        'verified_on': verified.isoformat(), 'company': company, 'role': role, 'lang': lang,
        'draft': draft_for(lang, name, company, role),
    }


def validate_event(entry, prior, proposal_entry):
    kind = entry['stage']
    require_fields(entry, BASE | STEPS[kind], 'event fields')
    day = calendar_date(entry['on'], 'entry date')
    require(day <= date.today(), 'future date')
    require(kind in NEXT[prior['stage'] if prior else None], 'out of order')
    require(prior is None or entry['on'] >= prior['on'], 'chronology')
    if kind == 'proposed':
        for field in ('ally', 'relationship', 'bridge', 'source_url', 'company', 'role'):
            text(entry[field], field)
        require(entry['lang'] in LANG and entry['draft'] == draft_for(entry['lang'], entry['ally'], entry['company'], entry['role']), 'draft or locale')
        require(0 <= (day - calendar_date(entry['verified_on'], 'evidence date')).days <= 90, 'stale evidence')
    elif kind == 'authorized':
        require(proposal_entry is not None, 'missing proposal')
        require(entry['draft'] == proposal_entry['draft'], 'approval must match exact draft')
        require((day - calendar_date(proposal_entry['verified_on'], 'evidence date')).days <= 90, 'stale evidence')
    elif kind == 'closed':
        require(entry['reason'] in REASONS, 'close reason')
        require(not (entry['reason'] == 'ally_declined' and prior and prior['stage'] in ('introduced', 'responded')),
                'cannot label an effected introduction declined')
    else:
        text(entry['evidence'], 'manual confirmation reference')


def review(data):
    require_fields(data, {'schema_version', 'events'}, 'ledger fields')
    require(type(data['schema_version']) is int and data['schema_version'] == 1, 'schema version')
    events = data['events']
    require(isinstance(events, list) and len(events) <= 250, 'ledger length')
    cases = {}
    for entry in events:
        require(isinstance(entry, dict) and entry.get('stage') in STEPS, 'event kind')
        opp = text(entry.get('opportunity_id'), 'opportunity id')
        history = cases.setdefault(opp, [])
        validate_event(entry, history[-1] if history else None, history[0] if history else None)
        history.append(entry)
    return cases


def summary(opp, history):
    if not history:
        return None
    first, last = history[0], history[-1]
    return {'opportunity_id': opp, 'stage': last['stage'], 'ally': first['ally'],
            'company': first['company'], 'role': first['role'], 'draft': first['draft'], 'history': history}


def execute(ws, args, entry):
    with ws.parent(NAME) as (fd, name), (tracker_lock(ws.root, fd) if args.apply_sha256 else nullcontext()):
        raw = ledger_bytes(fd, name)
        data = {'schema_version': 1, 'events': []} if raw is None else decode(raw)
        cases = review(data)
        out = {'external_actions': 0, 'note': LANG[args.lang]['note']}
        if entry is None:
            ids = [args.opportunity_id] if args.opportunity_id is not None else sorted(cases)
            return out | {'records': [summary(k, cases[k]) for k in ids if k in cases],
                          'fallback': LANG[args.lang]['missing']}

        require(isinstance(entry, dict) and entry.get('stage') in STEPS, 'stage')
        opp = text(entry.get('opportunity_id'), 'opportunity id')
        tracker = read_tracker_bytes(fd, 'tracker.csv')
        rows, _ = tracker_snapshot(tracker.decode('utf-8-sig'))
        row = next((r for r in rows if r['id'] == opp), None)
        if row is None:
            raise ValueError('existing opportunity ID')
        history = cases.get(opp, [])
        old = summary(opp, history)
        if entry['stage'] == 'proposed':
            entry = proposal(entry, row, args.lang)
        elif entry['stage'] == 'authorized':
            require(history and history[0]['company'] == row['company'] and history[0]['role'] == row['role'], 'opportunity changed')
        changed = not history or history[-1] != entry
        events = data['events']
        if not isinstance(events, list):
            raise ValueError('ledger events')
        new_data = {'schema_version': 1, 'events': [*events, entry]} if changed else data
        after = summary(opp, review(new_data)[opp])
        payload = encode(new_data) + b'\n'
        require(len(payload) <= LIMIT, 'ledger size')
        info = os.fstat(fd)
        plan = hashlib.sha256(encode(['ally-introductions-v1', str(ws.root), info.st_dev, info.st_ino,
                                      hashlib.sha256(tracker).hexdigest(), None if raw is None else hashlib.sha256(raw).hexdigest(),
                                      entry, changed])).hexdigest()
        if args.apply_sha256 is not None:
            require(args.apply_sha256 == plan, 'stale approval')
            if changed:
                _ensure_workspace_not_git(fd)
                require(ledger_bytes(fd, name) == raw and read_tracker_bytes(fd, 'tracker.csv') == tracker, 'workspace changed')
                atomic_save(fd, name, payload)
                require(ledger_bytes(fd, name) == payload, 'readback failed')
        applied = args.apply_sha256 is not None and changed
        return out | {'before': old, 'after': after, 'change': 'record' if changed else 'no_change',
                      'plan_sha256': plan, 'applied': applied}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('view', 'record'))
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--lang', choices=LANG, default='en')
    parser.add_argument('--apply-sha256')
    parser.add_argument('--opportunity-id', help='Limit a read-only view to one tracker ID')
    args = parser.parse_args()
    try:
        token = args.apply_sha256
        if args.opportunity_id is not None:
            require(args.mode == 'view', 'filter is for view only')
            text(args.opportunity_id, 'opportunity id')
        require(token is None or (args.mode == 'record' and len(token) == 64 and all(c in '0123456789abcdef' for c in token)), 'approval token')
        entry = decode(sys.stdin.buffer.read(LIMIT + 1)) if args.mode == 'record' else None
        require(args.mode == 'view' or isinstance(entry, dict), 'event object')
        with workspace_access(args.workspace) as ws:
            require(ws is not None, 'existing workspace')
            print(json.dumps(execute(ws, args, entry), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError, csv.Error):
        print(LANG[args.lang]['invalid'], file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
