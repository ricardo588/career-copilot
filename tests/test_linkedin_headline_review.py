import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / 'skills/career-copilot'
CLI = SKILL / 'scripts/linkedin_headline_review.py'


def sample(lang='es'):
    return json.loads((SKILL / f'examples/synthetic/linkedin-headline.{lang}.json').read_text(encoding='utf-8'))


class HeadlineTests(unittest.TestCase):
    def run_cli(self, data, lang='es', expected=0):
        with tempfile.TemporaryDirectory() as tmp:
            raw = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode()
            out = subprocess.run([sys.executable, str(CLI), '--lang', lang], input=raw,
                                 cwd=tmp, capture_output=True, timeout=5)
            self.assertEqual(out.returncode, expected, out.stderr.decode())
            self.assertEqual(list(Path(tmp).iterdir()), [])
            return out

    def test_fictitious_spanish_claims_require_literal_public_support(self):
        out = self.run_cli(sample())
        self.assertEqual(out.stderr, b'')
        text = out.stdout.decode()
        got = json.loads(text)
        self.assertEqual(got['status'], 'draft')
        self.assertEqual(got['draft_headline'], 'Gestión de programas ERP | Coordinación de migraciones')
        self.assertEqual([e['evidence_id'] for e in got['support']], ['E1', 'E2'])
        self.assertEqual([e['source'] for e in got['support']], ['reviewed_cv', 'approved_story'])
        self.assertEqual([e['status'] for e in got['current_review']], ['unverified', 'supported', 'not_public'])
        self.assertNotIn('global', text)
        self.assertNotIn('PROYECTO RESERVADO', text)
        self.assertIn('no verifica', text)

    def test_keep_current_english_when_the_ordered_fragments_match(self):
        out = self.run_cli(sample('en'), 'en')
        self.assertNotIn(b'Delivery Lead', out.stdout)
        got = json.loads(out.stdout)
        self.assertEqual(got['status'], 'keep_current')
        self.assertIsNone(got['draft_headline'])
        self.assertEqual([e['status'] for e in got['current_review']], ['supported', 'supported'])
        self.assertIn('does not verify', got['note'])

    def test_empty_headline_uses_only_selected_phrases_in_user_order(self):
        data = sample('en')
        data.update(current_headline='', selected=['E2'])
        got = json.loads(self.run_cli(data, 'en').stdout)
        self.assertEqual(got['draft_headline'], 'Release coordination')
        self.assertEqual(got['current_review'], [])
        self.assertEqual([e['evidence_id'] for e in got['support']], ['E2'])
        data.update(selected=['E2', 'E1'])
        got = json.loads(self.run_cli(data, 'en').stdout)
        self.assertEqual(got['draft_headline'], 'Release coordination | ERP program delivery')

    def test_private_or_unverified_selection_never_emits_a_partial_draft(self):
        for selected in ([], ['E1', 'E3'], ['E4']):
            with self.subTest(selected=selected):
                data = sample()
                data['selected'] = selected
                out = self.run_cli(data)
                got = json.loads(out.stdout)
                self.assertEqual(got['status'], 'needs_public_selection')
                self.assertIsNone(got['draft_headline'])
                self.assertEqual(got['support'], [])
                self.assertNotIn(b'PROYECTO RESERVADO', out.stdout)

    def test_substring_or_self_declared_goal_is_not_an_approved_claim(self):
        data = sample()
        data['current_headline'] = 'Coordinación de migraciones globales | Dirección global de transformación'
        got = json.loads(self.run_cli(data).stdout)
        self.assertEqual([x['status'] for x in got['current_review']], ['no_exact_support', 'no_exact_support'])
        self.assertNotIn('global', got['draft_headline'])

    def test_invalid_fields_unknown_ids_and_conflicts_fail_without_echo(self):
        variants = []
        for key, value in [('selected', ['E9']), ('selected', ['E1', 'E1']), ('target_role', ''),
                           ('target_role', 'sensitive-control\x1b[2J'), ('schema_version', True),
                           ('current_headline', 'factual || broken'), ('other', 'sensitive-extra')]:
            data = sample(); data[key] = value; variants.append(data)
        data = sample(); data['evidence'][2]['phrase'] = data['evidence'][0]['phrase']; variants.append(data)
        data = sample(); data['evidence'][2]['id'] = data['evidence'][0]['id']; variants.append(data)
        data = sample(); data['evidence'][0]['source'] = []; variants.append(data)
        variants.append(b'{"tag":"sensitive-duplicate","tag":"sensitive-duplicate"}')
        variants.append(b'\xff'); variants.append(b'x' * 16385)
        for data in variants:
            with self.subTest(kind=type(data).__name__):
                out = self.run_cli(data, expected=2)
                self.assertEqual(out.stdout, b'')
                self.assertNotIn(b'sensitive-', out.stderr)

    def test_overlong_draft_is_not_silently_truncated(self):
        data = sample()
        data['evidence'][0]['phrase'] = 'a' * 100
        data['evidence'][1]['phrase'] = 'b' * 100
        got = json.loads(self.run_cli(data).stdout)
        self.assertEqual(got['status'], 'draft_too_long')
        self.assertIsNone(got['draft_headline'])
        self.assertEqual(got['support'], [])
