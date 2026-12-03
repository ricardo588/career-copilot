from __future__ import annotations

import json
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'skills/career-copilot/scripts/cv_format.py'
NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'


def synthetic_pdf(content: bytes) -> bytes:
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>', b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
               b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 240 150] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>',
               b'<< /Length %d >>\nstream\n' % len(content) + content + b'\nendstream',
               b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
    data = bytearray(b'%PDF-1.4\n')
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data += b'%d 0 obj\n' % i + obj + b'\nendobj\n'
    end = len(data)
    data += b'xref\n0 6\n0000000000 65535 f \n' + b''.join(b'%010d 00000 n \n' % p for p in offsets)
    data += b'trailer << /Root 1 0 R /Size 6 >>\nstartxref\n%d\n%%%%EOF\n' % end
    return bytes(data)


class FormatTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.workspace = self.root / 'private'
        self.workspace.mkdir()

    def invoke(self, cv, *extra, status=0, env=None, python_flags=()) -> Any:
        p = subprocess.run([sys.executable, *python_flags, str(SCRIPT), '--workspace', str(self.workspace),
                            '--cv', str(cv), '--lang', 'es', *extra], capture_output=True,
                           text=True, timeout=20, env=env)
        self.assertEqual(p.returncode, status, p.stderr)
        return json.loads(p.stdout) if status == 0 else p.stderr

    def test_text_observations_and_heuristics_do_not_echo_cv(self):
        cv = self.workspace / 'cv.txt'
        cv.write_text('PRIVATE_EXAMPLE\n## Experiencia\nA | B | C\nD | E | F\nG | H | I\n## Educación\n', encoding='utf-8')
        report = self.invoke(cv.name)
        self.assertEqual(report['extraction']['status'], 'text_extracted')
        self.assertEqual(report['sections_in_extracted_order'], ['experience', 'education'])
        self.assertIn('table_or_column_signal', [x['id'] for x in report['findings'] if x['kind'] == 'heuristic'])
        self.assertNotIn('PRIVATE_EXAMPLE', json.dumps(report))
        self.assertEqual(list(self.workspace.iterdir()), [cv])

    def test_docx_structure_and_safe_output(self):
        cv = self.workspace / 'cv.docx'
        with zipfile.ZipFile(cv, 'w') as z:
            z.writestr('word/document.xml', f'<w:document xmlns:w="{NS}"><w:body><w:p><w:r><w:t>Edu</w:t></w:r><w:r><w:t>cation</w:t></w:r></w:p><w:tbl/><w:sectPr><w:cols w:num="2"/><w:headerReference/><w:footerReference/></w:sectPr></w:body></w:document>')
            z.writestr('word/header1.xml', 'PRIVATE_HEADER_SENTINEL')
        before = cv.read_bytes()
        report = self.invoke(cv.name, '--output', 'format.json')
        self.assertEqual(cv.read_bytes(), before)
        self.assertEqual(report['sections_in_extracted_order'], ['education'])
        self.assertTrue({'docx_tables', 'docx_columns', 'docx_headers_footers'} <= {x['id'] for x in report['findings'] if x['kind'] == 'observed'})
        self.assertNotIn('PRIVATE_HEADER_SENTINEL', json.dumps(report))
        output = self.workspace / 'format.json'
        self.assertEqual(json.loads(output.read_text()), report)
        self.assertEqual(output.stat().st_mode & 0o777, 0o600)
        for name in (cv.name, output.name):
            self.invoke(cv.name, '--output', name, status=2)
        self.assertEqual(cv.read_bytes(), before)
        self.assertEqual(json.loads(output.read_text()), report)

    def test_unavailable_pdf_parser_and_path_boundaries(self):
        pdf = self.workspace / 'cv.pdf'
        pdf.write_bytes(b'%PDF-1.4\n')
        self.assertEqual(self.invoke(pdf.name, env={**os.environ, 'PATH': ''}, python_flags=('-S',))['extraction']['status'], 'extractor_unavailable')
        outside = self.root / 'outside.txt'
        outside.write_text('synthetic', encoding='utf-8')
        alias = self.workspace / 'alias.txt'
        alias.symlink_to(outside)
        for path in (outside, alias, '../outside.txt'):
            self.invoke(path, status=2)
        nested = self.workspace / 'nested'
        nested.mkdir()
        (nested / '.git').touch()
        self.invoke(pdf.name, '--output', 'nested/report.json', status=2)
        self.assertFalse((nested / 'report.json').exists())

    def test_repeated_text_is_not_echoed_or_claimed_as_header(self):
        cv = self.workspace / 'cv.md'
        cv.write_text('PRIVATE_REPEAT\nExperiencia\n\fPRIVATE_REPEAT\nEducación\n', encoding='utf-8')
        report = self.invoke(cv.name)
        self.assertIn('repeated_text_signal', [x['id'] for x in report['findings'] if x['kind'] == 'heuristic'])
        self.assertNotIn('PRIVATE_REPEAT', json.dumps(report))

    def test_output_does_not_follow_symlinks_or_overwrite_under_contention(self):
        cv = self.workspace / 'cv.txt'
        cv.write_text('Experience\nSYNTHETIC\nEducation\n', encoding='utf-8')
        (self.workspace / 'alias.json').symlink_to(self.root / 'outside.json')
        self.invoke(cv.name, '--output', 'alias.json', status=2)
        self.assertFalse((self.root / 'outside.json').exists())
        args = [sys.executable, str(SCRIPT), '--workspace', str(self.workspace), '--cv', cv.name,
                '--output', 'one.json']
        with ThreadPoolExecutor(max_workers=4) as pool:
            statuses = list(pool.map(lambda _: subprocess.run(args, capture_output=True, timeout=15).returncode, range(4)))
        self.assertEqual(sorted(statuses), [0, 2, 2, 2])
        self.assertEqual(json.loads((self.workspace / 'one.json').read_text())['extraction']['status'], 'text_extracted')

    def check_pdf_pair(self, method, *, env=None):
        text = self.workspace / 'text.pdf'
        scan = self.workspace / 'scan.pdf'
        text.write_bytes(synthetic_pdf(b'BT /F1 12 Tf 15 120 Td (Experience) Tj 0 -22 Td (PRIVATE_PDF_MARKER) Tj 0 -22 Td (Education) Tj ET'))
        scan.write_bytes(synthetic_pdf(b'q 10 0 0 10 0 0 cm BI /W 1 /H 1 /BPC 8 /CS /G ID \x00 EI Q'))
        before = {f: f.read_bytes() for f in (text, scan)}
        report = self.invoke(text.name, env=env)
        self.assertEqual(report['extraction']['method'], method)
        self.assertEqual(report['extraction']['status'], 'text_extracted')
        self.assertEqual(report['sections_in_extracted_order'], ['experience', 'education'])
        self.assertNotIn('PRIVATE_PDF_MARKER', json.dumps(report))
        report = self.invoke(scan.name, env=env)
        self.assertEqual(report['extraction']['method'], method)
        self.assertEqual(report['extraction']['status'], 'no_text')
        self.assertEqual({f: f.read_bytes() for f in (text, scan)}, before)
        self.assertEqual(set(self.workspace.iterdir()), set(before))

    def test_pdftotext_reads_selectable_pdf_and_reports_image_only_pdf(self):
        if not shutil.which('pdftotext'):
            if os.getenv('CAREER_COPILOT_REQUIRE_PDFTOTEXT') == '1':
                self.fail('CI requires the real pdftotext executable')
            self.skipTest('optional Poppler executable is not installed')
        self.check_pdf_pair('pdftotext')

    @unittest.skipUnless(importlib.util.find_spec('pypdf'), 'optional pypdf is not installed')
    def test_pypdf_fallback_reads_selectable_pdf_and_reports_image_only_pdf(self):
        self.check_pdf_pair('pypdf', env={**os.environ, 'PATH': ''})
