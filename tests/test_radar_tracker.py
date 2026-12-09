from __future__ import annotations

import csv
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any
import unittest

SKILL = Path(__file__).resolve().parents[1] / 'skills/career-copilot'
SCRIPT = SKILL / 'scripts/radar_tracker.py'
SPEC = importlib.util.spec_from_file_location('radar_test_pipeline', SCRIPT.with_name('pipeline.py'))
assert SPEC and SPEC.loader
PIPELINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PIPELINE)

DAY = '2026-12-09'
POST = 'https://social.example.test/posts/example-1'
OFFICIAL = 'https://jobs.example.test/employer-one/1?locale=MX'


def sight(url, source, day='2026-12-03', **extra):
    return dict(url=url, source=source, detected_on=day, **extra)


def potential(**extra):
    return dict(company='Example One', role='Technical Program Manager', location='Remote',
                sightings=[sight(POST, 'recruiter_post', **extra)])


def official(url=OFFICIAL, issuer='board/example-one', requisition='SYN-1', day=DAY, state='open', **extra):
    check = {'state': state, 'url': url, 'checked_on': day}
    if state != 'inaccessible':
        check.update(issuer=issuer, requisition_id=requisition, **extra)
    return {**potential(), 'sightings': [sight(url, 'official_ats')], 'verification': check}


class RadarTrackerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.workspace = Path(self.tmp.name).resolve()
        self.tracker = self.workspace / 'tracker.csv'
        shutil.copyfile(SKILL / 'templates/tracker.template.csv', self.tracker)

    def cli(self, *args, item=None, day=DAY, workspace=None, success=True) -> Any:
        r = subprocess.run([
            sys.executable, str(SCRIPT), '--workspace', str(workspace or self.workspace), '--as-of', day, *args,
        ], input=json.dumps(item) if item is not None else '', capture_output=True, text=True, timeout=10)
        if success:
            self.assertEqual(r.returncode, 0, r.stderr)
            return json.loads(r.stdout)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertFalse(r.stdout)
        return r.stderr

    def record(self, item, *, day=DAY):
        before = self.tracker.read_bytes()
        preview = self.cli('record', item=item, day=day)
        self.assertFalse(preview['applied'])
        self.assertEqual(self.tracker.read_bytes(), before)
        result = self.cli('record', '--apply-sha256', preview['plan_sha256'], item=item, day=day)
        self.assertTrue(result['verified_readback'])
        self.assertEqual(result['external_actions'], 0)
        return result

    def view(self, name='all', *, day=DAY):
        before = self.tracker.read_bytes()
        output = self.cli('view', '--filter', name, '--country', 'MX', day=day)
        self.assertEqual(self.tracker.read_bytes(), before)
        self.assertEqual(output['count'], len(output['rows']))
        return output['rows']

    def test_promote_replay_and_keep_process_separate(self):
        row_id = self.record(potential())['id']
        self.assertEqual(self.view('potential')[0]['verification'], 'unverified')
        self.assertEqual(self.view('in_process'), [])
        self.assertEqual(PIPELINE.review_tracker(self.tracker, date.fromisoformat(DAY))['summary']['radar_only'], 1)
        rows = PIPELINE.read_tracker(self.tracker)
        rows[0].update(status='interview', next_action='Prepare, then practice\r\nsecond line', next_action_date=DAY,
                       notes='keep private', human_path_last_verified='2026-12-05', contact='Synthetic Contact')
        PIPELINE.atomic_write_tracker(self.tracker, rows)
        promoted = official(eligible_countries=['US', 'MX'])
        promoted['sightings'] += [sight(POST, 'recruiter_post', observed_official_url=OFFICIAL)]
        self.assertEqual(self.record(promoted)['id'], row_id)
        self.assertEqual(self.record(potential())['action'], 'no_change')
        self.assertEqual(self.record(official(eligible_countries=['MX', 'US']))['action'], 'no_change')
        self.assertEqual(self.view('potential'), [])
        verified = self.view('verified')[0]
        self.assertEqual(verified['eligibility'], 'eligible')
        self.assertEqual(verified['date_posted'], '')
        self.assertEqual(verified['date_discovered'], '2026-12-03')
        self.assertEqual({s['url'] for s in verified['evidence']['sources']}, {POST, OFFICIAL})
        self.assertEqual([r['id'] for r in self.view('in_process')], [row_id])
        r = PIPELINE.read_tracker(self.tracker)
        self.assertEqual(len(r), 1)
        for key in ('status', 'next_action', 'next_action_date', 'notes', 'human_path_last_verified', 'contact'):
            self.assertEqual(r[0][key], rows[0][key])
        self.assertEqual(self.tracker.stat().st_mode & 0o777, 0o600)
        self.assertEqual({p.name for p in self.workspace.iterdir()}, {'tracker.csv'})

    def test_separate_same_title_requisitions_and_reused_raw_id(self):
        first = self.record(official())
        same_title = self.record(official(url=OFFICIAL.replace('/1?', '/2?'), requisition='SYN-2'))
        other = official(url='https://jobs.example.test/employer-two/1', issuer='board/example-two')
        other['company'] = 'Example Two'
        same_raw_id = self.record(other)
        self.assertEqual(len({first['id'], same_title['id'], same_raw_id['id']}), 3)
        self.assertEqual(len(self.view('verified')), 3)

    def test_existing_pipeline_also_does_not_overwrite_reused_id(self):
        first = dict(company='Example One', title='TPM', location='Remote', canonical_url=OFFICIAL,
                     external_job_id='SYN-1', source='official_ats')
        second = dict(first, company='Example Two', canonical_url='https://jobs.example.test/employer-two/1')
        a = PIPELINE.track(self.tracker, first, {}, date.fromisoformat(DAY))
        b = PIPELINE.track(self.tracker, second, {}, date.fromisoformat(DAY))
        self.assertEqual((a['action'], b['action']), ('added', 'added'))
        self.assertNotEqual(a['id'], b['id'])
        self.assertEqual({r['company'] for r in self.view()}, {'Example One', 'Example Two'})

    def test_attach_to_pre_radar_tracker_without_renumbering_or_inventing_evidence(self):
        fields = PIPELINE.PRE_RADAR_TRACKER_FIELDS
        with self.tracker.open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerow(dict(id='existing-legacy-id', company='Example One', role='Existing title', status='applied',
                                 canonical_url=OFFICIAL, external_job_id='SYN-1', date_discovered='2026-12-01',
                                 notes='keep', evidence_ref='evidence/gmail-evidence.jsonl#12345678-1234-1234-1234-123456789abc',
                                 vacancy_last_verified='2026-12-02'))
            writer.writerow(dict(id='untouched', company='Other', role='Role', status='interview', vacancy_last_verified=DAY))
        rows = self.view()
        self.assertEqual([r['verification'] for r in rows], ['unverified', 'unverified'])
        result = self.record(official(published_on='2026-12-02'))
        self.assertTrue(result['migration'])
        self.assertEqual(result['id'], 'existing-legacy-id')
        r, other = PIPELINE.read_tracker(self.tracker)
        self.assertEqual((r['status'], r['notes'], r['date_discovered'], r['date_posted']), ('applied', 'keep', '2026-12-01', '2026-12-02'))
        self.assertTrue(r['evidence_ref'].startswith('evidence/gmail-evidence.jsonl#'))
        self.assertEqual((other['id'], other['status'], other['radar_evidence']), ('untouched', 'interview', ''))

    def test_pipeline_blocks_alias_early_and_reuses_confirmed_row(self):
        pre_id = self.record(potential(observed_official_url=OFFICIAL))['id']
        prior = self.tracker.read_bytes()
        base = dict(company='Example One', title='Technical Program Manager', source='official_ats', external_job_id='SYN-1')
        for canonical in (POST, OFFICIAL):
            with self.assertRaisesRegex(ValueError, 'canonical vacancy'):
                PIPELINE.track(self.tracker, dict(base, canonical_url=canonical), {}, date.fromisoformat(DAY))
        self.assertEqual(self.tracker.read_bytes(), prior)
        self.record(official())  # The first post already cited this exact official link.
        stored = PIPELINE.read_tracker(self.tracker)[0]['radar_evidence']
        evaluation = PIPELINE.track(self.tracker, dict(base, canonical_url=OFFICIAL), {}, date.fromisoformat(DAY))
        self.assertEqual(evaluation['id'], pre_id)
        self.assertEqual(PIPELINE.read_tracker(self.tracker)[0]['radar_evidence'], stored)
        day = date(2026, 12, 24)
        with self.assertRaisesRegex(ValueError, 'canonical vacancy'):
            PIPELINE.track(self.tracker, dict(base, canonical_url=OFFICIAL), {}, day)

    def test_inaccessible_closure_freshness_and_geography(self):
        original = official(eligible_countries=['US'])
        self.record(original)
        self.assertEqual(self.view('verified')[0]['eligibility'], 'ineligible')
        self.assertEqual(self.view('potential', day='2026-12-24')[0]['verification'], 'stale')
        later = '2026-12-10'
        self.record(official(day=later, state='inaccessible'), day=later)
        row = self.view('potential', day=later)[0]
        self.assertEqual(row['verification'], 'inaccessible')
        self.assertEqual(row['evidence']['last_confirmation']['state'], 'open')
        self.assertEqual(self.record(original, day=later)['action'], 'no_change')
        rows = PIPELINE.read_tracker(self.tracker)
        rows[0]['status'] = 'interview'
        PIPELINE.atomic_write_tracker(self.tracker, rows)
        latest = '2026-12-12'
        self.record(official(day=latest, state='closed'), day=latest)
        self.assertEqual(self.view('potential', day=latest), [])
        self.assertEqual(self.view('in_process', day=latest)[0]['verification'], 'closed_verified')
        self.assertEqual(self.view('in_process', day=latest)[0]['status'], 'interview')

    def test_semantic_url_parameter_does_not_promote_post(self):
        first = self.record(potential(observed_official_url=OFFICIAL.replace('MX', 'US')))
        second = self.record(official())
        self.assertNotEqual(first['id'], second['id'])
        self.assertEqual(self.view('potential')[0]['id'], first['id'])
        self.assertEqual(self.view('verified')[0]['eligibility'], 'unknown')

    def test_later_linked_recruiter_post_attaches_to_verified_row(self):
        prior = self.record(official())
        added = self.record(potential(observed_official_url=OFFICIAL))
        self.assertEqual(added['id'], prior['id'])
        self.assertEqual(len(self.view()), 1)

    def test_record_no_implicit_merge_and_zero_mutation_on_conflict(self):
        self.record(potential())
        self.record(official())
        entry = official()
        entry['sightings'] += [sight(POST, 'recruiter_post', observed_official_url=OFFICIAL)]
        before = self.tracker.read_bytes()
        self.assertIn('conflicting tracker identities', self.cli('record', item=entry, success=False))
        self.assertEqual(before, self.tracker.read_bytes())

    def test_previews_are_bound_to_input_tracker_and_workspace(self):
        preview = self.cli('record', item=potential())['plan_sha256']
        self.assertIn('no longer matches', self.cli('record', '--apply-sha256', preview, item=official(), success=False))
        other = self.workspace / 'other'
        other.mkdir()
        alternate = other / 'tracker.csv'
        alternate.write_bytes(self.tracker.read_bytes())
        expected = alternate.read_bytes()
        self.assertIn('no longer matches', self.cli('record', '--apply-sha256', preview, item=potential(), workspace=other, success=False))
        self.assertEqual(alternate.read_bytes(), expected)
        self.record(official())
        before = self.tracker.read_bytes()
        self.assertIn('no longer matches', self.cli('record', '--apply-sha256', preview, item=potential(), success=False))
        self.assertEqual(before, self.tracker.read_bytes())

    def test_exact_bytes_bind_plan_even_for_a_bom_only_change(self):
        preview = self.cli('record', item=potential())['plan_sha256']
        with_bom = b'\xef\xbb\xbf' + self.tracker.read_bytes()
        self.tracker.write_bytes(with_bom)
        self.assertIn('no longer matches', self.cli('record', '--apply-sha256', preview, item=potential(), success=False))
        self.assertEqual(self.tracker.read_bytes(), with_bom)
        self.assertEqual(self.record(potential())['action'], 'added')

    def test_concurrent_plans_share_one_write_boundary(self):
        entries = [potential(), official()]
        digests = [self.cli('record', item=entry)['plan_sha256'] for entry in entries]

        def apply(pair):
            entry, digest = pair
            return subprocess.run([sys.executable, str(SCRIPT), '--workspace', str(self.workspace), '--as-of', DAY,
                                   'record', '--apply-sha256', digest], input=json.dumps(entry),
                                  text=True, capture_output=True, timeout=10)

        with ThreadPoolExecutor(max_workers=2) as pool:
            actual = list(pool.map(apply, zip(entries, digests)))
        self.assertEqual(sorted(r.returncode for r in actual), [0, 2])
        self.assertIn('no longer matches', next(r.stderr for r in actual if r.returncode == 2))
        self.assertEqual(len(self.view()), 1)

    def test_invalid_input_or_tracker_never_written(self):
        before = self.tracker.read_bytes()
        for item in ({**potential(), 'company': '=1+2'}, {**potential(), 'status': 'applied'},
                     official(published_on='2026-12-10'), official(eligible_countries=[]),
                     {**official(), 'sightings': [sight(OFFICIAL, 'job_board')]},
                     {**official(), 'sightings': [sight(OFFICIAL, 'official_ats'), sight(POST, 'job_board')]},
                     potential(observed_official_url='http://synthetic-user:synthetic-value' + '@' + 'private.example.test/job')):
            with self.subTest(item=item):
                self.cli('record', item=item, success=False)
                self.assertEqual(before, self.tracker.read_bytes())
        self.tracker.write_bytes(b'id,company,custom\n1,A,private\n')
        before = self.tracker.read_bytes()
        self.cli('record', item=potential(), success=False)
        self.assertEqual(before, self.tracker.read_bytes())

    def test_disallow_symlinks_hardlinks_and_git(self):
        actual = self.workspace / 'actual.csv'
        self.tracker.rename(actual)
        self.tracker.symlink_to(actual)
        self.cli('record', item=potential(), success=False)
        self.tracker.unlink()
        self.tracker.hardlink_to(actual)
        self.cli('view', success=False)
        self.tracker.unlink()
        actual.rename(self.tracker)
        before = self.tracker.read_bytes()
        (self.workspace / '.git').touch()
        self.cli('record', item=potential(), success=False)
        self.assertEqual(before, self.tracker.read_bytes())


if __name__ == '__main__':
    unittest.main()
