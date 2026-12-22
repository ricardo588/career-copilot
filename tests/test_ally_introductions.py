import csv
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import subprocess
import sys
import tempfile
from typing import Any
import unittest

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / 'skills/career-copilot'
CLI = CORE / 'scripts/ally_introductions.py'
NAME = 'ally-introductions.json'


class AllyIntroductionsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ws = self.root / 'workspace'
        self.ws.mkdir()
        self.tracker = self.ws / 'tracker.csv'
        fields = next(csv.reader((CORE / 'templates/tracker.template.csv').read_text().splitlines()))
        with self.tracker.open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerow(dict(id='opp-001', company='Acme Cloud Services', role='Transformation Lead', status='shortlisted'))
        self.initial = self.tracker.read_bytes()
        human_path = json.loads((CORE / 'examples/synthetic/human-path.json').read_text())
        self.proposal: dict[str, Any] = dict(opportunity_id='opp-001', stage='proposed', on='2026-08-27', ally='Synthetic Contact',
                             relationship='Former colleague, supplied by candidate.', bridge='Works with the team; willingness not checked.',
                             human_path=human_path)
        self.ledger = self.ws / NAME

    def cli(self, data=None, token=None, *, lang='es', rc=0, ws=None, opportunity=None):
        argv = [sys.executable, str(CLI), 'view' if data is None else 'record', '--workspace', str(ws or self.ws), '--lang', lang]
        if token is not None:
            argv.extend(['--apply-sha256', token])
        if opportunity is not None:
            argv.extend(['--opportunity-id', opportunity])
        p = subprocess.run(argv, input=json.dumps(data), text=True, capture_output=True, timeout=10)
        self.assertEqual(p.returncode, rc, p.stderr + p.stdout)
        return json.loads(p.stdout) if rc == 0 else p.stderr

    def save(self, data):
        preview = self.cli(data)
        self.assertFalse(preview['applied'])
        result = self.cli(data, preview['plan_sha256'])
        self.assertTrue(result['applied'])
        self.assertEqual(self.tracker.read_bytes(), self.initial)
        self.assertEqual(result['external_actions'], 0)
        return result

    def stage(self, kind, date='2026-08-27', **extra):
        return dict(opportunity_id='opp-001', stage=kind, on=date, **extra)

    def test_full_flow_no_network_no_tracker_mutation_and_replay(self):
        self.assertEqual(self.cli()['records'], [])
        self.assertFalse(self.ledger.exists())
        preview = self.cli(self.proposal)
        self.assertEqual(preview['after']['stage'], 'proposed')
        self.assertIn('Transformation Lead', preview['after']['draft'])
        self.assertNotIn('https://', preview['after']['draft'])
        self.assertNotIn('Former colleague', preview['after']['draft'])
        self.assertFalse(self.ledger.exists())
        self.cli(self.proposal, preview['plan_sha256'])
        self.assertEqual(os.stat(self.ledger).st_mode & 0o777, 0o600)
        authorize = self.stage('authorized', draft=preview['after']['draft'])
        self.save(authorize)
        recorded = self.cli()['records'][0]
        self.assertEqual(recorded['stage'], 'authorized')
        self.assertEqual([e['stage'] for e in recorded['history']], ['proposed', 'authorized'])
        self.cli(self.stage('responded', evidence='Any message.'), rc=2)
        self.save(self.stage('introduced', evidence='Candidate confirmed mutual introduction.'))
        self.save(self.stage('responded', evidence='Candidate confirmed reply from the person introduced.'))
        snapshot = self.ledger.read_bytes()
        replay = self.cli(self.stage('responded', evidence='Candidate confirmed reply from the person introduced.'))
        self.assertEqual(replay['change'], 'no_change')
        self.assertFalse(self.cli(self.stage('responded', evidence='Candidate confirmed reply from the person introduced.'), replay['plan_sha256'])['applied'])
        self.assertEqual(self.ledger.read_bytes(), snapshot)

    def test_missing_or_unverified_ally_no_draft_and_safe_diagnostics(self):
        for proposal in (dict(self.proposal, ally='Synthetic Recruiter'), dict(self.proposal, ally='Missing'),
                         dict(self.proposal, opportunity_id='unknown'), dict(self.proposal, on='2026-12-20'),
                         dict(self.proposal, human_path={'relationships': [], 'retrieved_at': '2026-08-26'}),
                         dict(self.proposal, bridge='bad\ncontrol')):
            with self.subTest(proposal=proposal):
                err = self.cli(proposal, rc=2)
                self.assertNotIn(proposal['ally'], err)
                self.assertFalse(self.ledger.exists())
        self.assertEqual(self.cli()['records'], [])

    def test_authorization_is_bound_to_exact_draft_and_changes_in_tracker_invalidate_preview(self):
        p = self.cli(self.proposal)
        self.tracker.write_bytes(self.initial.replace(b'Transformation Lead', b'Transformation Head'))
        self.cli(self.proposal, p['plan_sha256'], rc=2)
        self.assertFalse(self.ledger.exists())
        self.tracker.write_bytes(self.initial)
        self.save(self.proposal)
        self.cli(self.stage('authorized', draft=p['after']['draft'] + '.'), rc=2)
        self.cli(self.stage('introduced', evidence='A yes is not an introduction.'), rc=2)
        self.cli(self.stage('authorized', date='2026-08-26', draft=p['after']['draft']), rc=2)
        self.assertEqual(self.cli()['records'][0]['stage'], 'proposed')

    def test_close_without_introduction_and_concurrent_approval(self):
        p = self.cli(self.proposal)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: subprocess.run([sys.executable, str(CLI), 'record', '--workspace', str(self.ws), '--lang', 'es', '--apply-sha256', p['plan_sha256']], input=json.dumps(self.proposal), text=True, capture_output=True, timeout=10), range(2)))
        self.assertEqual(sorted(x.returncode for x in results), [0, 2])
        self.save(self.stage('closed', reason='ally_declined'))
        self.cli(self.stage('introduced', evidence='Cannot bypass closed.'), rc=2)
        self.assertEqual(self.cli()['records'][0]['stage'], 'closed')

    def test_no_contact_flags_override_approval_and_unsafe_paths_fail_closed(self):
        contact = self.proposal['human_path']['relationships'][0]
        contact['authorization']['introduce'] = True
        self.save(self.proposal)
        self.assertEqual(self.cli()['records'][0]['stage'], 'proposed')
        other = self.root / 'linked-workspace'
        other.symlink_to(self.ws, target_is_directory=True)
        self.cli(ws=other, rc=2)
        sibling = self.root / 'outside.json'
        self.ledger.rename(sibling)
        before = sibling.read_bytes()
        self.ledger.symlink_to(sibling)
        self.cli(rc=2)
        self.assertEqual(sibling.read_bytes(), before)
        self.ledger.unlink()
        os.link(sibling, self.ledger)
        self.cli(rc=2)
        self.assertEqual(sibling.read_bytes(), before)

    def test_draft_language_is_pinned_and_receipts_are_evidence_not_inference(self):
        english = self.cli(self.proposal, lang='en')
        self.assertIn('Would you feel comfortable', english['after']['draft'])
        self.cli(self.proposal, english['plan_sha256'], rc=2)
        self.cli(self.proposal, english['plan_sha256'], lang='en')
        self.save(self.stage('authorized', draft=english['after']['draft']))
        self.cli(self.stage('introduced', evidence=''), rc=2)
        self.cli(self.stage('introduced', evidence='Evidence', contact_status='accepted'), rc=2)
        self.assertEqual(self.cli()['records'][0]['stage'], 'authorized')

    def test_scoped_read_and_evidence_review_limits(self):
        from copy import deepcopy
        unconfirmed = deepcopy(self.proposal)
        unconfirmed['human_path']['relationships'][0]['confidence'] = 'unverified'
        cross_company = deepcopy(self.proposal)
        cross_company['human_path']['relationships'][0]['current_company'] = 'Different Company'
        ambiguous = deepcopy(self.proposal)
        ambiguous['human_path']['relationships'].append(ambiguous['human_path']['relationships'][0])
        tracked = self.tracker.read_bytes()
        self.tracker.write_bytes(tracked.replace(b'shortlisted', b''))
        self.cli(self.proposal, rc=2)
        self.tracker.write_bytes(tracked)
        for item in (unconfirmed, cross_company, ambiguous):
            self.cli(item, rc=2)
        p = self.save(self.proposal)
        before = self.ledger.read_bytes()
        self.assertEqual(self.cli(opportunity='missing')['records'], [])
        self.assertEqual(self.cli(opportunity='opp-001')['records'][0]['ally'], 'Synthetic Contact')
        self.cli(self.stage('authorized', date='2026-12-20', draft=p['after']['draft']), rc=2)
        self.assertEqual(self.ledger.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
