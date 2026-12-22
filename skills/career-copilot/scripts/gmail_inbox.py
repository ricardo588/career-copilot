#!/usr/bin/env python3
"""Read Gmail with consent; review and apply selected changes to a local tracker offline."""
import argparse
import base64
from contextlib import nullcontext
import csv
from datetime import datetime, timedelta, timezone
from email import policy
from email.parser import HeaderParser
import json
from html.parser import HTMLParser
from importlib import import_module
import io
import os
from pathlib import Path
import re
import selectors
import signal
import shutil
import stat
import subprocess
import sys
import time
import unicodedata

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from confirmed_events import calendar_date, require, require_fields, unique_object
from gmail_inbox_pilot import ACTION_LABELS, DATE_TIME, IN_PROGRESS, digest, encoded, tracker_matches
from pipeline import TRACKER_FIELDS, atomic_write_tracker, evaluate, tracker_lock, tracker_snapshot
from radar_tracker import read_tracker_bytes
from readiness import MAX_METADATA, _ensure_workspace_not_git, workspace_access
from tracker_reconciliation import canonicalize_url
from urllib.parse import urlsplit

ADDR = re.compile(r'[a-z0-9._+\-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+', re.ASCII)
MID = re.compile(r'[0-9a-f]{1,64}', re.ASCII)
SUBJECT = re.compile(r'[\w .,@+\-–—!?áéíóúüñÁÉÍÓÚÜÑ]{3,120}')
LIM = 1024 * 1024
TEXT = 12_000
SCOPE = 'https://www.googleapis.com/auth/gmail.readonly'
IDENTITY_SCOPES = {'openid', 'email', 'profile', 'https://www.googleapis.com/auth/userinfo.email',
                   'https://www.googleapis.com/auth/userinfo.profile'}


class InboxError(ValueError):
    pass


def obj(raw):
    result = json.loads(raw, object_pairs_hook=unique_object)
    require(isinstance(result, dict), 'JSON object')
    return result


def read_json(stream):
    data = stream.read(LIM + 1)
    require(len(data) <= LIM, 'JSON size limit')
    return obj(data)


def normalize(value):
    return unicodedata.normalize('NFC', value).casefold()


def address(value):
    require(isinstance(value, str) and ADDR.fullmatch(value.casefold()), 'exact email address')
    return value.casefold()


def rules_for(data):
    require_fields(data, {'account', 'rules', 'days', 'limit'}, 'config fields')
    account = address(data['account'])
    days, limit = data['days'], data['limit']
    require(type(days) is int and 1 <= days <= 14 and type(limit) is int and 1 <= limit <= 12, 'bounded window')
    rules = data['rules']
    require(isinstance(rules, list) and 1 <= len(rules) <= 8, 'explicit admission rules')
    for rule in rules:
        require(isinstance(rule, dict) and rule and rule.keys() <= {'from', 'subject'}, 'invalid admission rule')
        if 'from' in rule:
            address(rule['from'])
        if 'subject' in rule:
            s = rule['subject']
            require(isinstance(s, str) and SUBJECT.fullmatch(s) and s.strip() == s and any(c.isalnum() for c in s), 'literal subject phrase')
    return account, rules, days, limit


def config_plan(data, now):
    account, rules, days, limit = rules_for(data)
    end = int(now.timestamp()) + 1
    start = int((now - timedelta(days=days)).timestamp())
    ors = []
    for rule in rules:
        terms = []
        if 'from' in rule:
            terms.append('from:' + address(rule['from']))
        if 'subject' in rule:
            terms.append('subject:"' + rule['subject'] + '"')
        ors.append('(' + ' '.join(terms) + ')')
    q = f'after:{start} before:{end} ' + '{' + ' '.join(ors) + '}'
    return account, rules, limit, start, end, q


class Gws:
    def __init__(self, config):
        executable = shutil.which('gws')
        if executable is None:
            raise InboxError('gws_missing')
        with workspace_access(config) as auth:
            if auth is None:
                raise InboxError('oauth_setup_required')
            p = auth.root
            meta = os.fstat(auth.fd)
            require(meta.st_uid == os.getuid() and meta.st_mode & 0o077 == 0, 'private OAuth directory')
            require(not os.path.lexists('/.env'), 'unexpected environment file')
            require(not any(os.path.lexists(p / name) for name in ('credentials.json', '.config', 'no-adc')),
                    'no plaintext or inherited OAuth credentials')
            try:
                cred = os.stat('credentials.enc', dir_fd=auth.fd, follow_symlinks=False)
            except FileNotFoundError:
                raise InboxError('oauth_setup_required') from None
            require(stat.S_ISREG(cred.st_mode) and cred.st_uid == os.getuid() and cred.st_nlink == 1 and cred.st_mode & 0o077 == 0,
                    'dedicated private encrypted OAuth credentials')
            self.path = p
        # Keep the user's HOME for gws's OS keyring. Pin the dedicated gws files and
        # make ADC fallback fail closed if the encrypted OAuth file cannot be loaded.
        self.env = {'HOME': str(Path.home()), 'XDG_CONFIG_HOME': str(self.path),
                    'GOOGLE_WORKSPACE_CLI_CONFIG_DIR': str(self.path),
                    'GOOGLE_APPLICATION_CREDENTIALS': str(self.path / 'no-adc'),
                    'PATH': os.defpath, 'LANG': 'en_US.UTF-8'}
        node = shutil.which('node')
        if node:
            self.env['PATH'] = str(Path(node).parent) + os.pathsep + self.env['PATH']
        self.executable = executable
        self.deadline = time.monotonic() + 90
        status = self._request(['auth', 'status'])
        scopes = status.get('scopes')
        if (status.get('storage') != 'encrypted' or status.get('token_valid') is not True
                or not isinstance(scopes, list) or not all(isinstance(s, str) for s in scopes)):
            raise InboxError('gmail_grant_unverified')
        if SCOPE not in scopes or set(scopes) - ({SCOPE} | IDENTITY_SCOPES):
            raise InboxError('gmail_grant_not_readonly')

    def __call__(self, kind, params):
        calls = {'profile': ['getProfile'], 'list': ['messages', 'list'],
                 'get': ['messages', 'get']}
        return self._request(['gmail', 'users', *calls[kind], '--params', json.dumps({**params, 'userId': 'me'})])

    def _request(self, args):
        argv = [self.executable, *args]
        end = min(self.deadline, time.monotonic() + 16)
        if end <= time.monotonic():
            raise InboxError('gmail_timeout')
        with subprocess.Popen(argv, cwd='/', env=self.env, start_new_session=True, stdin=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, stdout=subprocess.PIPE) as p:
            try:
                if p.stdout is None:
                    raise InboxError('gmail_transport_error')
                buf = bytearray()
                with selectors.DefaultSelector() as s:
                    s.register(p.stdout, selectors.EVENT_READ)
                    while True:
                        remaining = end - time.monotonic()
                        if remaining <= 0 or not s.select(remaining):
                            raise InboxError('gmail_timeout')
                        block = os.read(p.stdout.fileno(), min(65536, LIM + 1 - len(buf)))
                        if not block:
                            break
                        buf.extend(block)
                        if len(buf) > LIM:
                            raise InboxError('gmail_response_too_large')
                status = p.wait(timeout=max(0.01, end - time.monotonic()))
                if status:
                    raise InboxError('gmail_auth_failed' if status == 2 else 'gmail_request_failed')
                return obj(buf)
            except subprocess.TimeoutExpired:
                raise InboxError('gmail_timeout') from None
            finally:
                if p.poll() is None:
                    try:
                        os.killpg(p.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass


def header_list(payload, name):
    headers = payload.get('headers', [])
    require(isinstance(headers, list) and len(headers) <= 1500, 'Gmail headers')
    return [h['value'] for h in headers if h['name'].casefold() == name]


def envelope(msg, mid, start, end):
    require(msg['id'] == mid, 'Gmail message identity changed')
    labels = msg.get('labelIds', [])
    require(isinstance(labels, list) and all(isinstance(x, str) for x in labels), 'Gmail labels')
    when = msg['internalDate']
    require(isinstance(when, str) and re.fullmatch(r'[0-9]{1,15}', when), 'Gmail internal date')
    if 'INBOX' not in labels or {'SPAM', 'TRASH'}.intersection(labels) or not start * 1000 <= int(when) < end * 1000:
        return None
    payload = msg['payload']
    raw_from, raw_subject = header_list(payload, 'from'), header_list(payload, 'subject')
    if len(raw_from) != 1 or len(raw_subject) != 1:
        return None
    if any(not isinstance(v, str) or len(v) > 1500 or any(ord(c) < 32 or ord(c) == 127 for c in v) for v in (raw_from[0], raw_subject[0])):
        return None
    h = HeaderParser(policy=policy.default).parsestr(f'From: {raw_from[0]}\nSubject: {raw_subject[0]}\n\n')
    if h['from'].defects or len(h['from'].addresses) != 1:
        return None
    sender = h['from'].addresses[0].addr_spec.casefold()
    subject = ''.join(c for c in str(h['subject']) if unicodedata.category(c)[0] != 'C')
    if not ADDR.fullmatch(sender):
        return None
    return sender, subject, when


def allowed(env, rules):
    return env is not None and any(('from' not in r or address(r['from']) == env[0]) and
                                   ('subject' not in r or normalize(r['subject']) in normalize(env[1])) for r in rules)


class VisibleText(HTMLParser):
    """Extract text only; never retain attributes, open URLs, or evaluate markup."""
    blocked = {'script', 'style', 'template', 'head', 'iframe', 'object', 'svg', 'form', 'noscript'}
    blocks = {'br', 'div', 'p', 'article', 'section', 'li', 'tr', 'td', 'h1', 'h2', 'h3', 'hr'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ignored: list[str] = []
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in self.blocked:
            self.ignored.append(tag)
        elif not self.ignored and tag in self.blocks:
            self.parts.append('\n')

    def handle_endtag(self, tag):
        if self.ignored and self.ignored[-1] == tag:
            self.ignored.pop()
        elif not self.ignored and tag in self.blocks:
            self.parts.append('\n')

    def handle_data(self, data):
        if not self.ignored:
            self.parts.append(data)


def body_text(part, depth=0, *, want='text/plain'):
    require(depth <= 10, 'MIME depth')
    dispo = header_list(part, 'content-disposition')
    if part.get('filename') or any(v.split(';')[0].strip().casefold() == 'attachment' for v in dispo):
        return []
    kind = part.get('mimeType', '').lower()
    if kind.startswith('multipart/'):
        pieces = part.get('parts', [])
        require(isinstance(pieces, list) and len(pieces) <= 40, 'MIME parts')
        out = []
        for child in pieces:
            out.extend(body_text(child, depth + 1, want=want))
        return out
    body = part.get('body', {})
    if kind != want or 'attachmentId' in body or 'data' not in body:
        return []
    s = body['data']
    require(isinstance(s, str) and re.fullmatch(r'[a-zA-Z0-9_\-]*={0,2}', s), 'plain body encoding')
    raw = base64.b64decode(s.rstrip('=') + '=' * (-len(s.rstrip('=')) % 4), altchars=b'-_', validate=True)
    try:
        text = raw.decode('utf-8')
        if kind == 'text/html':
            parser = VisibleText()
            parser.feed(text)
            parser.close()
            text = '\n'.join(line.strip() for line in ''.join(parser.parts).splitlines() if line.strip())
        return [text]
    except UnicodeError:
        return []


def collect(run, data, now, include_text=False):
    account, rules, limit, start, end, q = config_plan(data, now)
    live_address = run('profile', {'fields': 'emailAddress'}).get('emailAddress')
    if not isinstance(live_address, str) or live_address.casefold() != account:
        raise InboxError('gmail_account_mismatch')
    # A single page by design. Gmail's resultSizeEstimate is not an exact total.
    batch = run('list', {'q': q, 'labelIds': ['INBOX'], 'includeSpamTrash': False,
                         'maxResults': limit, 'fields': 'messages(id),nextPageToken,resultSizeEstimate'})
    candidates = batch.get('messages', [])
    require(isinstance(candidates, list) and len(candidates) <= limit, 'provider message budget')
    estimate = batch.get('resultSizeEstimate')
    require(estimate is None or (type(estimate) is int and estimate >= 0), 'provider result estimate')
    next_page = batch.get('nextPageToken')
    require(next_page is None or (isinstance(next_page, str) and bool(next_page)), 'provider page token')
    matched, seen = [], set()
    for candidate in candidates:
        mid = candidate['id']
        require(isinstance(mid, str) and MID.fullmatch(mid) and mid not in seen, 'unique Gmail message ID')
        seen.add(mid)
        meta = run('get', {'id': mid, 'format': 'metadata', 'metadataHeaders': ['From', 'Subject'],
                           'fields': 'id,labelIds,internalDate,payload(headers),sizeEstimate'})
        env = envelope(meta, mid, start, end)
        if not allowed(env, rules):
            continue
        sender, subject, when = env
        entry = {'id': mid, 'sender': sender, 'subject': subject, 'internal_date': when}
        if include_text:
            size = meta.get('sizeEstimate')
            if type(size) is not int or not 0 < size <= 128 * 1024:
                entry['text_status'] = 'size_unavailable_or_over_limit'
            else:
                full = run('get', {'id': mid, 'format': 'full', 'fields': 'id,internalDate,labelIds,payload'})
                if envelope(full, mid, start, end) != env:
                    raise InboxError('gmail_envelope_changed')
                text = '\n\n'.join(body_text(full['payload']))
                source = 'plain_text'
                if not text.strip():
                    text = '\n\n'.join(body_text(full['payload'], want='text/html'))
                    source = 'html_text'
                text = ''.join(c for c in text if c in '\n\t' or unicodedata.category(c)[0] != 'C')
                if text.strip() and len(text) <= TEXT:
                    entry['text'] = text
                    entry['text_status'] = source
                    entry['evidence_sha256'] = digest(encoded([account, entry.copy()]))
                else:
                    entry['text_status'] = 'text_unavailable_or_over_limit'
        matched.append(entry)
    status = 'partial' if next_page else ('matches' if matched else 'empty')
    return {'schema_version': 1, 'account': account, 'status': status,
            'examined': len(seen), 'matched': len(matched), 'messages': matched,
            'external_writes': 0, 'local_tracker_writes': 0}


def canonical_reference(value):
    require(isinstance(value, str) and len(value) <= 512 and not any(c.isspace() for c in value), 'canonical URL format')
    p = urlsplit(value)
    require(p.scheme == 'https' and p.hostname and p.netloc == p.hostname and p.path not in ('', '/')
            and not (p.query or p.fragment) and canonicalize_url(value) == value, 'independently checked direct canonical URL')
    return value


def safe_cell(value, limit=250):
    require(isinstance(value, str) and 0 < len(value) <= limit and value == value.strip()
            and value[0] not in '=+@-' and all(unicodedata.category(c)[0] != 'C' for c in value), 'safe reviewed field')
    return value


def fit_inputs(ws):
    values, hashes = [], []
    for name in ('profile.yaml', 'rules.yaml'):
        with ws.parent(name) as (fd, leaf):
            raw = read_tracker_bytes(fd, leaf)
        require(len(raw) <= LIM, 'evaluation input limit')
        try:
            value = obj(raw)
        except json.JSONDecodeError:
            try:
                yaml = import_module('yaml')
            except ImportError as exc:
                raise ValueError('use a JSON-compatible profile or install PyYAML') from exc
            try:
                value = yaml.safe_load(raw)
            except yaml.YAMLError as exc:
                raise ValueError('invalid local profile or rules') from exc
        require(isinstance(value, dict) and value, 'completed evaluation input')
        values.append(value)
        hashes.append(digest(raw))
    return values, hashes


def alert_delta(d, excerpt, rows, profile, rules, today, new_ids):
    require_fields(d, {'company', 'role', 'location', 'seniority', 'requirements',
                       'canonical_url', 'date_posted', 'checked_on', 'verification'}, 'reviewed alert card')
    if d['verification'] == 'unverified':
        return None, 'identity_or_open_status_unverified'
    require(d['verification'] == 'confirmed_open_on_official_source_by_user', 'applicant checked official listing')
    try:
        company, role, location, seniority = (safe_cell(d[k]) for k in ('company', 'role', 'location', 'seniority'))
        url = canonical_reference(d['canonical_url'])
        posted = calendar_date(d['date_posted'], 'posting date')
        checked = calendar_date(d['checked_on'], 'official verification date')
        reqs = d['requirements']
        require(isinstance(reqs, list) and 1 <= len(reqs) <= 20, 'requirements')
        for req in reqs:
            safe_cell(req, 500)
    except (ValueError, TypeError):
        return None, 'incomplete_or_invalid_card'
    # Plain-text mail can hard-wrap inside a company or title. The caller has
    # already checked literal evidence; fold whitespace only for identity comparison.
    folded_excerpt = ' '.join(normalize(excerpt).split())
    if not all(' '.join(normalize(x).split()) in folded_excerpt for x in (company, role)):
        return None, 'card_excerpt_identity_unresolved'
    if not posted <= checked == today:
        return None, 'official_verification_stale'
    if tracker_matches(rows, url) is not None:
        return None, 'existing_identity_no_reopen'
    # Different URLs with the same company and role need identity review (including reposts).
    identity = normalized_card_identity(company, role)
    if any(normalized_card_identity(r['company'], r['role']) == identity for r in rows):
        return None, 'possible_repost_or_alias'
    if identity in new_ids or ('canonical_url', url) in new_ids:
        return None, 'duplicate_card_in_lot'
    vacancy = dict(title=role, company=company, location=location, status='open', seniority=seniority,
                   requirements=reqs, date_posted=d['date_posted'], canonical_url=url)
    fit = evaluate(profile, rules, vacancy, today)['recommendation']
    if fit != 'High':
        return None, 'fit_' + fit.lower()
    local_id = 'inbox-' + digest(url.encode())[:24]
    require(not any(r['id'] == local_id for r in rows), 'tracker ID collision')
    new_ids.add(identity)
    new_ids.add(('canonical_url', url))
    return dict(id=local_id, company=company, role=role, location=location, source='gmail_inbox',
                canonical_url=url, date_posted=d['date_posted'], date_discovered=today.isoformat(),
                status='identified', fit_recommendation='High', vacancy_last_verified=checked.isoformat()), None


def normalized_card_identity(company, role):
    return tuple(' '.join(re.findall(r'\w+', normalize(x))) for x in (company, role))


def reviewed_preview(ws, batch, review, raw, *, now):
    require_fields(review, {'account', 'items'}, 'local review file')
    account = address(batch['account'])
    require(batch.get('schema_version') == 1 and batch.get('status') in ('matches', 'partial')
            and address(review['account']) == account, 'same reviewed account and batch')
    messages = batch['messages']
    require(isinstance(messages, list) and len(messages) <= 12, 'message budget')
    indexed = {}
    for m in messages:
        ident = m['id']
        require(isinstance(ident, str) and MID.fullmatch(ident) and ident not in indexed, 'message identity')
        indexed[ident] = m
    items = review['items']
    require(isinstance(items, list) and 1 <= len(items) <= 24, 'local items budget')
    rows, fields = tracker_snapshot(raw.decode('utf-8-sig'))
    require(fields == TRACKER_FIELDS, 'current tracker schema required; no implicit migration')
    today = now.date()
    inputs, input_hashes = fit_inputs(ws) if any(isinstance(i, dict) and i.get('kind') == 'alert' for i in items) else (({}, {}), [])
    new_ids, known = set(), set()
    changes, actions, blocked, used, targets = [], [], [], set(), set()
    for item in items:
        require_fields(item, {'message_id', 'item_id', 'evidence_sha256', 'excerpt', 'kind', 'details'}, 'review item')
        mid, key = item['message_id'], item['item_id']
        require(isinstance(key, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,40}', key) and (mid, key) not in used, 'unique work item')
        used.add((mid, key))
        m = dict(indexed[mid]); digest_value = m.pop('evidence_sha256')
        excerpt = item['excerpt']
        require(digest_value == item['evidence_sha256'] == digest(encoded([account, m])) and
                m['text_status'] in ('plain_text', 'html_text') and isinstance(m['text'], str) and len(m['text']) <= TEXT and
                isinstance(excerpt, str) and 8 <= len(excerpt) <= 600 and excerpt in m['text'], 'exact evidence required')
        ref = {'message_ref': digest_value[:16], 'item_id': key}
        selector = f'{ref["message_ref"]}:{key}'
        require(selector not in known, 'ambiguous selector')
        known.add(selector)
        d = item['details']
        if item['kind'] == 'action':
            require_fields(d, {'request', 'deadline'}, 'explicit action')
            require(d['request'] in ACTION_LABELS, 'action request')
            deadline = d['deadline']
            if deadline is not None:
                require(isinstance(deadline, str) and DATE_TIME.fullmatch(deadline), 'deadline offset required')
                datetime.fromisoformat(deadline)
            actions.append(dict(ref, request=d['request'], deadline=deadline))
        elif item['kind'] in ('process', 'alert'):
            internal = m.get('internal_date')
            if not isinstance(internal, str) or not re.fullmatch(r'[0-9]{1,15}', internal):
                raise ValueError('snapshot delivery date')
            received = datetime.fromtimestamp(int(internal) / 1000, timezone.utc)
            if not now - timedelta(days=14) <= received <= now + timedelta(seconds=1):
                blocked.append(dict(ref, reason='message_review_window_closed'))
                continue
            if item['kind'] == 'alert':
                new, reason = alert_delta(d, excerpt, rows, *inputs, today, new_ids)
                if new is None:
                    blocked.append(dict(ref, reason=reason))
                else:
                    require(new['id'] not in targets, 'overlapping proposal')
                    targets.add(new['id'])
                    changes.append(dict(ref, selector=selector, tracker_id=new['id'], before=None, after=new))
                continue
            require_fields(d, {'tracker_id', 'canonical_url', 'authority', 'fact'}, 'process review')
            u = canonical_reference(d['canonical_url'])
            require(d['authority'] == 'confirmed_current_by_user' and d['fact'] == 'interview_scheduled', 'current confirmed fact')
            row = tracker_matches(rows, u)
            if row is None or row['id'] != d['tracker_id']:
                blocked.append(dict(ref, reason='identity_unresolved'))
            elif row['status'] not in IN_PROGRESS:
                blocked.append(dict(ref, reason='no_regression_or_already_reflected'))
            elif row['date_discovered'] and received.date() < calendar_date(row['date_discovered'], 'tracker discovery date'):
                blocked.append(dict(ref, reason='message_predates_tracker'))
            else:
                require(row['id'] not in targets, 'overlapping proposal')
                targets.add(row['id'])
                changes.append(dict(ref, selector=selector, tracker_id=row['id'], before={'status': row['status']}, after={'status': 'interview'}))
        else:
            raise ValueError('unsupported review kind')
    report = {'status': 'preview_only', 'tracker_sha256': digest(raw), 'changes': changes,
              'actions': actions, 'review': blocked, 'external_writes': 0, 'local_tracker_writes': 0}
    return report, rows, known, input_hashes


def load_review(ws, path):
    with ws.parent(path) as (fd, name):
        with os.fdopen(os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd), 'rb') as stream:
            meta = os.fstat(stream.fileno())
            require(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1 and meta.st_uid == os.getuid() and meta.st_mode & 0o077 == 0, 'owner-private review')
            return read_json(stream)


def tracker_operation(ws, batch, args):
    apply = args.mode == 'apply'
    selectors = args.select or []
    require(len(selectors) == len(set(selectors)) <= 24, 'unique selection')
    require(not apply or (selectors and re.fullmatch(r'[0-9a-f]{64}', args.approve_plan)), 'exact selected approval')
    with ws.parent('tracker.csv') as (fd, name), (tracker_lock(ws.root, fd) if apply else nullcontext()):
        now = datetime.now(timezone.utc)
        review = load_review(ws, args.reviews)
        raw = read_tracker_bytes(fd, name)
        report, rows, known, input_hashes = reviewed_preview(ws, batch, review, raw, now=now)
        require(set(selectors) <= known, 'unknown selected item')
        selected = [c for c in report['changes'] if c['selector'] in selectors]
        applicable = bool(selectors) and len(selected) == len(selectors)
        info = os.fstat(fd)
        ident = [str(ws.root / name), info.st_dev, info.st_ino]
        token = digest(encoded(['career-copilot-gmail-local-apply-v1', ident, now.date().isoformat(),
                                report['tracker_sha256'], digest(encoded(batch)), digest(encoded(review)),
                                input_hashes, sorted(selectors), selected]))
        report.update(target=str(ws.root / name), selected_changes=selected, selection_applicable=applicable,
                      plan_sha256=token if applicable else None, applied=False)
        if not apply:
            return report
        if not applicable or args.approve_plan != token:
            raise InboxError('stale_or_inapplicable_plan')
        for c in selected:
            if c['before'] is None:
                rows.append(dict.fromkeys(TRACKER_FIELDS, '') | c['after'])
            else:
                row = next(r for r in rows if r['id'] == c['tracker_id'])
                row.update(c['after'])
        buffer = io.StringIO(newline='')
        writer = csv.DictWriter(buffer, fieldnames=TRACKER_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
        require(len(buffer.getvalue().encode()) <= MAX_METADATA, 'planned tracker size')
        _ensure_workspace_not_git(fd)
        if (read_tracker_bytes(fd, name) != raw or load_review(ws, args.reviews) != review
                or (input_hashes and fit_inputs(ws)[1] != input_hashes)):
            raise InboxError('changed_during_approval')
        atomic_write_tracker(Path(name), rows, directory_fd=fd)
        try:
            os.fsync(fd)
            actual_raw = read_tracker_bytes(fd, name)
            actual, fields = tracker_snapshot(actual_raw.decode('utf-8-sig'))
            require(actual == rows and fields == TRACKER_FIELDS, 'exact tracker readback')
        except (OSError, ValueError, csv.Error) as exc:
            raise InboxError('local_write_unverified_inspect_before_retry') from exc
        report.update(status='applied_verified', applied=True, local_tracker_writes=1,
                      tracker_sha256_after=digest(actual_raw))
        return report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    m = p.add_subparsers(dest='mode', required=True)
    m.add_parser('plan', help='Show scope from private JSON on stdin; no Google or workspace access')
    f = m.add_parser('fetch', help='Read opted-in Gmail account using private JSON on stdin')
    f.add_argument('--oauth-dir', required=True)
    f.add_argument('--include-text', action='store_true', help='Private stdout only; do not run in a logged chat')
    v = m.add_parser('preview', help='Offline tracker preview; batch on stdin, independently written review in workspace')
    a = m.add_parser('apply', help='Apply only selected reviewed changes to the local tracker; no Google calls')
    for cmd in (v, a):
        cmd.add_argument('--workspace', required=True)
        cmd.add_argument('--reviews', required=True)
        cmd.add_argument('--select', action='append', help='Exact selector from the private preview; repeat per change')
    a.add_argument('--approve-plan', required=True)
    args = p.parse_args(argv)
    try:
        data = read_json(sys.stdin.buffer)
        if args.mode == 'plan':
            _, _, limit, start, end, _ = config_plan(data, datetime.now(timezone.utc))
            result = {'status': 'offline_plan', 'candidate_cap': limit, 'after': start, 'before': end,
                      'pages': 1, 'scope': SCOPE, 'external_writes': 0, 'local_tracker_writes': 0}
        elif args.mode == 'fetch':
            rules_for(data)
            result = collect(Gws(args.oauth_dir), data, datetime.now(timezone.utc), args.include_text)
        else:
            with workspace_access(args.workspace) as ws:
                require(ws is not None, 'existing private workspace')
                result = tracker_operation(ws, data, args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except InboxError as exc:
        print(json.dumps({'status': str(exc)}), file=sys.stderr)
        return 3
    except (OSError, ValueError, KeyError, AttributeError, TypeError, RecursionError, OverflowError, csv.Error):
        print(json.dumps({'status': 'invalid_input_or_provider_response'}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
