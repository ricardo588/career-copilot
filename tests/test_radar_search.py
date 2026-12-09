from __future__ import annotations

from datetime import date
from email.message import Message
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/career-copilot/scripts'
sys.path.insert(0, str(SCRIPTS))
try:
    import radar_search as radar  # pyright: ignore[reportMissingImports]
    import radar_tracker as tracker_api  # pyright: ignore[reportMissingImports]
finally:
    sys.path.remove(str(SCRIPTS))

DAY = date(2026, 12, 9)
GH = 'https://boards-api.greenhouse.io/v1/boards/alpha/jobs'
LEVER = 'https://api.lever.co/v0/postings/beta?mode=json&limit=100'
UUID = '00000000-0000-0000-0000-000000000001'
A = {'provider': 'greenhouse', 'board': 'alpha', 'company': 'Synthetic Alpha'}
B = {'provider': 'lever', 'board': 'beta', 'company': 'Synthetic Beta'}


def gh_job(n=101, board='alpha', **extra):
    return {'id': n, 'title': 'Gerente de Programas Técnicos', 'location': {'name': 'Remoto - México'},
            'absolute_url': f'https://job-boards.greenhouse.io/{board}/jobs/{n}', 'requisition_id': 'SHARED-R1',
            'updated_at': '2026-12-08T05:00:00Z', **extra}


def lever_job(n=UUID, **extra):
    return {'id': n, 'text': 'Senior Technical Program Manager', 'categories': {'location': 'Mexico City'},
            'hostedUrl': f'https://jobs.lever.co/beta/{n}', 'createdAt': 1796121705000,
            'applyUrl': f'https://jobs.lever.co/beta/{n}/apply', **extra}


def feed(*jobs):
    return {'meta': {'total': len(jobs)}, 'jobs': list(jobs)}


def config(boards=None, **extra):
    return {'boards': boards or [A, B], 'role_phrases': ['Technical Program Manager', 'Gerente de Programas Tecnicos'],
            'location_phrases': ['Mexico'], **extra}


def run_cli(script, args, payload=None):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], input=json.dumps(payload) if payload is not None else '',
                          text=True, capture_output=True, timeout=12)


class SearchTests(unittest.TestCase):
    def test_request_only_configured_feeds_and_filter_accented_variants(self):
        requested = []
        def get(url):
            requested.append(url)
            if url == GH:
                return feed(gh_job(first_published='2026-11-15T04:59:00-05:00', title=' Gerente de Programas Técnicos ',
                                   location={'name': 'Remoto - México '}), gh_job(102),
                            gh_job(103, location={'name': 'US'}), gh_job(104, location={}),
                            gh_job(105, title='Program Management Assistant'))
            self.assertEqual(url, LEVER)
            return [lever_job()]
        result = radar.search(radar.settings(config()), DAY, get)
        self.assertEqual(requested, [GH, LEVER])
        self.assertEqual(result['boards'][0]['counts'], {'matched': 2, 'location_not_matched': 1, 'location_missing': 1, 'role_filtered': 1})
        self.assertEqual((result['matches'], result['returned']), (3, 3))
        actual = {x['verification']['requisition_id']: x['verification'] for x in result['observations']}
        self.assertEqual(set(actual), {'101', '102', UUID})
        self.assertEqual(actual['101']['published_on'], '2026-11-15')
        self.assertIsNone(actual['102']['published_on'])
        self.assertIsNone(actual[UUID]['published_on'])
        self.assertTrue(all(x['eligible_countries'] is None and x['basis'] == 'public_board_listing' for x in actual.values()))
        self.assertEqual(result['tracker_mutation'], 'none')

    def test_wrong_job_links_and_reused_external_refs_never_guess_equivalence(self):
        duplicate = gh_job(101)
        jobs = feed(duplicate, duplicate, gh_job(102, absolute_url='https://my-company.example.test/jobs/102'),
                    gh_job(103, absolute_url='https://job-boards.greenhouse.io/alpha/jobs/999'),
                    gh_job(104, absolute_url='https://job-boards.greenhouse.io/alpha/jobs/104?locale=MX'),
                    gh_job(105), gh_job(106))
        response = radar.search(radar.settings(config([A])), DAY, lambda _: jobs)
        self.assertEqual(response['boards'][0]['counts'], {'rejected': 5, 'matched': 2})
        self.assertEqual({x['verification']['requisition_id'] for x in response['observations']}, {'105','106'})

    def test_partial_results_limits_and_no_fake_closures(self):
        def get(url):
            if url == GH:
                raise radar.FeedError('rate_limited')
            return [lever_job(f'00000000-0000-0000-0000-{i:012x}') for i in range(100)]
        result = radar.search(radar.settings(config(limit=3)), DAY, get)
        self.assertEqual(result['status'], 'partial')
        self.assertEqual([b['status'] for b in result['boards']], ['rate_limited', 'partial_page'])
        self.assertEqual((result['matches'], result['returned']), (100, 3))
        self.assertTrue(all(x['verification']['state'] == 'open' for x in result['observations']))
        empty = radar.search(radar.settings(config([A])), DAY, lambda _: {'meta': {'total': 2}, 'jobs': []})
        self.assertEqual(empty['boards'][0]['status'], 'feed_count_mismatch')
        self.assertEqual(empty['observations'], [])

    def test_rejects_any_http_target_not_constructed_from_the_allowlist(self):
        invalid = ['http://boards-api.greenhouse.io/v1/boards/alpha/jobs',
                   'https://localhost/alpha', GH + '/101', GH + '?content=true', LEVER + '&skip=100']
        with patch.object(radar, 'build_opener') as opener:
            for endpoint in invalid:
                with self.assertRaises(radar.Invalid):
                    radar.fetch(endpoint)
            opener.assert_not_called()

    def test_http_client_is_get_only_no_redirect_or_env_proxy_and_limited(self):
        class Response(io.BytesIO):
            status = 200
            headers = Message()
        Response.headers['Content-Type'] = 'application/json; charset=utf-8'
        with patch.object(radar, 'build_opener') as factory:
            factory.return_value.open.return_value = Response(b'{"jobs":[]}')
            self.assertEqual(radar.fetch(GH), {'jobs': []})
            proxy, redirect = factory.call_args.args
            self.assertEqual(proxy.proxies, {})
            self.assertIsNone(redirect.redirect_request(None, None, 302, '', {}, 'https://other.example.test'))
            request = factory.return_value.open.call_args.args[0]
            self.assertEqual(request.get_method(), 'GET')
            self.assertNotIn('Authorization', request.headers)
            self.assertNotIn('Cookie', request.headers)
            with patch.object(radar, 'MAX_RESPONSE', 5):
                factory.return_value.open.return_value = Response(b'{"jobs":[]}')
                with self.assertRaisesRegex(radar.FeedError, 'response_limit'):
                    radar.fetch(GH)
            for status, reason in ((302, 'redirect_refused'), (403, 'inaccessible'), (404, 'not_found'), (429, 'rate_limited')):
                factory.return_value.open.side_effect = HTTPError(GH, status, '', Message(), io.BytesIO())
                with self.assertRaisesRegex(radar.FeedError, reason):
                    radar.fetch(GH)

    def test_cli_defaults_to_plan_and_does_not_accept_url_targets(self):
        planned = run_cli('radar_search.py', [], config())
        self.assertEqual(planned.returncode, 0, planned.stderr)
        self.assertEqual(json.loads(planned.stdout)['outbound_get_attempts'], 0)
        self.assertEqual(json.loads(planned.stdout)['endpoints'], [GH, LEVER])
        invalid = run_cli('radar_search.py', ['--fetch'], config([{**A, 'board': 'https://unapproved.example.test/jobs'}]))
        self.assertEqual(invalid.returncode, 2)
        self.assertEqual(invalid.stdout, '')
        self.assertNotIn('unapproved.example.test', invalid.stderr)

    def test_search_batch_is_local_atomic_and_tracks_replays(self):
        payload = radar.search(radar.settings(config([A])), DAY, lambda _: feed(gh_job(101), gh_job(102)))
        batch = {'observations': payload['observations']}
        with tempfile.TemporaryDirectory() as folder:
            private = Path(folder).resolve()
            bootstrap = run_cli('bootstrap_workspace.py', ['--workspace', str(private)])
            self.assertEqual(bootstrap.returncode, 0, bootstrap.stderr)
            tracker = private / 'tracker.csv'
            args = ['--workspace', str(private), '--as-of', DAY.isoformat(), 'record-batch']
            before = tracker.read_bytes()
            preview = run_cli('radar_tracker.py', args, batch)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertEqual(tracker.read_bytes(), before)
            plan = json.loads(preview.stdout)
            self.assertEqual(plan['count'], 2)
            mismatched = run_cli('radar_tracker.py', args + ['--apply-sha256', plan['plan_sha256']],
                                 {'observations': list(reversed(batch['observations']))})
            self.assertEqual(mismatched.returncode, 2)
            broken = run_cli('radar_tracker.py', args, {'observations': [batch['observations'][0], {'bad': True}]})
            self.assertEqual(broken.returncode, 2)
            conflict = run_cli('radar_tracker.py', args, {'observations': [batch['observations'][0],
                               {**batch['observations'][0], 'company': 'Other Synthetic Employer'}]})
            self.assertEqual(conflict.returncode, 2)
            self.assertIn('conflicting employer', conflict.stderr)
            self.assertEqual(tracker.read_bytes(), before)
            applied = run_cli('radar_tracker.py', args + ['--apply-sha256', plan['plan_sha256']], batch)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            self.assertTrue(json.loads(applied.stdout)['verified_readback'])
            readback = tracker.read_bytes()
            self.assertNotEqual(before, readback)
            replay = run_cli('radar_tracker.py', args, batch)
            proposal = json.loads(replay.stdout)
            self.assertEqual([x['action'] for x in proposal['changes']], ['no_change', 'no_change'])
            again = run_cli('radar_tracker.py', args + ['--apply-sha256', proposal['plan_sha256']], batch)
            self.assertEqual(again.returncode, 0, again.stderr)
            self.assertFalse(json.loads(again.stdout)['applied'])
            self.assertEqual(tracker.read_bytes(), readback)

    def test_same_day_direct_check_refines_feed_never_the_reverse(self):
        observation, = radar.search(radar.settings(config([A])), DAY, lambda _: feed(gh_job()))['observations']
        rows = []
        result = tracker_api.reconcile(rows, observation)
        verification = {k: v for k, v in observation['verification'].items() if k != 'basis'}
        verification.update(eligible_countries=['MX'])
        refined = tracker_api.reconcile(rows, {**observation, 'verification': verification})
        self.assertEqual(refined['id'], result['id'])
        replay = tracker_api.reconcile(rows, observation)
        self.assertEqual(replay['action'], 'no_change')
        self.assertEqual(tracker_api.list_view(rows, DAY, 'MX', 'verified')['rows'][0]['eligibility'], 'eligible')

    def test_listing_alone_cannot_reopen_a_directly_closed_row(self):
        cfg = radar.settings(config([A]))
        first, = radar.search(cfg, DAY, lambda _: feed(gh_job()))['observations']
        closed_check = {k: v for k, v in first['verification'].items() if k != 'basis'}
        closed_check['state'] = 'closed'
        rows = []
        tracker_api.reconcile(rows, {**first, 'verification': closed_check})
        later = date(2026, 12, 10)
        next_listing, = radar.search(cfg, later, lambda _: feed(gh_job()))['observations']
        self.assertEqual(tracker_api.reconcile(rows, next_listing)['action'], 'no_change')
        self.assertEqual(tracker_api.list_view(rows, later, 'MX', 'all')['rows'][0]['verification'], 'closed_verified')


if __name__ == '__main__':
    unittest.main()
