#!/usr/bin/env python3
"""Discover, review and save public source suggestions during Career Copilot onboarding."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from urllib.parse import urlsplit
import re
import sys

from onboarding import portal_recommendations, state_file
from radar_search import (MAX_BOARDS, SLUG, FeedError, feed_rows, fetch, hosted_url,
                          posting_id, search, settings, words)
from radar_schedule import locked, read_file, write_file
from radar_tracker import Invalid, encode, no_duplicate_fields, require, shape, text, url
from readiness import workspace_access
from vacancy_acquisition import greenhouse_url, lever_url

FILENAME = 'radar-sources.json'
LIMIT = 64 * 1024
MAX_CANDIDATES = 10
ATS_HOSTS = {'boards.greenhouse.io': 'greenhouse', 'job-boards.greenhouse.io': 'greenhouse', 'jobs.lever.co': 'lever'}
QUERY_VALUE = re.compile(r"[\w .,&+#()'/\-]+", re.UNICODE)


def clean_terms(items, cap, strict=True):
    require(isinstance(items, list), 'invalid search strategy list')
    unique = {}
    for item in items:
        if not isinstance(item, str) or len(item) > 90 or not QUERY_VALUE.fullmatch(item.strip()) or not words(item).strip():
            require(not strict, 'invalid discovery term; use short plain role or location names')
            continue
        unique.setdefault(words(item), item.strip())
    return list(unique.values())[:cap]


def context(answers):
    profile, constraints, strategy = (answers.get(k, {}) for k in ('profile', 'constraints', 'search'))
    roles = clean_terms(profile.get('target_roles', []), 6)
    require(roles, 'confirm a target role before discovering sources')
    geography = clean_terms(constraints.get('countries', []) + constraints.get('locations', []), 4)
    industries = clean_terms(profile.get('target_industries', []), 2, strict=False)
    modes = clean_terms(constraints.get('work_modes', []), 2, strict=False)
    companies = clean_terms(strategy.get('target_companies', []), 4, strict=False)
    portals = [dict(id=p['id'], name=p['name'], url=p['evidence_url'], reason=p['reason'],
                    checked_on=p['evidence_checked_on'], kind='portal_manual')
               for p in portal_recommendations(answers) if p['id'] != 'official_company_sites']
    return dict(roles=roles, geography=geography, industries=industries, modes=modes, companies=companies, portals=portals)


def digest(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def build_plan(ctx):
    def alternatives(values):
        return '(' + ' OR '.join('"' + v + '"' for v in values) + ')' if values else ''
    # At most three external search queries. Never include CV, name, pay, contacts, or authorization fields.
    roles, places = alternatives(ctx['roles'][:3]), alternatives(ctx['geography'][:2])
    sector_or_mode = alternatives(ctx['industries'][:1] or ctx['modes'][:1])
    queries = [{'kind': 'ats', 'query': ' '.join(filter(None, [roles, places, '(site:job-boards.greenhouse.io OR site:boards.greenhouse.io OR site:jobs.lever.co)']))},
               {'kind': 'public_portals_and_employers', 'query': ' '.join(filter(None, [roles, places, sector_or_mode, '(empleos OR careers OR jobs)']))}]
    if ctx['companies']:
        queries.append({'kind': 'target_employers', 'query': alternatives(ctx['companies'][:3]) + ' (careers OR empleos OR vacantes)'})
    return {'context_sha256': digest(ctx), 'queries': queries, 'catalog_suggestions': ctx['portals'],
            'geography_declared': bool(ctx['geography']), 'network_requests': 0}


def public_link(value):
    clean = url(value)
    parsed = urlsplit(clean)
    require(parsed.scheme == 'https' and parsed.port is None and not parsed.query and not parsed.fragment
            and len(clean) <= 500 and parsed.hostname and re.fullmatch(r'[a-z0-9.-]+\.[a-z]{2,}', parsed.hostname)
            and not parsed.hostname.endswith(('.local', '.localhost', '.internal', '.lan')), 'expected a stable public HTTPS link without parameters')
    return clean


def slug_from_link(value):
    parsed = urlsplit(value)
    provider = ATS_HOSTS.get(parsed.hostname or '')
    if not provider:
        return None
    parts = parsed.path.strip('/').split('/')
    if provider == 'greenhouse':
        detail = len(parts) == 3 and parts[1] == 'jobs' and re.fullmatch(r'[1-9][0-9]{0,19}', parts[2])
    else:
        detail = len(parts) == 2 and re.fullmatch(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}', parts[1])
    require(SLUG.fullmatch(parts[0]) and (len(parts) == 1 or detail), 'unsupported ATS link')
    return provider, parts[0]


def candidates(payload, plan):
    shape(payload, ('context_sha256', 'candidates'))
    require(payload['context_sha256'] == plan['context_sha256'], 'onboarding search context changed')
    raw = payload['candidates']
    require(isinstance(raw, list) and len(raw) <= MAX_CANDIDATES, 'too many discovery candidates')
    result = []
    known = set()
    plan_query_count = len(plan['queries'])
    for item in raw:
        shape(item, ('label', 'url', 'kind', 'query_index'))
        text(item['label'], 'invalid source label', 120)
        require(item['kind'] in ('employer', 'portal') and type(item['query_index']) is int
                and 0 <= item['query_index'] < plan_query_count, 'invalid discovery provenance')
        link = public_link(item['url'])
        ats = slug_from_link(link) if item['kind'] == 'employer' else None
        key = ats if ats else link
        if key not in known:
            result.append((item, ats))
            known.add(key)
    return result


def probe(ctx, records, day, fetch_json=fetch):
    entries = []
    target_names = {words(x) for x in ctx['companies']}
    for p in ctx['portals']:
        entries.append({**p, 'origin': 'catalog', 'status': 'manual', 'radar_board': None})
    network = 0
    seen_links = {p['url'] for p in entries}
    for item, parsed in records:
        if item['url'] in seen_links:
            continue
        seen_links.add(item['url'])
        entry = {'id': 'found-' + digest(parsed or item['url'])[:16], 'name': item['label'], 'url': item['url'],
                 'kind': ('employer_page' if item['kind'] == 'employer' else 'portal_manual'), 'origin': 'web_result',
                 'status': 'unverified_manual', 'query_index': item['query_index'], 'radar_board': None}
        if item['kind'] == 'employer' and words(item['label']) in target_names:
            entry.update(declared_target=True, reason_key='declared_target_manual')
        entries.append(entry)
        if not parsed:
            continue
        provider, slug = parsed
        # Save the employer board, not the discovery posting that may later close.
        board_host = 'job-boards.greenhouse.io' if provider == 'greenhouse' else 'jobs.lever.co'
        if network >= MAX_BOARDS:
            entry['status'] = 'verification_budget'
            continue
        address = greenhouse_url(slug) if provider == 'greenhouse' else lever_url(slug) + '&limit=100'
        network += 1
        try:
            raw = fetch_json(address)
            rows, truncated = feed_rows(provider, raw)
            entry.update(feed_url=address, checked_on=day.isoformat(), inspected=len(rows), partial_feed=truncated)
            confirmed_rows = []
            employer_names = set()
            for row in rows:
                if not isinstance(row, dict):
                    continue
                try:
                    hosted_url({'provider': provider, 'board': slug}, row, posting_id(provider, row))
                except Invalid:
                    continue
                confirmed_rows.append(row)
                field = row.get('company_name')
                if isinstance(field, str) and field.strip():
                    employer_names.add(field.strip())
            if not confirmed_rows:
                entry['status'] = 'feed_without_supported_postings'
                continue
            if len(employer_names) == 1:
                official_name = next(iter(employer_names))
                try:
                    text(official_name, 'invalid employer on feed', 120)
                    entry['name'] = official_name
                except Invalid:
                    pass
            sample = {**{'provider': provider, 'board': slug}, 'company': entry['name']}
            cfg = {'boards':[sample], 'role_phrases': ctx['roles']}
            if ctx['geography']:
                cfg['location_phrases'] = ctx['geography']
            counts = search(settings(cfg), day, lambda _: raw)
            explicit_target = bool(target_names & {words(entry['name']), words(item['label'])})
            entry.update(kind='employer_ats', status='feed_verified', role_location_matches=counts['matches'],
                         url=f'https://{board_host}/{slug}', discovery_url=item['url'],
                         declared_target=explicit_target,
                         reason_key=('target_and_matching' if explicit_target and counts['matches'] else
                                     'target_only' if explicit_target else 'matching_ad_text' if counts['matches'] else 'feed_only'),
                         employer_name_source='feed' if employer_names == {entry['name']} else 'web_result_label',
                         radar_board=sample)
        except FeedError as exc:
            entry['status'] = str(exc)
    priority = {'target_and_matching': 0, 'matching_ad_text': 1, 'target_only': 2, 'declared_target_manual': 3, 'feed_only': 5}
    entries.sort(key=lambda x: priority.get(x.get('reason_key', ''), 4 if x['origin'] == 'catalog' else 6))
    return {'schema_version': 1, 'context_sha256': digest(ctx), 'sources': entries, 'outbound_get_attempts': network,
            'automated_coverage': ['greenhouse', 'lever'], 'external_writes': 0, 'tracker_mutations': 0}


def selected_config(ctx, raw):
    shape(raw, ('report', 'selected_ids'))
    summary = raw['report']
    require(isinstance(summary, dict) and summary.get('schema_version') == 1 and summary.get('context_sha256') == digest(ctx),
            'discovery report no longer matches onboarding')
    ids = raw['selected_ids']
    require(isinstance(ids, list) and 1 <= len(ids) <= 15 and all(isinstance(x, str) and re.fullmatch(r'[a-z0-9_-]{1,80}', x) for x in ids)
            and len(set(ids)) == len(ids), 'select unique source IDs')
    all_sources = summary.get('sources')
    if (not isinstance(all_sources, list) or len(all_sources) > MAX_CANDIDATES + len(ctx['portals'])
            or not all(isinstance(x, dict) and isinstance(x.get('id'), str) for x in all_sources)):
        raise Invalid('invalid discovery sources')
    by_id = {x['id']: x for x in all_sources}
    require(len(by_id) == len(all_sources) and set(ids) <= by_id.keys(), 'selected sources not found or ambiguous')
    manual, automatic, evidence = [], [], []
    for source_id in ids:
        p = by_id[source_id]
        label = text(p.get('name'), 'invalid source label', 120)
        link = public_link(p.get('url'))
        kind = p.get('kind')
        require(kind in ('portal_manual', 'employer_page', 'employer_ats'), 'invalid source category')
        item = dict(id=source_id, name=label, url=link, kind=kind)
        if kind == 'employer_ats':
            require(p.get('status') == 'feed_verified' and isinstance(p.get('radar_board'), dict), 'ATS feed not verified')
            board = p['radar_board']
            shape(board, ('provider', 'board', 'company'))
            pair = slug_from_link(link)
            require(pair and pair == (board['provider'], board['board']) and board['company'] == label, 'source and board disagree')
            automatic.append(board)
            evidence.append(item)
        else:
            manual.append(item)
    radar = None
    if automatic:
        radar = {'boards': automatic, 'role_phrases': ctx['roles'], 'limit': 15}
        if ctx['geography']:
            radar['location_phrases'] = ctx['geography']
        settings(radar)
    return {'schema_version': 1, 'context_sha256': digest(ctx), 'manual_sources': manual, 'automatic_sources': evidence, 'radar': radar}


def checkpoint(ws):
    raw = ws.read(state_file(ws.root).name)
    value = decode(raw)
    require(isinstance(value, dict) and isinstance(value.get('answers'), dict), 'onboarding checkpoint required')
    return context(value['answers'])


def decode(raw):
    return json.loads(raw, object_pairs_hook=no_duplicate_fields)


def persist(ws, raw, approval):
    with ws.parent(FILENAME) as (fd, name):
        def plan():
            old = read_file(fd, name, LIMIT)
            proposal = selected_config(checkpoint(ws), raw)
            token = digest(['career-copilot-sources-v1', str(ws.root), hashlib.sha256(old).hexdigest() if old else None, proposal])
            return old, proposal, token
        if approval is None:
            old, proposal, token = plan()
            return {'status': 'planned', 'file': FILENAME, 'before': decode(old) if old else None,
                    'configuration': proposal, 'plan_sha256': token, 'network_requests': 0}
        with locked(fd):
            old, proposal, token = plan()
            require(approval == token, 'source plan changed; nothing written')
            changed = old != (encode(proposal) + '\n').encode()
            if changed:
                write_file(fd, name, proposal, LIMIT)
            return {'status': 'saved' if changed else 'no_change', 'file': FILENAME, 'verified_readback': True, 'network_requests': 0}


def add_commands(commands):
    p = commands.add_parser('radar-sources', help='Discover and save profile-aware public search sources')
    modes = p.add_subparsers(dest='source_mode', required=True)
    modes.add_parser('plan', help='Preview public search queries and public portal suggestions')
    get = modes.add_parser('review', help='Review host-discovered candidates from stdin')
    get.add_argument('--fetch', action='store_true', help='GET only the supported exact ATS feed endpoints')
    put = modes.add_parser('save', help='Preview or save selected sources from stdin')
    put.add_argument('--apply-sha256')
    modes.add_parser('show-saved', help='List the saved manual and automatic sources without connecting')
    modes.add_parser('export-radar', help='Read the saved automatic search configuration')


def saved_sources(ws):
    with ws.parent(FILENAME) as (fd, name):
        raw = read_file(fd, name, LIMIT)
    if raw is None:
        raise Invalid('no saved sources')
    result = decode(raw)
    shape(result, ('schema_version', 'context_sha256', 'manual_sources', 'automatic_sources', 'radar'))
    require(result['schema_version'] == 1, 'unknown saved sources schema')
    return result


def saved_search(ws):
    output = saved_sources(ws)['radar']
    require(output is not None, 'no selected automatic ATS boards')
    settings(output)
    return output


def run(args):
    try:
        with workspace_access(args.workspace) as ws:
            require(ws is not None, 'existing private onboarding workspace required')
            assert ws is not None
            if args.source_mode == 'export-radar':
                output = saved_search(ws)
            elif args.source_mode == 'show-saved':
                output = saved_sources(ws)
            else:
                ctx = checkpoint(ws)
                if args.source_mode == 'plan':
                    output = build_plan(ctx)
                else:
                    payload = sys.stdin.buffer.read(LIMIT + 1)
                    require(0 < len(payload) <= LIMIT, 'bounded JSON required on stdin')
                    source_input = decode(payload)
                    if args.source_mode == 'save':
                        output = persist(ws, source_input, args.apply_sha256)
                    else:
                        plan = build_plan(ctx)
                        batch = candidates(source_input, plan)
                        if args.fetch:
                            output = probe(ctx, batch, datetime.now(timezone.utc).date())
                        else:
                            output = probe(ctx, [(p, None) for p, _ in batch], datetime.now(timezone.utc).date())
                            output['feed_preview'] = [greenhouse_url(b[1]) if b[0] == 'greenhouse' else lever_url(b[1]) + '&limit=100'
                                                      for _, b in batch if b][:MAX_BOARDS]
            print(json.dumps(output, ensure_ascii=False, indent=2))
            return 0
    except Invalid as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
    except (TypeError, OSError, ValueError, KeyError, RecursionError) as exc:
        print(f'ERROR: invalid or unavailable onboarding source configuration ({type(exc).__name__})', file=sys.stderr)
    return 2
