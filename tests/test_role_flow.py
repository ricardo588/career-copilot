import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/career-copilot/scripts'
sys.path.insert(0, str(SCRIPTS))
from role_flow import apple_proposer, run

CV = ('Coordiné dependencias y bloqueos de tres equipos.', 'Coordiné talleres y escribí las guías de capacitación.')
PROPOSAL = [{'evidence': 'E1', 'role': 'programs'}, {'evidence': 'E2', 'role': 'change'}]


class AppleProposerTest(unittest.TestCase):
    def test_on_device_subprocess_does_not_inherit_parent_environment(self):
        evidence = dict(zip(('E1', 'E2'), CV))
        result = subprocess.CompletedProcess([], 0, stdout=json.dumps(PROPOSAL).encode('utf-8'))
        with (
            patch.dict(os.environ, {'CAREER_COPILOT_TEST_PARENT_ONLY': 'synthetic-canary'}),
            patch('role_flow.sys.platform', 'darwin'),
            patch('role_flow.Path.is_file', return_value=True),
            patch('role_flow.subprocess.run', return_value=result) as invoke,
        ):
            self.assertEqual(apple_proposer(evidence, 'es'), PROPOSAL)
            self.assertEqual(os.environ['CAREER_COPILOT_TEST_PARENT_ONLY'], 'synthetic-canary')

        self.assertEqual(invoke.call_count, 1)
        args, options = invoke.call_args
        self.assertEqual(args[0][:-1], ['/usr/bin/fm', 'respond', '--model', 'system', '--no-stream',
                                       '--greedy', '--instructions'])
        self.assertEqual(options.get('env'), {})
        payload = json.loads(options['input'])
        self.assertEqual(payload['authorized_evidence'], evidence)
        self.assertEqual(payload['language'], 'es')


class RoleFlowTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ws = Path(tmp.name) / 'private'
        self.ws.mkdir(mode=0o700)
        self.profile = self.ws / 'profile.yaml'
        self.profile.write_text('{"documents":{"primary_cv":"cv.txt"}}')
        self.cv = self.ws / 'cv.txt'
        self.cv.write_text('\n'.join(CV), encoding='utf-8')
        self.plan = self.ws / '.career-copilot-initial-plan.json'
        self.proposer = Mock(return_value=PROPOSAL)

    def flow(self, mode='explore', answers=(), reviewed=True, check=None):
        output = io.StringIO()
        replies = iter(answers)

        def ask(message):
            output.write(message + '\n')
            if check:
                check(message, output.getvalue())
            return next(replies)

        with contextlib.redirect_stdout(output):
            state = run(str(self.ws), mode, 'es', reviewed, ask, self.proposer)
        return state, output.getvalue()

    def test_exact_b_then_separate_confirmation_and_fresh_resume(self):
        original = {p: p.read_bytes() for p in (self.cv, self.profile)}

        def verify_before_input(prompt, shown):
            self.assertFalse(self.plan.exists())
            if 'GUARDAR' in prompt:
                preview = shown.split('Vista previa', 1)[1]
                self.assertIn('capacitación', preview)
                self.assertNotIn('dependencias', preview)

        status, text = self.flow(answers=(*CV, 'B', 'GUARDAR'), check=verify_before_input)
        self.assertEqual(status, 'saved')
        self.proposer.assert_called_once_with({'E1': CV[0], 'E2': CV[1]}, 'es')
        self.assertTrue(all(quote in text for quote in CV))
        saved = json.loads(self.plan.read_bytes())
        self.assertEqual(len(saved['steps']), 1)
        self.assertIn('capacitación', saved['steps'][0]['action'])
        self.assertNotIn(CV[1], str(saved))
        raw = self.plan.read_bytes()
        self.assertEqual({p: p.read_bytes() for p in original}, original)
        with patch('role_flow.cv_bytes', side_effect=AssertionError('unexpected CV read')), patch('role_flow.active_configuration', side_effect=AssertionError('unexpected profile read')):
            status, text = self.flow(mode='resume', reviewed=False)
        self.assertEqual(status, 'resumed')
        self.assertIn(saved['steps'][0]['action'], text)
        self.assertNotIn('GUARDAR', text)
        self.assertNotIn(CV[0], text)
        self.assertEqual(self.plan.read_bytes(), raw)

    def test_selection_is_not_consent(self):
        for choice, confirmation in [('A', 'sí'), ('AMBOS', ''), ('NINGUNO', None)]:
            with self.subTest(choice=choice):
                answers = (*CV, choice) if confirmation is None else (*CV, choice, confirmation)
                self.assertEqual(self.flow(answers=answers)[0], 'not_saved')
                self.assertFalse(self.plan.exists())

    def test_unknown_evidence_and_injected_claims_fail_closed(self):
        for result in ([*PROPOSAL[:1], {'evidence': 'E9', 'role': 'change'}],
                       [{**PROPOSAL[0], 'fact': 'inventado'}, PROPOSAL[1]],
                       [PROPOSAL[0], PROPOSAL[0]],
                       [{**PROPOSAL[0], 'role': 'inventado'}, PROPOSAL[1]]):
            self.proposer.return_value = result
            status, text = self.flow(answers=CV)
            self.assertEqual(status, 'needs_evidence')
            self.assertNotIn('inventado', text)
            self.assertNotIn('Hipótesis A', text)
            self.assertFalse(self.plan.exists())

    def test_no_review_or_nonmatching_excerpt_never_calls_model(self):
        self.assertEqual(self.flow(reviewed=False)[0], 'needs_cv')
        self.assertEqual(self.flow(answers=(CV[0], 'Afirma un logro que no está en el documento.'))[0], 'needs_evidence')
        self.proposer.assert_not_called()
        self.assertFalse(self.plan.exists())

    def test_existing_vacancy_and_interview_do_not_read_cv_or_use_model(self):
        for mode in ('vacancy', 'interview'):
            with patch('role_flow.cv_bytes', side_effect=AssertionError('unexpected CV read')):
                self.assertEqual(self.flow(mode=mode)[0], mode)
                self.assertEqual(self.flow(mode=mode, reviewed=False)[0], 'needs_cv')
        self.proposer.assert_not_called()
        self.assertFalse(self.plan.exists())

    def test_directory_swap_after_preview_requires_new_approval(self):
        original = self.ws.with_name('moved')

        def swap(prompt, _):
            if 'GUARDAR' in prompt:
                self.ws.rename(original)
                self.ws.mkdir(mode=0o700)

        self.assertEqual(self.flow(answers=(*CV, 'A', 'GUARDAR'), check=swap)[0], 'workspace_changed')
        self.assertFalse(self.plan.exists())
        self.assertFalse((original / self.plan.name).exists())

    def test_missing_plan_never_starts_exploration(self):
        self.assertEqual(self.flow(mode='resume', reviewed=False)[0], 'not_saved')
        self.proposer.assert_not_called()
        self.assertFalse(self.plan.exists())

    def test_cli_refuses_piped_exploration_and_confirmation(self):
        p = subprocess.run([sys.executable, '-B', str(SCRIPTS / 'role_flow.py'), '--workspace', str(self.ws),
                            '--mode', 'explore', '--lang', 'es', '--confirm-reviewed-cv'],
                           input='\n'.join((*CV, 'B', 'GUARDAR')), capture_output=True, text=True, timeout=5)
        self.assertEqual(p.returncode, 2)
        self.assertIn('terminal local', p.stderr)
        self.assertFalse(self.plan.exists())
