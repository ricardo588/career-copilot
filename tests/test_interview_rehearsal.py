import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / 'skills/career-copilot/scripts/interview_rehearsal.py'


class InterviewRehearsalTests(unittest.TestCase):
    def run_cli(self, replies, lang='es'):
        with tempfile.TemporaryDirectory() as tmp:
            out = subprocess.run([sys.executable, str(CLI), '--lang', lang], input='\n'.join(replies) + '\n',
                                 cwd=tmp, env={k: v for k, v in os.environ.items() if k != 'PYTHONDONTWRITEBYTECODE'},
                                 capture_output=True, text=True, timeout=5)
            self.assertEqual(out.stderr, '')
            self.assertEqual(list(Path(tmp).iterdir()), [])
            return out

    def test_result_gap_then_retry_compare_literal_evidence(self):
        first = 'En una migración, prioricé los bloqueos y el equipo terminó.'
        second = 'En una migración, prioricé los bloqueos. Validamos el cierre con la lista de entregables.'
        out = self.run_cli([first, 'una migración', 'prioricé los bloqueos', '', second,
                            'una migración', 'prioricé los bloqueos', 'Validamos el cierre con la lista de entregables.'])
        self.assertEqual(out.returncode, 0)
        text = out.stdout
        for ordered in ('Pregunta:', 'Repregunta (segundo intento):', 'Comparación de los dos intentos'):
            self.assertIn(ordered, text)
        self.assertLess(text.index('Repregunta'), text.index('Comparación'))
        self.assertIn('¿Qué resultado puedes respaldar y cómo lo comprobaste?', text)
        self.assertIn('«prioricé los bloqueos»', text)
        self.assertIn('«Validamos el cierre con la lista de entregables.»', text)
        self.assertIn('fragmento añadido', text)
        self.assertIn('no verifica hechos', text)

    def test_rejects_claim_absent_from_attempt_without_echo_or_comparison(self):
        out = self.run_cli(['Describí un proyecto.', 'MÉTRICA_NO_DICHA', '/salir'])
        self.assertEqual(out.returncode, 0)
        self.assertIn('no aparece literalmente', out.stdout)
        self.assertNotIn('MÉTRICA_NO_DICHA', out.stdout)
        self.assertNotIn('Comparación', out.stdout)

    def test_quit_before_retry_does_not_report_comparison(self):
        out = self.run_cli(['Relaté un proyecto.', 'un proyecto', '', '', '/salir'])
        self.assertEqual(out.returncode, 0)
        self.assertIn('Repregunta', out.stdout)
        self.assertIn('¿Qué hiciste tú', out.stdout)
        self.assertNotIn('Comparación', out.stdout)

    def test_all_marked_prompts_for_source_not_more_impact(self):
        out = self.run_cli(['I led the handoff and both teams signed the checklist.', 'the handoff', 'I led',
                            'signed the checklist', 'I led the handoff and both teams signed the checklist.',
                            'the handoff', 'I led', 'signed the checklist'], 'en')
        self.assertEqual(out.returncode, 0)
        self.assertIn('What record or observation supports that result', out.stdout)
        self.assertIn('unchanged excerpt', out.stdout)
        self.assertNotIn('score:', out.stdout)

    def test_control_text_and_oversized_answer_do_not_reach_terminal(self):
        for answer in ('marker\x1b[2J', 'x' * 1501):
            with self.subTest(size=len(answer)):
                out = self.run_cli([answer])
                self.assertEqual(out.returncode, 2)
                self.assertNotIn(answer, out.stdout)
                self.assertNotIn('Comparación', out.stdout)

    def test_removed_or_rewritten_excerpt_is_not_scored_as_an_improvement(self):
        out = self.run_cli(['En el proyecto, prioricé y contrasté la entrega con una lista.',
                            'En el proyecto', 'prioricé', 'contrasté la entrega con una lista',
                            'En el proyecto, coordiné el relevo.', 'En el proyecto', 'coordiné', ''])
        self.assertEqual(out.returncode, 0)
        self.assertIn('fragmento distinto', out.stdout)
        self.assertIn('fragmento retirado', out.stdout)
        self.assertNotIn('mejora demostrada', out.stdout)

    def test_first_unmarked_criterion_drives_exactly_one_question(self):
        out = self.run_cli(['Hablé de mi experiencia.', '', '', '', '/salir'])
        self.assertEqual(out.returncode, 0)
        self.assertEqual(out.stdout.count('Repregunta (segundo intento):'), 1)
        self.assertIn('¿Qué parte de tu ejemplo responde directamente a la pregunta?', out.stdout)

    def test_bad_marks_retry_the_same_field_without_restarting(self):
        out = self.run_cli(['Había un bloqueo. Priorizamos el trabajo.', '#9', 'texto ausente', '#1',
                            '#2', '', 'Había un bloqueo. Priorizamos el trabajo. Revisé el cierre.',
                            '#1', '#2', '#9', '#3'])
        self.assertEqual(out.returncode, 0)
        self.assertEqual(out.stdout.count('Responde en una línea'), 2)
        self.assertEqual(out.stdout.count('no aparece literalmente'), 1)
        self.assertEqual(out.stdout.count('El número no está en este intento'), 2)
        final = out.stdout.split('Comparación de los dos intentos', 1)[1]
        self.assertIn('«Priorizamos el trabajo.» → 2) «Priorizamos el trabajo.»', final)
        self.assertIn('sin fragmento → 2) «Revisé el cierre.»', final)
        self.assertNotIn('texto ausente', out.stdout)

    def test_numbered_weak_result_still_gets_evidence_follow_up(self):
        out = self.run_cli(['A release was blocked. I moved the review earlier. It went well.', '#1', '#2', '#3',
                            'A release was blocked. I moved the review earlier. I had no record of the outcome.',
                            '#1', '#2', '#3'], 'en')
        self.assertEqual(out.returncode, 0)
        self.assertIn('What record or observation supports that result', out.stdout)
        self.assertIn('«It went well.» → 2) «I had no record of the outcome.» (different excerpt)', out.stdout)
        self.assertIn('does not verify facts', out.stdout)

    def test_unavailable_shortcut_still_allows_literal_selection(self):
        line = 'Primera ' + 'x' * 240 + '. Segunda.'
        out = self.run_cli([line, '#2', 'Primera', '', '', '/salir'])
        self.assertEqual(out.returncode, 0)
        self.assertNotIn('x' * 240, out.stdout)
        self.assertIn('#1 «Segunda.»', out.stdout)
        self.assertIn('Pertinencia: «Primera»', out.stdout)

    def test_numbered_and_literal_selections_produce_the_same_comparison(self):
        first = ['The rollout stalled.', 'I moved the review.', 'It went well.']
        second = ['The rollout stalled.', 'I moved the review.', 'I did not have a record.']
        numbers = ['#1', '#2', '#3']
        literal = self.run_cli([' '.join(first), *first, ' '.join(second), *second], 'en')
        numbered = self.run_cli([' '.join(first), *numbers, ' '.join(second), *numbers], 'en')
        heading = 'Comparison of the two attempts'
        for result in (literal, numbered):
            self.assertEqual(result.returncode, 0)
            self.assertIn(heading, result.stdout)
        self.assertEqual(literal.stdout.split(heading, 1)[1], numbered.stdout.split(heading, 1)[1])

    def test_stdin_closes_during_final_selection_without_partial_comparison(self):
        out = self.run_cli(['Había un bloqueo.', '#1', '', '', 'Actué.', '#1', '#1'])
        self.assertEqual(out.returncode, 0)
        self.assertIn('Práctica interrumpida', out.stdout)
        self.assertNotIn('Comparación de los dos intentos', out.stdout)
