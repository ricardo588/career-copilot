import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'skills/career-copilot/scripts/practice_evidence.py'
EXAMPLE = SCRIPT.parents[1] / 'examples/synthetic/practice-evidence.json'


def fixture():
    return {
        'sample': [
            {'id': 'V1', 'source': 'Posting 1', 'requirements': {'sql': 'SQL for analysis', 'bi': 'Dashboards'}},
            {'id': 'V2', 'source': 'Posting 2', 'requirements': {'sql': 'Analyze data with SQL'}},
            {'id': 'V3', 'source': 'Posting 3', 'requirements': {'bi': 'Build dashboards', 'cloud': 'Cloud experience'}},
        ],
        'assessment': {'sql': 'confirmed_gap', 'bi': 'missing_evidence'},
    }


def plan(requirement='sql'):
    return {'requirement': requirement, 'exercise': 'Analyze a public dataset',
            'review_on': '2027-03-03', 'expected_evidence': 'One reproducible SQL script'}


class PracticeEvidenceTests(unittest.TestCase):
    def run_cli(self, data, lang='en'):
        payload = data if isinstance(data, str) else json.dumps(data)
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env.pop('PYTHONDONTWRITEBYTECODE', None)
            p = subprocess.run([sys.executable, str(SCRIPT), '--lang', lang], input=payload,
                               text=True, capture_output=True, cwd=tmp, env=env, timeout=5)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            return p

    def test_sample_uses_unique_opportunities_and_exact_source_excerpts(self):
        p = self.run_cli(fixture())
        self.assertEqual(p.returncode, 0, p.stderr)
        result = json.loads(p.stdout)
        self.assertEqual(result['sample_size'], 3)
        entries = {r['requirement']: r for r in result['requirements']}
        self.assertEqual(entries['sql']['count'], 2)
        self.assertEqual(entries['sql']['sources'], [
            {'id': 'V1', 'source': 'Posting 1', 'excerpt': 'SQL for analysis'},
            {'id': 'V2', 'source': 'Posting 2', 'excerpt': 'Analyze data with SQL'},
        ])
        self.assertEqual(entries['bi']['status'], 'missing_evidence')
        self.assertEqual(entries['cloud']['status'], 'unassessed')
        self.assertIsNone(result['practice'])
        self.assertEqual(result['scope'], 'reviewed_sample_only')

    def test_only_explicitly_chosen_gap_produces_a_pending_plan(self):
        data = dict(fixture(), practice=plan())
        r = self.run_cli(data, 'es')
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out['practice'], dict(plan(), status='pending_review'))
        self.assertIn('Ni una práctica ni un curso terminado acreditan', out['note'])
        self.assertIn('práctica', out['note'])

    def test_missing_evidence_and_unassessed_are_never_treated_as_gaps(self):
        data = fixture()
        data['sample'][0]['requirements']['python'] = 'Use Python'
        data['assessment']['python'] = 'evidenced'
        for key in ('bi', 'cloud', 'python', 'other'):
            with self.subTest(key=key):
                p = self.run_cli(dict(data, practice=plan(key)))
                self.assertEqual(p.returncode, 2)
                self.assertEqual(p.stdout, '')
                self.assertIn('practice.requirement', p.stderr)

    def test_frequency_does_not_change_status_and_empty_vacancy_stays_in_denominator(self):
        data = fixture()
        data['sample'].append({'id': 'V4', 'source': 'Posting 4', 'requirements': {}})
        data['assessment'] = {'bi': 'evidenced'}
        p = self.run_cli(data)
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout)
        self.assertEqual(out['sample_size'], 4)
        self.assertEqual([(r['requirement'], r['count'], r['status']) for r in out['requirements']],
                         [('bi', 2, 'evidenced'), ('sql', 2, 'unassessed'), ('cloud', 1, 'unassessed')])
        self.assertIsNone(out['practice'])

    def test_shipped_example_preserves_excerpts_and_schema_across_locales(self):
        data = EXAMPLE.read_text(encoding='utf-8')
        outputs = {}
        for lang in ('en', 'es'):
            with self.subTest(lang=lang):
                p = self.run_cli(data, lang)
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertEqual(p.stderr, '')
                outputs[lang] = json.loads(p.stdout)
        self.assertNotEqual(outputs['en'].pop('note'), outputs['es'].pop('note'))
        self.assertEqual(outputs['en'], outputs['es'])
        out = outputs['es']
        self.assertEqual(out['practice']['status'], 'pending_review')
        self.assertEqual(out['requirements'][0]['sources'][1]['excerpt'], 'Diseño de tableros')

    def test_invalid_inputs_fail_without_echoing_private_values(self):
        data = fixture()
        for obj in [dict(data, sample=[]), dict(data, sample=[*data['sample'],
                    {'id': 'v1', 'source': 'secret source', 'requirements': {}}]),
                    dict(data, assessment={'sql': 'secret source'}),
                    dict(data, assessment={'sql': 'confirmed_gap', 'unknown': 'evidenced'}),
                    dict(data, practice=dict(plan(), review_on='2027-02-29')),
                    dict(data, practice=dict(plan(), course_completed=True)),
                    dict(data, practice=dict(plan(), claimed_experience='secret source')),
                    '{"sample":[], "sample":[]}', 'x' * 100_001]:
            with self.subTest(type=type(obj).__name__):
                p = self.run_cli(obj)
                self.assertEqual(p.returncode, 2)
                self.assertEqual(p.stdout, '')
                self.assertNotIn('secret source', p.stderr)

    def test_neither_no_requirements_nor_course_completion_claims_experience(self):
        data = {'sample': [{'id': 'v1', 'source': 'Public posting', 'requirements': {}}]}
        p = self.run_cli(data)
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout)
        self.assertEqual(out['sample_size'], 1)
        self.assertEqual(out['requirements'], [])
        self.assertIsNone(out['practice'])
        self.assertIn('does not establish', out['note'])

    def test_untrusted_text_cannot_emit_terminal_control_characters(self):
        data = fixture()
        data['sample'][0]['source'] = 'unsafe\x1b[2J'
        p = self.run_cli(data, 'es')
        self.assertEqual(p.returncode, 2)
        self.assertIn('Entrada inválida', p.stderr)
        self.assertNotIn('unsafe', p.stderr)
