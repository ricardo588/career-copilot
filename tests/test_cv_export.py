import errno
import io
import os
from pathlib import Path
import pty
import select
import stat
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/career-copilot/scripts'
sys.path.insert(0, str(SCRIPTS))
from cv_format import docx

CLI = SCRIPTS / 'cv_export.py'
SOURCE = '''Monterrey · ana@example.org · https://example.org/cv

# Ana Muñoz

## Experiencia
**Equipo Núcleo** — *Directora de Operaciones* · 2021–2024
- Validé 12 entregables & revisé el cierre.

## Liderazgo y actividades
Mentoría técnica.
## Educación
Ingeniería.
## Habilidades e intereses
Inglés, francés y música.
'''
EXPECTED = SOURCE.replace('\n\n', '\n').replace('**', '').replace('*', '')
EXPECTED = '\n'.join(line.lstrip('# ').removeprefix('- ') for line in EXPECTED.splitlines())


class CVExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.source = self.root / 'base.md'
        self.target = self.root / 'export.docx'
        self.source.write_text(SOURCE, encoding='utf-8')

    def args(self, source='base.md', output='export.docx', root=None):
        return [sys.executable, '-B', str(CLI), '--workspace', str(root or self.root), '--cv', source,
                '--output', output, '--lang', 'es']

    def cli(self, *extra, **kwargs):
        return subprocess.run(self.args(**kwargs) + list(extra), input='EXPORTAR\n', text=True, capture_output=True, timeout=5)

    def tty(self, reply=b'EXPORTAR\n', before_reply=None, **kwargs):
        master, slave = pty.openpty()
        proc = subprocess.Popen(self.args(**kwargs) + ['--write'], stdin=slave, stdout=slave, stderr=slave)
        os.close(slave)
        data = b''
        deadline = time.monotonic() + 8
        replied = False
        try:
            while True:
                if not select.select([master], [], [], max(0, deadline-time.monotonic()))[0]:
                    self.fail('PTY timed out')
                try:
                    more = os.read(master, 4096)
                except OSError as exc:
                    if exc.errno != errno.EIO:
                        raise
                    break
                if not more:
                    break
                data += more
                if not replied and b'[EXPORTAR]:' in data:
                    if before_reply:
                        before_reply()
                    os.write(master, reply)
                    replied = True
            return proc.wait(timeout=3), data.decode()
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            os.close(master)

    def test_preview_only_and_reject_piped_approval(self):
        preview = self.cli()
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn('Vista previa', preview.stdout)
        self.assertNotIn('Ana', preview.stdout)
        self.assertEqual(self.cli('--write').returncode, 2)
        self.assertEqual(set(self.root.iterdir()), {self.source})

    def test_exact_paragraphs_owner_only_package_and_no_overwrite(self):
        code, output = self.tty()
        self.assertEqual(code, 0, output)
        original = self.target.read_bytes()
        paragraphs, layout = docx(original)
        self.assertEqual(paragraphs, EXPECTED)
        self.assertEqual(layout, {'docx_tables': 0, 'docx_columns': 0, 'docx_headers_footers': 0})
        self.assertEqual(stat.S_IMODE(self.target.stat().st_mode), 0o600)
        self.assertEqual(self.source.read_bytes(), SOURCE.encode())
        with zipfile.ZipFile(io.BytesIO(original)) as package:
            self.assertIsNone(package.testzip())
            self.assertNotIn('docProps/core.xml', package.namelist())
            self.assertNotIn(b'TargetMode=', package.read('word/_rels/document.xml.rels'))
            self.assertIn(b'w:numPr', package.read('word/document.xml'))
        self.assertEqual(self.tty()[0], 2)
        self.assertEqual(self.target.read_bytes(), original)
        self.assertEqual(set(self.root.iterdir()), {self.source, self.target})

    def test_refusal_and_stale_source_or_replaced_workspace_write_nothing(self):
        self.assertEqual(self.tty(b'NO\n')[0], 1)
        self.assertFalse(self.target.exists())
        self.assertEqual(self.tty(before_reply=lambda: self.source.write_text(SOURCE + 'Cambio.', encoding='utf-8'))[0], 2)
        self.assertFalse(self.target.exists())
        workspace = self.root / 'work'
        workspace.mkdir()
        (workspace / 'base.md').write_text(SOURCE, encoding='utf-8')
        moved = self.root / 'moved'
        def replace_workspace():
            workspace.rename(moved)
            workspace.mkdir()
            (workspace / 'base.md').write_text(SOURCE, encoding='utf-8')
        self.assertEqual(self.tty(root=workspace, before_reply=replace_workspace)[0], 2)
        self.assertFalse((workspace / 'export.docx').exists())
        self.assertFalse((moved / 'export.docx').exists())

    def test_reject_marked_internal_or_unsupported_content_before_preview(self):
        for marker in ('<!--nota interna-->', '[Cantidad pendiente]', 'TBD', '```python', '---',
                       'Nota interna: no publicar', '1. lista numerada', '    - Párrafo indentado', 'fragmento `literal`', '\x00'):
            with self.subTest(marker=marker):
                self.source.write_text(SOURCE + marker + '\n', encoding='utf-8')
                out = self.cli()
                self.assertEqual(out.returncode, 2)
                self.assertNotIn(marker, out.stdout + out.stderr)
                self.assertFalse(self.target.exists())

    def test_refuses_git_symlinks_escape_and_late_collision(self):
        outside = self.root / 'next'
        outside.mkdir()
        (self.root / 'link').symlink_to(outside, target_is_directory=True)
        (self.root / 'alias.md').symlink_to(self.source)
        self.assertEqual(self.cli(output='link/cv.docx').returncode, 2)
        self.assertEqual(self.cli(source='alias.md').returncode, 2)
        self.assertEqual(self.cli(output='../cv.docx').returncode, 2)
        (outside / '.git').mkdir()
        self.assertEqual(self.cli(output='next/cv.docx').returncode, 2)
        self.assertEqual(self.tty(before_reply=lambda: self.target.write_bytes(b'pre-existing'))[0], 2)
        self.assertEqual(self.target.read_bytes(), b'pre-existing')
        self.assertFalse(list(self.root.glob('.*.tmp')))
