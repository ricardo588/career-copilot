import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
from typing import Any
import unittest

CLI = Path(__file__).resolve().parents[1] / 'skills/career-copilot/scripts/initial_plan.py'
ONBOARDING = CLI.with_name('onboarding.py')
NAME = '.career-copilot-initial-plan.json'
STEPS = ['Revisar dos descripciones de coordinación.']


class InitialPlanTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'private'
        self.root.mkdir(mode=0o700)
        self.dest = self.root / NAME

    def call(self, *args, value=None, workspace=None, code=0) -> Any:
        proc = subprocess.run([sys.executable, str(CLI), '--workspace', str(workspace or self.root), *args],
                              input=json.dumps(value) if value is not None else '', capture_output=True, text=True, timeout=5)
        self.assertEqual(proc.returncode, code, proc.stderr)
        if code:
            self.assertEqual(proc.stdout, '')
            return proc.stderr
        return json.loads(proc.stdout)

    def save(self, steps=STEPS, **kwargs):
        return self.call('save', '--confirm', value={'steps': steps}, **kwargs)

    def test_resume_empty_is_read_only(self):
        self.assertEqual(self.call('resume'), {'status': 'not_saved', 'steps': []})
        self.assertEqual(list(self.root.iterdir()), [])

    def test_agent_handoff_uses_readiness_then_previews_only_the_selection(self):
        profile = self.root / 'profile.yaml'
        cv = self.root / 'cv.txt'
        tracker = self.root / 'tracker.csv'
        originals = {profile: b'{"documents":{"primary_cv":"cv.txt","cv_import_status":"confirmed"}}',
                     cv: b'SYNTHETIC_CV_NOT_FOR_OUTPUT', tracker: b'id,status\n'}
        for path, content in originals.items():
            path.write_bytes(content)

        def route(goal, confirmed=False):
            args = [sys.executable, str(ONBOARDING), '--workspace', str(self.root), 'readiness',
                    '--lang', 'es', '--goal', goal]
            if confirmed:
                args.append('--confirm-reviewed-cv')
            raw = subprocess.check_output(args, text=True, timeout=5)
            self.assertNotIn('SYNTHETIC_CV_NOT_FOR_OUTPUT', raw)
            report = json.loads(raw)
            self.assertTrue(report['read_only'])
            return report['next_step']['item']

        for goal in ('explore', 'vacancy', 'interview'):
            self.assertEqual(route(goal), 'cv')
            self.assertEqual(route(goal, confirmed=True), goal)
        self.assertEqual(route('setup', confirmed=True), 'onboarding')
        shown = self.call('preview', value={'steps': STEPS})
        self.assertEqual(shown, {'status': 'preview', 'steps': STEPS})
        self.assertFalse(self.dest.exists())
        self.call('save', value={'steps': shown['steps']}, code=2)
        self.assertFalse(self.dest.exists())
        self.save(shown['steps'])
        self.assertEqual(self.call('resume')['steps'], [{'action': STEPS[0], 'status': 'pending'}])
        self.assertEqual({p: p.read_bytes() for p in originals}, originals)
        self.assertEqual(set(self.root.iterdir()), {*originals, self.dest})

    def test_explore_without_workspace_and_without_cv(self):
        args = [sys.executable, str(CLI.with_name('readiness.py')), '--goal', 'explore', '--lang', 'es']
        report = json.loads(subprocess.check_output(args, text=True, timeout=5))
        self.assertEqual(report['next_step']['item'], 'workspace')
        report = json.loads(subprocess.check_output(args + ['--workspace', str(self.root), '--confirm-reviewed-cv'],
                                                    text=True, timeout=5))
        self.assertEqual(report['next_step']['item'], 'cv')
        self.assertEqual(report['next_step']['template'], 'templates/base-cv.es.md')
        self.assertEqual(list(self.root.iterdir()), [])

    def test_missing_or_group_writable_workspace_is_not_changed(self):
        missing = self.root / 'absent'
        self.call('resume', workspace=missing, code=2)
        self.save(workspace=missing, code=2)
        self.assertFalse(missing.exists())
        self.root.chmod(0o770)
        self.save(code=2)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_explicit_round_trip_preserves_only_confirmed_steps(self):
        profile = self.root / 'profile.yaml'
        profile.write_bytes(b'profile: synthetic')
        self.call('save', value={'steps': STEPS}, code=2)
        self.assertFalse(self.dest.exists())
        self.assertEqual(self.save(), {'status': 'saved', 'step_count': 1})
        resumed = self.call('resume')
        self.assertEqual(resumed['steps'], [{'action': STEPS[0], 'status': 'pending'}])
        self.assertRegex(resumed['created_at'], r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$')
        self.assertEqual(set(json.loads(self.dest.read_text())), {'schema_version', 'created_at', 'steps'})
        self.assertEqual(stat.S_IMODE(self.dest.stat().st_mode), 0o600)
        self.assertEqual(set(self.root.iterdir()), {profile, self.dest})
        self.assertEqual(profile.read_bytes(), b'profile: synthetic')

    def test_rejects_unselected_payloads_unknown_fields_or_unbounded_input(self):
        for payload in ({'steps': []}, {'steps': STEPS, 'cv': 'DO_NOT_ECHO'}, {'steps': STEPS * 2},
                        {'steps': [' ' * 3]}, {'steps': ['x'*241]}, {'steps': ['next\nstep']},
                        {'steps': ['x', 'y', 'z']}, {'steps': [{'action': 'x'}]}):
            with self.subTest(payload=payload):
                self.assertNotIn('DO_NOT_ECHO', self.call('save', '--confirm', value=payload, code=2))
                self.assertFalse(self.dest.exists())

    def test_never_replaces_existing_plan_even_if_invalid(self):
        self.save()
        original = self.dest.read_bytes()
        self.assertIn('already exists', self.save(['Otro paso'], code=2))
        self.assertEqual(self.dest.read_bytes(), original)
        self.dest.write_text('{ corrupt')
        self.call('resume', code=2)
        self.save(code=2)
        self.assertEqual(self.dest.read_text(), '{ corrupt')
        self.assertEqual(list(self.root.iterdir()), [self.dest])

    def test_unknown_schema_is_not_reinterpreted(self):
        self.save()
        original = json.loads(self.dest.read_bytes())
        self.dest.write_text(json.dumps({**original, 'schema_version': 2}), encoding='utf-8')
        before = self.dest.read_bytes()
        self.call('resume', code=2)
        self.assertEqual(self.dest.read_bytes(), before)

    def test_strict_stdin_rejects_duplicates_and_reports_no_input(self):
        argv = [sys.executable, str(CLI), '--workspace', str(self.root), 'save', '--confirm']
        for payload in (b'{"steps":["UNSELECTED"],"steps":["selected"]}', b'\xff', b' ' * 4097):
            with self.subTest(payload=payload[:40]):
                proc = subprocess.run(argv, input=payload, capture_output=True, timeout=5)
                self.assertEqual((proc.returncode, proc.stdout), (2, b''))
                self.assertNotIn(b'UNSELECTED', proc.stderr)
                self.assertFalse(self.dest.exists())

    def test_refuses_symlink_hardlink_git_and_public_permissions(self):
        outside = self.root.parent / 'other'
        outside.write_text('synthetic')
        outside.chmod(0o600)
        for link in (lambda: self.dest.symlink_to(outside), lambda: os.link(outside, self.dest)):
            link()
            self.call('resume', code=2)
            self.save(code=2)
            self.dest.unlink()
        self.assertEqual(outside.read_text(), 'synthetic')
        alias = self.root.parent / 'alias'
        alias.symlink_to(self.root, target_is_directory=True)
        self.call('resume', workspace=alias, code=2)
        (self.root / '.git').mkdir()
        self.save(code=2)
        (self.root / '.git').rmdir()
        self.save()
        self.dest.chmod(0o644)
        self.call('resume', code=2)

    def test_two_saves_cannot_overwrite_one_another(self):
        args = [sys.executable, str(CLI), '--workspace', str(self.root), 'save', '--confirm']
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=2) as pool:
            values = ['Primera acción', 'Segunda acción']
            outcomes = list(pool.map(lambda action: subprocess.run(args, input=json.dumps({'steps': [action]}),
                                                                   text=True, capture_output=True, timeout=5), values))
        self.assertEqual(sorted(p.returncode for p in outcomes), [0, 2])
        chosen = values[next(i for i, p in enumerate(outcomes) if p.returncode == 0)]
        self.assertEqual(self.call('resume')['steps'][0]['action'], chosen)
        self.assertEqual(list(self.root.iterdir()), [self.dest])


if __name__ == '__main__':
    unittest.main()
