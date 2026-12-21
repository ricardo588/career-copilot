#!/usr/bin/env python3
"""Preview and reconcile synthetic job mail offline. Never connects to Gmail."""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
from contextlib import nullcontext
from datetime import datetime
from email import policy
from email.parser import BytesHeaderParser, BytesParser
from pathlib import Path
from urllib.parse import urlsplit

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from confirmed_events import bounded_text, calendar_date, identifier, require, require_fields, unique_object
from pipeline import TRACKER_FIELDS, atomic_write_tracker, evaluate, tracker_lock, tracker_snapshot
from radar_tracker import read_tracker_bytes
from readiness import MAX_METADATA, _ensure_workspace_not_git, workspace_access
from tracker_reconciliation import canonicalize_url

LIMIT = 1024 * 1024
ADDRESS = re.compile(r'[a-z0-9._+\-]+@(?:[a-z0-9.\-]+\.example|example\.(?:com|org|net))', re.ASCII)
HEX = re.compile('[a-f0-9]{64}', re.ASCII)
DATE_TIME = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?:Z|[+-]\d{2}:\d{2})', re.ASCII)
IN_PROGRESS = ('applied', 'contact', 'recruiter_screen')
NAME = 'tracker.csv'
ACTION_LABELS = {
    'confirm_availability': {'en': 'Confirm availability', 'es': 'Confirmar disponibilidad'},
    'provide_requested_material': {'en': 'Review the requested material', 'es': 'Revisar el material solicitado'},
    'review_next_step': {'en': 'Review the requested next step', 'es': 'Revisar el siguiente paso solicitado'},
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def eligible_url(value):
    bounded_text(value, 'url')
    p = urlsplit(value)
    require(p.scheme == 'https' and isinstance(p.hostname, str) and p.hostname.endswith('.example')
            and p.netloc == p.hostname and not p.query and not p.fragment
            and re.fullmatch(r'/[A-Za-z0-9/_-]+', p.path) and '//' not in p.path
            and canonicalize_url(value) == value, 'synthetic canonical URL')
    return value


def tracker_matches(rows, url):
    found = [r for r in rows if r['canonical_url'] and canonicalize_url(r['canonical_url']) == url]
    require(len(found) <= 1, 'ambiguous tracker identity')
    return found[0] if found else None


def of_headers(blob, rules):
    h = BytesHeaderParser(policy=policy.default).parsebytes(blob)
    require(len(h.get_all('from', [])) == len(h.get_all('subject', [])) == 1, 'single sender/subject required')
    sender = h['from']
    require(not sender.defects and len(sender.addresses) == 1, 'sender header')
    address = sender.addresses[0].addr_spec.casefold()
    require(ADDRESS.fullmatch(address), 'synthetic sender required')
    subject = str(h['subject']).casefold()
    return any(('from' not in r or r['from'].casefold() == address) and
               ('subject' not in r or r['subject'].casefold() in subject) for r in rules)


def plain(part, depth=0):
    require(depth <= 10, 'MIME nesting limit')
    if part.get_content_disposition() == 'attachment' or part.get_filename() or part.get_content_maintype() == 'message':
        return []
    if part.get_content_maintype() == 'multipart':
        return [text for child in part.iter_parts() for text in plain(child, depth + 1)]
    if part.get_content_type() != 'text/plain':
        return []
    value = part.get_content()
    require(isinstance(value, str), 'plain text MIME')
    return [value]


def load_batch(batch):
    require_fields(batch, {'schema_version', 'synthetic', 'rules', 'profile', 'evaluation_rules', 'messages', 'reviews'}, 'batch fields')
    require(type(batch['schema_version']) is int and batch['schema_version'] == 1 and batch['synthetic'] is True, 'synthetic pilot input')
    rules = batch['rules']
    require(isinstance(rules, list) and 0 < len(rules) <= 20, 'rule list')
    for rule in rules:
        require(isinstance(rule, dict) and rule and rule.keys() <= {'from', 'subject'}, 'literal admission rule')
        for key, val in rule.items():
            bounded_text(val, 'rule value')
            require(key != 'from' or ADDRESS.fullmatch(val.casefold()), 'synthetic sender rule')
    require(isinstance(batch['profile'], dict) and isinstance(batch['evaluation_rules'], dict), 'fit evaluation input')
    messages = batch['messages']
    require(isinstance(messages, list) and len(messages) <= 25, 'message limit')
    seen, matched = set(), {}
    for m in messages:
        require_fields(m, {'id', 'rfc822'}, 'message envelope')
        key = identifier(m['id'], 'message id')
        require(key not in seen and isinstance(m['rfc822'], str), 'unique message id and text required')
        seen.add(key)
        blob = m['rfc822'].encode('utf-8')
        if of_headers(blob, rules):
            matched[key] = (digest(blob), plain(BytesParser(policy=policy.default).parsebytes(blob)))
    return matched


def review_rows(rows, data, as_of, lang):
    matched = load_batch(data)
    reviews = data['reviews']
    require(isinstance(reviews, list) and len(reviews) <= 50, 'local review limit')
    items, touched, reviewed = set(), set(), set()
    report = {'matched_messages': len(matched), 'changes': [], 'actions': [], 'review': [], 'external_actions': 0}
    for item in reviews:
        require_fields(item, {'message_id', 'message_sha256', 'item_id', 'excerpt', 'kind', 'details'}, 'local review fields')
        mid = identifier(item['message_id'], 'message identity')
        item_key = identifier(item['item_id'], 'item identity')
        require((mid, item_key) not in items and mid in matched, 'unique review tied to admitted message')
        items.add((mid, item_key))
        reviewed.add(mid)
        msg_hash, parts = matched[mid]
        quote = item['excerpt']
        bounded_text(quote, 'local reviewed excerpt')
        require(item['message_sha256'] == msg_hash and len(quote.strip()) >= 8 and any(quote in text for text in parts), 'review must bind exact message and plain-text evidence')
        ref = {'message_ref': msg_hash[:16], 'item_id': item_key}
        detail, kind = item['details'], item['kind']
        if kind == 'action':
            require_fields(detail, {'request', 'deadline'}, 'action review fields')
            require(detail['request'] in ACTION_LABELS, 'explicit request')
            deadline = detail['deadline']
            if deadline is not None:
                require(isinstance(deadline, str) and DATE_TIME.fullmatch(deadline), 'deadline with explicit offset')
                datetime.fromisoformat(deadline)
            report['actions'].append(dict(ref, request=detail['request'], label=ACTION_LABELS[detail['request']][lang], deadline=deadline))
            continue
        require(kind in ('alert', 'process') and isinstance(detail, dict), 'review kind')
        url = eligible_url(detail.get('url'))
        require(url not in touched, 'overlapping tracker changes; review separately')
        touched.add(url)
        row = tracker_matches(rows, url)
        if kind == 'alert':
            require_fields(detail, {'url', 'company', 'role', 'location', 'seniority', 'requirements', 'date_posted', 'verified_on'}, 'alert review fields')
            for key in ('company', 'role', 'location', 'seniority'):
                val = detail[key]
                bounded_text(val, 'reviewed vacancy field')
                require(val == val.strip() and val[0] not in '=+@-', 'reviewed vacancy field')
            requirements = detail['requirements']
            require(isinstance(requirements, list) and len(requirements) <= 25, 'requirements')
            for value in requirements:
                bounded_text(value, 'requirement')
            posted = calendar_date(detail['date_posted'], 'posting date')
            verified = calendar_date(detail['verified_on'], 'verification date')
            require(posted <= verified == as_of, 'alert must be confirmed current for this preview date')
            vacancy = {'title': detail['role'], 'company': detail['company'], 'location': detail['location'],
                       'status': 'open', 'seniority': detail['seniority'], 'requirements': requirements,
                       'date_posted': detail['date_posted'], 'canonical_url': url}
            fit = evaluate(data['profile'], data['evaluation_rules'], vacancy, as_of)['recommendation']
            if fit != 'High' or row is not None:
                report['review'].append(dict(ref, reason='existing_identity' if row else 'fit_not_high'))
                continue
            local_id = 'inbox-' + digest(url.encode())[:24]
            require(not any(r['id'] == local_id for r in rows), 'tracker id collision')
            new = dict.fromkeys(TRACKER_FIELDS, '')
            new.update(id=local_id, company=detail['company'], role=detail['role'], location=detail['location'],
                       date_posted=detail['date_posted'], date_discovered=as_of.isoformat(), status='identified',
                       canonical_url=url, source='synthetic_inbox', fit_recommendation='High', vacancy_last_verified=as_of.isoformat())
            rows.append(new)
            report['changes'].append(dict(ref, before=None, after=new.copy()))
        else:
            require_fields(detail, {'url', 'tracker_id', 'fact', 'observed_on', 'authority'}, 'process review fields')
            identity = identifier(detail['tracker_id'], 'tracker id')
            observed = calendar_date(detail['observed_on'], 'observed date')
            require(detail['authority'] == 'confirmed_by_local_reviewer' and detail['fact'] == 'interview_scheduled'
                    and observed == as_of, 'current locally confirmed process fact')
            if row is None or row['id'] != identity:
                report['review'].append(dict(ref, reason='identity_unresolved'))
            elif row['status'] not in IN_PROGRESS:
                report['review'].append(dict(ref, reason='already_reflected_or_not_eligible'))
            else:
                report['changes'].append(dict(ref, id=identity, canonical_url=url, before={'status': row['status']}, after={'status': 'interview'}))
                row['status'] = 'interview'
    report['review'].extend({'message_ref': pair[0][:16], 'reason': 'local_review_needed'}
                            for key, pair in matched.items() if key not in reviewed)
    return report


def run(ws, data, args, as_of):
    with ws.parent(NAME) as (fd, name), (tracker_lock(ws.root, fd) if args.apply_sha256 else nullcontext()):
        raw = read_tracker_bytes(fd, name)
        rows, fields = tracker_snapshot(raw.decode('utf-8-sig'))
        require(fields == TRACKER_FIELDS, 'pilot requires current tracker schema; no implicit migration')
        # Refuse a live tracker: every existing row needs an inert synthetic URL.
        for row in rows:
            eligible_url(row['canonical_url'])
        report = review_rows(rows, data, as_of, args.lang)
        buffer = io.StringIO(newline='')
        writer = csv.DictWriter(buffer, fieldnames=TRACKER_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
        planned = buffer.getvalue().encode('utf-8')
        require(len(planned) <= MAX_METADATA, 'tracker size')
        info = os.fstat(fd)
        token = digest(encoded(['career-copilot-synthetic-inbox-v1', str(ws.root / NAME), info.st_dev,
                                info.st_ino, digest(raw), digest(encoded(data)), as_of.isoformat(), report['changes']]))
        applied = False
        if args.apply_sha256:
            require(args.apply_sha256 == token, 'plan changed; nothing written')
            if report['changes']:
                _ensure_workspace_not_git(fd)
                require(read_tracker_bytes(fd, name) == raw, 'tracker changed; nothing written')
                atomic_write_tracker(Path(name), rows, directory_fd=fd)
                os.fsync(fd)
                actual, actual_fields = tracker_snapshot(read_tracker_bytes(fd, name).decode('utf-8-sig'))
                require(actual == rows and actual_fields == fields, 'tracker readback mismatch')
                applied = True
        return dict(report, target=str(ws.root / NAME), plan_sha256=token, applied=applied,
                    operation='change' if report['changes'] else 'no_change')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--as-of', required=True)
    parser.add_argument('--apply-sha256')
    parser.add_argument('--lang', choices=('en', 'es'), default='en')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        require(len(raw) <= LIMIT, 'batch size')
        data = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object)
        require(args.apply_sha256 is None or HEX.fullmatch(args.apply_sha256), 'approval token')
        as_of = calendar_date(args.as_of, 'review date')
        with workspace_access(args.workspace) as ws:
            require(ws is not None, 'existing private workspace required')
            result = run(ws, data, args, as_of)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, TypeError, KeyError, RecursionError, AttributeError, csv.Error, LookupError):
        print('Entrada inválida o plan desactualizado.' if args.lang == 'es' else
              'Invalid input, unsafe workspace, or stale plan.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
