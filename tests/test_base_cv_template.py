"""Test the editable assets through the same local reader used for CV review."""
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'career-copilot'
SPEC = importlib.util.spec_from_file_location('cc_cv_review', SKILL / 'scripts' / 'cv_review.py')
assert SPEC is not None and SPEC.loader is not None
CV_REVIEW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CV_REVIEW)


class BaseCVTemplateTests(unittest.TestCase):
    SHAPES = {
        'en': ('Full name', ['Experience', 'Leadership & Activities', 'Education', 'Skills & Interests']),
        'es': ('Nombre completo', ['Experiencia', 'Liderazgo y actividades', 'Educación', 'Habilidades e intereses']),
    }

    def test_both_templates_are_editable_without_changing_the_original(self):
        with tempfile.TemporaryDirectory() as directory:
            for lang, (name, sections) in self.SHAPES.items():
                with self.subTest(lang=lang):
                    source = SKILL / 'templates' / f'base-cv.{lang}.md'
                    original = source.read_bytes()
                    draft = Path(directory) / f'draft.{lang}.md'
                    shutil.copyfile(source, draft)
                    blank = CV_REVIEW.extract_local_text(draft)
                    self.assertNotIn('\ufffd', blank)
                    self.assertNotRegex(blank, CV_REVIEW.EMAIL_PATTERN)
                    self.assertNotRegex(blank, CV_REVIEW.PHONE_PATTERN)
                    self.assertNotRegex(blank, r'(?m)^\s*(?:\||```|!\[)|\t')
                    self.assertNotIn('<!--', blank)
                    self.assertRegex(blank, r'^\[[^\n]+\] · [^\n]+\n\n# \[[^\n]+\]\n')
                    experience = blank.split(f'## {sections[0]}\n', 1)[1].split(f'## {sections[1]}\n', 1)[0]
                    education = blank.split(f'## {sections[2]}\n', 1)[1].split(f'## {sections[3]}\n', 1)[0]
                    self.assertRegex(education, r'(?m)^\*\*\[[^\n]+\]\*\* — \[[^\n]+\]\n\n\[[^\n]+\] · \[[^\n]+\]$')
                    groups = re.findall(r'^\*\*\[[^\n]+\]\*\* — \[[^\n]+\]\n\n\*\[[^\n]+\]\* · \[[^\n]+\]\n\n((?:- \[[^\n]+\]\n)+)', experience, re.M)
                    self.assertEqual(len(groups), 2)
                    edited = blank.replace(f'[{name}]', 'CV_SINTÉTICO')
                    edited = re.sub(r'\[[^\[\]\n]+\]', 'DATO_CONFIRMADO_SINTÉTICO', edited)
                    draft.write_text(edited, encoding='utf-8')
                    extracted = CV_REVIEW.extract_local_text(draft)
                    self.assertEqual(extracted, edited)
                    self.assertRegex(extracted, r'^DATO_CONFIRMADO_SINTÉTICO · [^\n]+\n\n# CV_SINTÉTICO\n')
                    self.assertEqual(re.findall(r'^## (.+)$', extracted, re.M), sections)
                    self.assertNotRegex(extracted, r'<!--|\[')
                    self.assertEqual(source.read_bytes(), original)

    def test_readiness_points_to_the_matching_asset_without_writing(self):
        with tempfile.TemporaryDirectory() as workspace:
            for lang in self.SHAPES:
                with self.subTest(lang=lang):
                    result = subprocess.run(
                        [sys.executable, '-B', str(SKILL / 'scripts' / 'readiness.py'),
                         '--workspace', workspace, '--lang', lang, '--goal', 'vacancy'],
                        check=True, capture_output=True, text=True, timeout=15,
                    )
                    step = json.loads(result.stdout)['next_step']
                    self.assertEqual(step['item'], 'cv')
                    self.assertEqual(step['template'], f'templates/base-cv.{lang}.md')
                    self.assertTrue((SKILL / step['template']).is_file())
                    self.assertEqual(list(Path(workspace).iterdir()), [])

    def test_available_cv_goes_to_review_not_the_blank_template(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            (workspace / 'cv.md').write_text('# CV sintético\n', encoding='utf-8')
            (workspace / 'profile.yaml').write_text(json.dumps({'documents': {'primary_cv': 'cv.md'}}), encoding='utf-8')
            result = subprocess.run(
                [sys.executable, '-B', str(SKILL / 'scripts' / 'readiness.py'),
                 '--workspace', directory, '--lang', 'es', '--goal', 'vacancy'],
                check=True, capture_output=True, text=True, timeout=15,
            )
            step = json.loads(result.stdout)['next_step']
            self.assertEqual(step['item'], 'cv')
            self.assertNotIn('template', step)
            self.assertIn('CV base actual', step['text'])
