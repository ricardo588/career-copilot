"""Black-box tests; CC_COMBINED_CORE can point to the exact installed skill."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

REPO_CORE = Path(__file__).resolve().parents[1] / 'skills/career-copilot'
CORE = Path(os.environ.get('CC_COMBINED_CORE', REPO_CORE)).resolve()
TRACKER_FIELDS = next(csv.reader((CORE / 'templates/tracker.template.csv').read_text().splitlines()))


class Workflows(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.workspace = Path(self.tmp.name, 'workspace')
        self.workspace.mkdir()
        self.tracker = self.workspace / 'tracker.csv'
        self.history = self.workspace / 'factual-close.json'
        rows = [dict(id='opp-88', status='applied', canonical_url='https://jobs.synthetic.example/req/88'),
                dict(id='opp-99', status='offer', canonical_url='https://jobs.synthetic.example/req/99')]
        buf = io.StringIO(newline='')
        writer = csv.DictWriter(buf, fieldnames=TRACKER_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
        self.tracker.write_bytes(buf.getvalue().encode())
        self.input = self.fixture('gmail-inbox-pilot.json')
        self.offer = self.fixture('factual-close-entry.json')

    def fixture(self, name):
        return json.loads((CORE / 'examples/synthetic' / name).read_bytes())

    def invoke(self, script, data, *args, space=None, code=0, lang='es'):
        p = subprocess.run([sys.executable, str(CORE / 'scripts' / (script + '.py')),
                            '--workspace', str(space or self.workspace), '--lang', lang, *args],
                           input=b'' if data is None else json.dumps(data).encode(),
                           capture_output=True, timeout=20)
        self.assertEqual(p.returncode, code, (p.stdout, p.stderr))
        if code:
            self.assertFalse(p.stdout)
            self.assertNotIn(b'Traceback', p.stderr)
            return p.stderr
        self.assertFalse(p.stderr, p.stderr)
        return json.loads(p.stdout)

    def inbox(self, data=None, *args, **opts):
        return self.invoke('gmail_inbox_pilot', self.input if data is None else data,
                           '--as-of', '2026-12-20', *args, **opts)

    def closure(self, data=None, *args, **opts):
        return self.invoke('factual_close', self.offer if data is None else data, 'record', *args, **opts)

    def view(self, *args):
        return self.invoke('factual_close', None, 'view', *args)

    def record(self, data):
        plan = self.closure(data)
        return self.closure(data, '--apply-sha256', plan['plan_sha256'])

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.workspace.iterdir()}

    def test_inbox_preview_approval_apply_and_replay(self):
        before = self.snapshot()
        p = self.inbox()
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(p['matched_messages'], 4)
        self.assertEqual(len(p['changes']), 2)
        self.assertEqual(p['external_actions'], 0)
        self.assertEqual(p['actions'][0]['label'], 'Confirmar disponibilidad')
        self.assertEqual(self.inbox(lang='en')['actions'][0]['label'], 'Confirm availability')
        self.assertIsNone(p['actions'][0]['deadline'])
        self.assertEqual([r['reason'] for r in p['review']], ['local_review_needed'])
        encoded = json.dumps(p)
        for secret in ('HTML_ONLY_MARKER', 'Authority_verified', 'recruiter@example.org', 'Please confirm your availability.'):
            self.assertNotIn(secret, encoded)
        self.assertTrue(self.inbox(None, '--apply-sha256', p['plan_sha256'])['applied'])
        after = self.snapshot()
        self.assertEqual(set(after), {'tracker.csv'})
        rows = {r['id']: r for r in csv.DictReader(io.StringIO(after['tracker.csv'].decode()))}
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows['opp-88']['status'], 'interview')
        self.assertEqual(rows['opp-99']['status'], 'offer')
        self.assertEqual(next(r['status'] for r in rows.values() if r['company'] == 'Northstar Systems'), 'identified')
        self.inbox(None, '--apply-sha256', p['plan_sha256'], code=2)
        replay = self.inbox()
        self.assertEqual(replay['operation'], 'no_change')
        self.assertFalse(self.inbox(None, '--apply-sha256', replay['plan_sha256'])['applied'])
        self.assertEqual(self.snapshot(), after)

    def test_inbox_forgery_conflicts_and_malformed_admission(self):
        before = self.snapshot()
        bare = deepcopy(self.input)
        bare['reviews'] = []
        self.assertEqual(self.inbox(bare)['changes'], [])
        for rules in ([], [{}], [{'unsupported': 'test'}], [{'subject': '  '}], [{'from': 'corp@localhost'}]):
            bad = deepcopy(self.input)
            bad['rules'] = rules
            self.inbox(bad, code=2)
        for modification in ('html', 'binding', 'conflict', 'unsafe_url', 'duplicate_id'):
            bad = deepcopy(self.input)
            item = bad['reviews'][0]
            if modification == 'html': item['excerpt'] = 'HTML_ONLY_MARKER'
            elif modification == 'binding': item['message_sha256'] = '0' * 64
            elif modification == 'conflict': bad['reviews'].append(dict(item, item_id='other-alert'))
            elif modification == 'unsafe_url': item['details']['url'] += '?token=synthetic'
            else: bad['messages'].append(bad['messages'][0])
            self.inbox(bad, code=2)
        self.assertEqual(self.snapshot(), before)

    def test_inbox_binds_workspace_batch_and_live_snapshot(self):
        p = self.inbox()
        flags = ['--apply-sha256', p['plan_sha256']]
        other = self.workspace.parent / 'alternate'
        other.mkdir()
        (other / 'tracker.csv').write_bytes(self.tracker.read_bytes())
        self.inbox(None, *flags, space=other, code=2)
        changed = deepcopy(self.input)
        changed['reviews'][2]['details']['deadline'] = '2026-12-22T17:00-06:00'
        self.inbox(changed, *flags, code=2)
        self.tracker.write_bytes(self.tracker.read_bytes().replace(b',offer,', b',applied,'))
        current = self.snapshot()
        self.inbox(None, *flags, code=2)
        self.assertEqual(self.snapshot(), current)
        # A delayed email cannot regress a declined/closed opportunity.
        self.tracker.write_bytes(self.tracker.read_bytes().replace(b',applied,', b',rejected,'))
        self.assertEqual(len(self.inbox()['changes']), 1)

    def test_closure_offer_acceptance_plan_start_and_correction(self):
        self.assertEqual(self.view()['history'], [])
        self.assertTrue(self.record(self.offer)['applied'])
        self.assertEqual([e['milestone'] for e in self.view()['current']], ['offer_received'])
        accept = dict(self.offer, milestone='offer_accepted', date='2025-12-17', confirmed_on='2025-12-17')
        self.record(accept)
        plan = dict(self.offer, milestone='start_planned', date='2026-01-05', confirmed_on='2025-12-18')
        self.record(plan)
        self.assertNotIn('employment_started', [e['milestone'] for e in self.view()['current']])
        self.closure(dict(plan, milestone='employment_started'), code=2)
        self.closure(dict(plan, date='2026-01-07'), code=2)
        self.closure(dict(plan, milestone='employment_started', date='2099-01-05', confirmed_on='2099-01-05'), code=2)
        before = self.snapshot()
        other = dict(self.offer, opportunity_id='opp-other')
        self.record(other)
        corrected = dict(plan, date='2026-01-07', confirmed_on='2025-12-19', supersedes=3)
        self.record(corrected)
        self.closure(dict(corrected, date='2026-01-09', confirmed_on='2025-12-20'), code=2)
        actual = dict(self.offer, milestone='employment_started', date='2026-01-08', confirmed_on='2026-01-08')
        self.record(actual)
        current = self.view()
        self.assertEqual(len(current['history']), 6)
        old = self.view('--as-of', '2025-12-18')
        self.assertEqual(next(x['date'] for x in old['current'] if x['milestone'] == 'start_planned'), '2026-01-05')
        self.assertEqual(next(x['date'] for x in current['current'] if x['milestone'] == 'start_planned'), '2026-01-07')
        self.assertEqual(next(x['date'] for x in current['current'] if x['milestone'] == 'employment_started'), '2026-01-08')
        self.assertEqual([x['milestone'] for x in current['current'] if x['opportunity_id'] == 'opp-other'], ['offer_received'])
        self.assertEqual(self.tracker.read_bytes(), before['tracker.csv'])
        self.assertEqual(stat.S_IMODE(self.history.stat().st_mode), 0o600)

    def test_closure_approval_binds_entry_workspace_and_concurrent_write(self):
        p = self.closure()
        self.assertFalse(self.history.exists())
        other_entry = dict(self.offer, opportunity_id='opp-other')
        flags = ['--apply-sha256', p['plan_sha256']]
        self.closure(other_entry, *flags, code=2)
        alt = self.workspace.parent / 'other'
        alt.mkdir()
        self.closure(None, *flags, space=alt, code=2)
        self.assertFalse(self.history.exists())
        args = ['record', '--apply-sha256', p['plan_sha256']]
        def apply(_):
            cmd = [sys.executable, str(CORE/'scripts/factual_close.py'), '--workspace', str(self.workspace), *args]
            return subprocess.run(cmd, input=json.dumps(self.offer).encode(), capture_output=True, timeout=15).returncode
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(apply, range(2))), [0, 2])
        before = self.snapshot()
        self.assertEqual(self.closure()['change'], 'no_change')
        self.assertFalse(self.record(self.offer)['applied'])
        self.assertEqual(self.snapshot(), before)

    def test_private_workspace_rejects_git_symlink_and_hardlink(self):
        (self.workspace / '.git').touch()
        self.closure(code=2)
        self.inbox(code=2)
        (self.workspace / '.git').unlink()
        target = self.workspace.parent / 'outside.json'
        target.write_text('{"schema_version":1,"entries":[]}')
        self.history.symlink_to(target)
        self.closure(code=2)
        self.history.unlink()
        os.link(target, self.history)
        self.closure(code=2)
        self.assertEqual(target.read_text(), '{"schema_version":1,"entries":[]}')
        external = self.workspace.parent / 'outside.csv'
        self.tracker.rename(external)
        self.tracker.symlink_to(external)
        self.inbox(code=2)
        self.tracker.unlink()
        os.link(external, self.tracker)
        self.inbox(code=2)
        self.assertEqual(hashlib.sha256(self.tracker.read_bytes()).digest(), hashlib.sha256(external.read_bytes()).digest())

    def test_inbox_refuses_tracker_with_non_synthetic_rows(self):
        self.tracker.write_bytes(self.tracker.read_bytes().replace(b'jobs.synthetic.example', b'real.com'))
        before = self.snapshot()
        self.inbox(code=2)
        self.assertEqual(self.snapshot(), before)


if __name__ == '__main__':
    unittest.main()
