import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / 'skills/career-copilot/scripts/linkedin_profile_review.py'


class GuidedProfileTests(unittest.TestCase):
    def run_cli(self, section, lines, lang='es', expected=0):
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env.pop('PYTHONDONTWRITEBYTECODE', None)
            result = subprocess.run([sys.executable, str(CLI), '--section', section, '--lang', lang],
                                    input='\n'.join(lines) + '\n', cwd=tmp, env=env,
                                    capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            return result

    def test_headline_accepts_exact_public_wording_without_json(self):
        out = self.run_cli('headline', ['OBJETIVO PRIVADO', 'CARGO NO CONFIRMADO | Gestión de programas ERP',
                                       '1', '1', 'Gestión de programas ERP', '2', '1', 'Coordinación de migraciones',
                                       '', '1,2', 'ACEPTO'])
        self.assertNotIn('CARGO NO CONFIRMADO', out.stdout)
        self.assertNotIn('OBJETIVO PRIVADO', out.stdout)
        self.assertIn('1. Sin respaldo literal en las frases públicas ingresadas', out.stdout)
        preview, final = out.stdout.split('Texto aceptado para copiar (no publicado):\n', 1)
        wanted = 'Gestión de programas ERP | Coordinación de migraciones'
        self.assertIn(f'Vista previa:\n{wanted}\n', preview)
        self.assertEqual(final, wanted + '\n')
        self.assertIn('E1 · CV revisado', out.stdout)
        self.assertIn('E2 · Historia aprobada', out.stdout)

    def test_about_orders_whole_paragraphs_and_can_discard_independently(self):
        first = 'I coordinate platform releases.'
        second = 'I review operational handoffs with delivery teams.'
        out = self.run_cli('about', ['Release lead', 'RAW UNVERIFIED PARAGRAPH', '',
                                    '2', '1', first, '3', '1', second, '', '2,1', ''], 'en')
        self.assertIn('Preview:\n' + second + '\n\n' + first + '\n', out.stdout)
        self.assertIn('Draft discarded for this section.', out.stdout)
        self.assertNotIn('Accepted text', out.stdout)
        self.assertNotIn('RAW UNVERIFIED PARAGRAPH', out.stdout)

    def test_experience_excludes_unconfirmed_or_other_role_before_requesting_wording(self):
        first = 'Verifiqué 12 entregables con el equipo.'
        second = 'Coordiné la revisión del cierre.'
        out = self.run_cli('experience', ['Rol objetivo privado', 'Puesto y organización históricos privados',
                                         '- Texto histórico reservado', '',
                                         '2', '1', '',   # confirmed/shareable, wrong entry
                                         '1', '',        # not confirmed and shareable
                                         '1', '1','1', first, '3', '1', '1', second,
                                         '', '1,2', 'ACEPTO'])
        self.assertEqual(out.stdout.count('No se pidió ni incorporó el texto.'), 2)
        self.assertEqual(out.stdout.split('Texto aceptado para copiar (no publicado):\n', 1)[1], f'- {first}\n- {second}\n')
        for text in ('históricos privados', 'histórico reservado', 'objetivo privado'):
            self.assertNotIn(text, out.stdout)

    def test_existing_experience_only_compares_text_and_retains_without_confirmation(self):
        line = 'Checked the handoff against the signed checklist.'
        out = self.run_cli('experience', ['Delivery lead', 'Historical role at Example Company', '- '+line, '',
                                         '1', '1', '1', line, '', '1'], 'en')
        self.assertIn('You can keep the current section', out.stdout)
        self.assertNotIn('[ACCEPT]', out.stdout)
        self.assertNotIn('Historical role at Example Company', out.stdout)
        self.assertNotIn('Preview:', out.stdout)

    def test_invalid_selection_recovers_without_exposing_unapproved_content(self):
        out = self.run_cli('headline', ['Rol', '', '1', '1', 'Gestión ERP', '', '9', '1,1', '1', 'ACEPTO'])
        self.assertEqual(out.stdout.count('Selección no válida'), 2)
        self.assertIn('Texto aceptado para copiar', out.stdout)

    def test_eof_bad_approval_no_evidence_and_unsafe_input_do_not_yield_a_copy_block(self):
        for lines in (['Lead', '', ''], ['Lead', '', '1', '1', 'ERP delivery', '', '1'],
                      ['Lead', '', '1', '1', 'ERP delivery', '', '1', 'yes']):
            out = self.run_cli('headline', lines, 'en')
            self.assertNotIn('Accepted text', out.stdout)
        for raw in ('unsafe\x1b[2J', 'x' * 401):
            out = self.run_cli('headline', ['Lead', raw], 'en', expected=2)
            self.assertNotIn(raw, out.stderr + out.stdout)
            self.assertNotIn('Accepted text', out.stdout)
