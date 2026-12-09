#!/usr/bin/env python3
"""Bounded, opt-in public ATS search. Emits observations; never opens a tracker."""
from __future__ import annotations

import argparse
import json
import re
import socket
import sys
import time
import unicodedata
from collections import Counter
from datetime import date, datetime, timezone
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from radar_tracker import (MAX_BATCH, Invalid, calendar, encode, no_duplicate_fields, parse_entry, require, shape, text)
from vacancy_acquisition import greenhouse_url, lever_url

MAX_SETTINGS = 16 * 1024
MAX_RESPONSE = 5 * 1024 * 1024
MAX_BOARDS = 5
GREENHOUSE_PAGE_LIMIT = 1000
LEVER_PAGE_LIMIT = 100
IO_SECONDS = 4
READ_SECONDS = 8
SLUG = re.compile(r'[a-z0-9][a-z0-9_-]{0,79}')
GH_POST_ID = re.compile(r'[1-9][0-9]{0,19}')
LEVER_POST_ID = re.compile(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}')
PROVIDERS = ('greenhouse', 'lever')
GET_TARGET = re.compile(r'https://(?:boards-api\.greenhouse\.io/v1/boards/[a-z0-9_-]+/jobs|api\.lever\.co/v0/postings/[a-z0-9_-]+\?mode=json&limit=100)')


class FeedError(ValueError):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(url):
    require(GET_TARGET.fullmatch(url), 'unapproved feed endpoint')
    opener = build_opener(ProxyHandler({}), NoRedirect())
    req = Request(url, headers={'Accept': 'application/json', 'User-Agent': 'CareerCopilot-Radar/1.0'}, method='GET')
    deadline = time.monotonic() + READ_SECONDS
    try:
        with opener.open(req, timeout=IO_SECONDS) as response:
            if response.status != 200 or response.headers.get_content_type() not in ('application/json', 'text/json'):
                raise FeedError('unexpected_response')
            raw = bytearray()
            while True:
                if time.monotonic() >= deadline:
                    raise FeedError('timed_out')
                chunk = response.read1(min(65536, MAX_RESPONSE + 1 - len(raw)))
                if not chunk:
                    break
                raw.extend(chunk)
                if len(raw) > MAX_RESPONSE:
                    raise FeedError('response_limit')
            return json.loads(raw, object_pairs_hook=no_duplicate_fields)
    except HTTPError as exc:
        exc.close()
        reason = {403: 'inaccessible', 404: 'not_found', 429: 'rate_limited'}.get(exc.code, 'redirect_refused' if 300 <= exc.code < 400 else 'http_failure')
        raise FeedError(reason) from None
    except (TimeoutError, socket.timeout):
        raise FeedError('timed_out') from None
    except (URLError, OSError, HTTPException):
        raise FeedError('network_failure') from None
    except (ValueError, RecursionError) as exc:
        if isinstance(exc, FeedError):
            raise
        raise FeedError('invalid_json') from None


def words(value):
    folded = unicodedata.normalize('NFKD', value.casefold())
    return ' ' + ' '.join(re.findall(r'[^\W_]+', ''.join(c for c in folded if not unicodedata.combining(c)))) + ' '


def terms(values, label):
    require(isinstance(values, list) and 1 <= len(values) <= 12, label)
    normalized = [words(text(item, label, 90)) for item in values]
    require(all(item.strip() for item in normalized) and len(set(normalized)) == len(normalized), label)
    return normalized


def settings(obj):
    shape(obj, ('boards', 'role_phrases'), ('location_phrases', 'limit'))
    raw_boards = obj['boards']
    require(isinstance(raw_boards, list) and 1 <= len(raw_boards) <= MAX_BOARDS, 'invalid board count')
    boards, used = [], set()
    for board in raw_boards:
        shape(board, ('provider', 'board', 'company'))
        provider, slug = board['provider'], board['board']
        require(provider in PROVIDERS and isinstance(slug, str) and SLUG.fullmatch(slug), 'unsupported provider or invalid board slug')
        text(board['company'], 'invalid employer label', 120)
        key = (provider, slug)
        require(key not in used, 'duplicate board configuration')
        used.add(key)
        endpoint = greenhouse_url(slug) if provider == 'greenhouse' else lever_url(slug) + f'&limit={LEVER_PAGE_LIMIT}'
        boards.append({**board, 'issuer': f'{provider}/{slug}', 'endpoint': endpoint})
    roles = terms(obj['role_phrases'], 'invalid role phrases')
    places = terms(obj['location_phrases'], 'invalid location phrases') if 'location_phrases' in obj else []
    limit = obj.get('limit', 15)
    require(type(limit) is int and 1 <= limit <= MAX_BATCH, 'invalid result limit')
    return boards, roles, places, limit


def feed_rows(provider, payload):
    if provider == 'greenhouse':
        if not isinstance(payload, dict) or not isinstance(payload.get('jobs'), list):
            raise FeedError('invalid_feed')
        rows = payload['jobs']
        meta = payload.get('meta')
        declared = meta.get('total') if isinstance(meta, dict) else None
        if declared is not None and (type(declared) is not int or declared != len(rows)):
            raise FeedError('feed_count_mismatch')
        return rows[:GREENHOUSE_PAGE_LIMIT], len(rows) > GREENHOUSE_PAGE_LIMIT
    if not isinstance(payload, list):
        raise FeedError('invalid_feed')
    return payload[:LEVER_PAGE_LIMIT], len(payload) >= LEVER_PAGE_LIMIT


def posting_id(provider, row):
    ident = row.get('id')
    if provider == 'greenhouse' and type(ident) is int and GH_POST_ID.fullmatch(str(ident)):
        return str(ident)
    if provider == 'lever' and isinstance(ident, str) and LEVER_POST_ID.fullmatch(ident):
        return ident
    raise Invalid('invalid posting id')


def hosted_url(board, row, ident):
    provider = board['provider']
    raw = row.get('absolute_url' if provider == 'greenhouse' else 'hostedUrl')
    require(isinstance(raw, str) and len(raw) < 256, 'no exact supported job URL')
    if provider == 'greenhouse':
        # Handle both official hostnames without guessing that two different job IDs are aliases.
        hosts = ('boards.greenhouse.io', 'job-boards.greenhouse.io')
        path = f'/{board["board"]}/jobs/{ident}'
    else:
        hosts = ('jobs.lever.co',)
        path = f'/{board["board"]}/{ident}'
    require(raw in {f'https://{host}{path}' for host in hosts}, 'no exact supported job URL')
    return raw


def first_published(row, as_of):
    value = row.get('first_published')
    if not isinstance(value, str) or not re.fullmatch(r'[0-9TZ:+.\-]{10,45}', value):
        return None
    try:
        if len(value) > 10:
            require(value[10] == 'T', 'invalid provider timestamp')
            datetime.fromisoformat(value.replace('Z', '+00:00'))
        day = calendar(value[:10])
        return day.isoformat() if day <= as_of else None
    except ValueError:
        return None


def provider_text(value, label):
    require(isinstance(value, str), label)
    return text(value.strip(), label)


def as_observation(board, row, ident, role, location, as_of):
    canonical = hosted_url(board, row, ident)
    day = as_of.isoformat()
    return parse_entry({
        'company': board['company'], 'role': role, 'location': location,
        'sightings': [{'source': 'official_ats', 'url': canonical, 'detected_on': day}],
        'verification': {'url': canonical, 'checked_on': day, 'state': 'open', 'issuer': board['issuer'],
                         'requisition_id': ident, 'eligible_countries': None, 'basis': 'public_board_listing',
                         'published_on': first_published(row, as_of) if board['provider'] == 'greenhouse' else None},
    }, as_of)


def search(config, as_of: date, fetch_json=fetch):
    boards, roles, places, limit = config
    summaries, found = [], []
    for board in boards:
        summary = {'issuer': board['issuer'], 'endpoint': board['endpoint'], 'status': 'ok'}
        summaries.append(summary)
        try:
            rows, truncated = feed_rows(board['provider'], fetch_json(board['endpoint']))
        except FeedError as exc:
            summary['status'] = str(exc)
            continue
        if truncated:
            summary['status'] = 'partial_page'
        gh = board['provider'] == 'greenhouse'
        counts = Counter()
        ids = Counter()
        for row in rows:
            if isinstance(row, dict):
                try:
                    ids[posting_id(board['provider'], row)] += 1
                except Invalid:
                    continue
        for row in rows:
            try:
                require(isinstance(row, dict), 'invalid provider row')
                ident = posting_id(board['provider'], row)
                require(ids[ident] == 1, 'ambiguous posting id')
                title = provider_text(row.get('title' if gh else 'text'), 'invalid provider title')
                if not any(phrase in words(title) for phrase in roles):
                    counts['role_filtered'] += 1
                    continue
                location_obj = row.get('location' if gh else 'categories')
                location_obj = location_obj if isinstance(location_obj, dict) else {}
                location = location_obj.get('name' if gh else 'location') or ''
                if location != '':
                    location = provider_text(location, 'invalid provider location')
                if places and not any(phrase in words(location) for phrase in places):
                    counts['location_not_matched' if location else 'location_missing'] += 1
                    continue
                found.append(as_observation(board, row, ident, title, location, as_of))
                counts['matched'] += 1
            except Invalid:
                counts['rejected'] += 1
        summary.update(scanned=len(rows), counts=dict(counts))
    # Count truncation explicitly. No claims about a posting that was not present or could not be read.
    found.sort(key=lambda item: (item['verification']['published_on'] or '', item['verification']['url']), reverse=True)
    selected = found[:limit]
    return {'schema_version': 1, 'as_of': as_of.isoformat(), 'status': 'partial' if any(s['status'] != 'ok' or s.get('counts', {}).get('rejected', 0) for s in summaries) else 'ok',
            'outbound_get_attempts': len(boards), 'external_writes': 0, 'tracker_mutation': 'none',
            'boards': summaries, 'matches': len(found), 'returned': len(selected),
            'observations': selected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='Explicitly allow one credential-free GET to each configured public board')
    parser.add_argument('--workspace', help='Use this workspace\'s saved onboarding sources instead of stdin')
    args = parser.parse_args()
    try:
        if args.workspace:
            from onboarding_sources import saved_search
            from readiness import workspace_access

            with workspace_access(args.workspace) as ws:
                if ws is None:
                    raise Invalid('existing private onboarding workspace required')
                config = settings(saved_search(ws))
        else:
            raw = sys.stdin.buffer.read(MAX_SETTINGS + 1)
            require(0 < len(raw) <= MAX_SETTINGS, 'search configuration required on stdin within size limit')
            config = settings(json.loads(raw, object_pairs_hook=no_duplicate_fields))
        if not args.fetch:
            print(encode({'status': 'planned', 'endpoints': [b['endpoint'] for b in config[0]],
                          'outbound_get_attempts': 0, 'external_writes': 0, 'tracker_mutation': 'none'}))
            return 0
        result = search(config, datetime.now(timezone.utc).date())
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if any(s['status'] in ('ok', 'partial_page') for s in result['boards']) else 2
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print('ERROR: invalid local Radar search configuration', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
