#!/usr/bin/env python3
"""Check the readability of a local CV; no vacancy or matrix is needed."""
from __future__ import annotations

import argparse
from collections import Counter
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import zipfile
from xml.etree import ElementTree

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from cv_review import WORD_XML, decode_plain_text, docx_paragraph_text, text_quality
from provider_selection import SelectionError
from readiness import UnsafeWorkspace, Workspace, workspace_access

MAX_FILE = 12 * 1024 * 1024
MAX_TEXT = 2 * 1024 * 1024
FORMATS = {'.md', '.txt', '.docx', '.pdf'}
HEADINGS = {
    'summary': {'summary', 'professional summary', 'profile', 'resumen', 'resumen profesional', 'perfil profesional'},
    'experience': {'experience', 'professional experience', 'employment', 'work experience', 'experiencia', 'experiencia profesional', 'experiencia laboral'},
    'leadership_activities': {'leadership & activities', 'leadership and activities', 'liderazgo y actividades', 'projects', 'proyectos'},
    'education': {'education', 'educación', 'educacion', 'formación', 'formación académica'},
    'skills': {'skills', 'skills & interests', 'skills and interests', 'habilidades', 'habilidades e intereses', 'competencias'},
    'certifications': {'certifications', 'certificaciones'},
    'languages': {'languages', 'idiomas'},
}
HEADING_ID = {alias: key for key, group in HEADINGS.items() for alias in group}


class InputError(ValueError):
    pass


def cv_bytes(workspace: Workspace, path: str) -> bytes:
    with workspace.parent(path) as (fd, name):
        source = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        with os.fdopen(source, 'rb') as handle:
            info = os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_FILE:
                raise InputError
            data = handle.read(MAX_FILE + 1)
            if len(data) > MAX_FILE:
                raise InputError
            return data


def docx(data: bytes) -> tuple[str, dict[str, int]]:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        member = archive.getinfo('word/document.xml')
        if member.file_size > MAX_TEXT:
            raise InputError
        xml = archive.read(member)
        parts = {name for name in archive.namelist() if re.fullmatch(r'word/(?:header|footer)[^/]*\.xml', name)}
    # OOXML document bodies do not need entity definitions.
    if re.search(rb'<!\s*(?:DOCTYPE|ENTITY)', xml, re.I) or b'\0' in xml:
        raise InputError
    root = ElementTree.fromstring(xml)
    if root.tag != WORD_XML + 'document':
        raise InputError
    n = WORD_XML
    layouts = {
        'docx_tables': sum(1 for _ in root.iter(n + 'tbl')),
        'docx_columns': sum(1 for e in root.iter(n + 'cols')
                            if (e.get(n + 'num', '1').isdigit() and e.get(n + 'num', '1').lstrip('0') not in ('', '1'))
                            or len(e.findall(n + 'col')) > 1),
        'docx_headers_footers': max(len(parts), sum(1 for n1 in ('headerReference', 'footerReference') for _ in root.iter(n + n1))),
    }
    return docx_paragraph_text(root), layouts


# Use only a local reader and pass the file bytes on stdin, not a private filename.
_PDF_FALLBACK = '''
import io, sys
try:
    from pypdf import PdfReader
except ImportError:
    sys.exit(3)
try:
    reader = PdfReader(io.BytesIO(sys.stdin.buffer.read()))
    if reader.is_encrypted or len(reader.pages) > 30:
        sys.exit(2)
    remaining = 2097152
    for page in reader.pages:
        text = ((page.extract_text() or '') + '\\f').encode('utf-8', 'replace')
        if len(text) > remaining:
            sys.exit(2)
        sys.stdout.buffer.write(text)
        remaining -= len(text)
except Exception:
    sys.exit(2)
'''


def pdf(data: bytes, *, python_site: bool) -> tuple[str, str | None, str]:
    extractor = shutil.which('pdftotext')
    if extractor:
        method = 'pdftotext'
        cmd = [extractor, '-enc', 'UTF-8', '-l', '31', '-', '-']
    else:
        method = 'pypdf'
        cmd = [sys.executable, '-E', '-B', *([] if python_site else ['-S']), '-c', _PDF_FALLBACK]
    try:
        result = subprocess.run(cmd, input=data, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=12)
    except FileNotFoundError:
        return '', None, 'extractor_unavailable'
    except (OSError, subprocess.TimeoutExpired):
        return '', method, 'extraction_failed'
    if method == 'pypdf' and result.returncode == 3:
        return '', None, 'extractor_unavailable'
    if result.returncode != 0 or len(result.stdout) > MAX_TEXT or result.stdout.count(b'\f') > 30:
        return '', method, 'extraction_failed'
    return decode_plain_text(result.stdout), method, 'ok'


def inspect(data: bytes, suffix: str, lang: str) -> dict:
    es = lang == 'es'
    findings: list[dict] = []

    def add(code, kind, en, spanish, count=None):
        item = {'id': code, 'kind': kind, 'recommendation': spanish if es else en}
        if count is not None:
            item['count'] = count
        findings.append(item)

    text, observed, state = '', {}, 'ok'
    method: str | None = 'plain_text'
    if suffix == '.pdf':
        text, method, state = pdf(data, python_site=not sys.flags.no_site)
    elif suffix == '.docx':
        method = 'docx_body_xml'
        try:
            text, observed = docx(data)
        except (InputError, OSError, ValueError, KeyError, zipfile.BadZipFile, ElementTree.ParseError, RuntimeError):
            state = 'extraction_failed'
    else:
        text = decode_plain_text(data)
    measured = text_quality(text.replace('\f', '\n'))
    sections: list[str] = []
    if state == 'ok' and not any(c.isalnum() for c in text):
        state = 'no_text'
    if state == 'ok':
        state = 'text_extracted'
        for line in text.splitlines():
            normal = line.strip().strip('#*_: ').casefold()
            section = HEADING_ID.get(normal)
            if section and section not in sections:
                sections.append(section)
        add('extracted_reading_order', 'observed', 'Compare the detected heading order with the original; check dates and contact details yourself.',
            'Compara el orden de encabezados detectados con el original; verifica tú las fechas y los datos de contacto.')
        if not sections:
            add('headings_not_recognized', 'unverified', 'No recognized headings were identified. This does not prove any section is missing.',
                'No se identificaron encabezados conocidos. Eso no prueba que falte una sección.')
        if '\ufffd' in text or measured['printable_ratio'] < 0.95:
            add('character_signal', 'heuristic', 'Some characters may not have extracted correctly; check accents, bullets and symbols.',
                'Algunos caracteres quizá no se extrajeron bien; revisa acentos, viñetas y símbolos.')
        if measured['words'] < 80:
            add('short_extracted_text', 'heuristic', 'Little text was extracted. Compare with the original; a short CV can be intentional.',
                'Se extrajo poco texto. Compáralo con el original; un CV breve puede ser intencional.')
        rows = [line.strip() for line in text.splitlines() if line.strip()]
        table_like = sum(1 for line in rows if line.count('|') >= 2 or line.count('\t') >= 2)
        if table_like >= 3 or sum(len(line) > 240 for line in rows) >= 3:
            add('table_or_column_signal', 'heuristic', 'Check for tables, columns or lines that may merge. Consider one column for critical text.',
                'Revisa si hay tablas, columnas o líneas que se mezclen. Considera una sola columna para el texto esencial.', table_like)
        pages = [[line.strip() for line in p.splitlines() if line.strip()] for p in text.split('\f') if p.strip()]
        edges: Counter = Counter(line for lines in pages for line in set(lines[:2] + lines[-2:]))
        repeated = sum(n >= 2 for n in edges.values()) if len(pages) > 1 else sum(n >= 3 for n in Counter(rows).values())
        if repeated:
            add('repeated_text_signal', 'heuristic', 'Repeated text may be in headers or footers. Keep essential information in the body.',
                'El texto repetido podría estar en encabezados o pies. Coloca lo indispensable en el cuerpo.', repeated)
    elif state == 'extractor_unavailable':
        add(state, 'unverified', 'No local PDF reader is available. Use a local text export or an installed PDF reader.',
            'No hay lector local de PDF. Usa una exportación local a texto o un lector de PDF ya instalado.')
    elif state == 'no_text':
        add(state, 'observed', 'No usable text was extracted. If this is an image-only scan, use a text-based export or local OCR and verify it.',
            'No se extrajo texto utilizable. Si es un escaneo de imagen, usa una exportación con texto u OCR local y verifícalo.')
    else:
        add(state, 'unverified', 'The local extraction failed or exceeded limits. Try a new local export or a plain-text copy.',
            'La extracción local falló o excedió los límites. Prueba con otra exportación local o una copia en texto plano.')
    for code, count in observed.items():
        if not count:
            continue
        if code == 'docx_headers_footers':
            add(code, 'observed', 'The DOCX defines headers or footers; their content was not read. Check that essentials are in the body.',
                'El DOCX define encabezados o pies; no se leyó su contenido. Verifica que lo indispensable esté en el cuerpo.', count)
        elif code == 'docx_tables':
            add(code, 'observed', 'The DOCX contains tables. Compare the local reading order with the visual order.',
                'El DOCX contiene tablas. Compara el orden de lectura local con el orden visual.', count)
        else:
            add(code, 'observed', 'The DOCX declares multiple columns. Check the body order or use one column.',
                'El DOCX declara varias columnas. Revisa el orden del cuerpo o usa una sola columna.', count)
    return {'schema_version': 1, 'language': lang, 'mode': 'local_format_only', 'format': suffix[1:],
            'extraction': {'status': state, 'method': method, **(measured if state in ('text_extracted', 'no_text') else {})},
            'sections_in_extracted_order': sections, 'findings': findings,
            'limits': ('No mide compatibilidad ATS ni confirma que se extrajo todo; no se comparó con una vacante.' if es else
                       'This is not an ATS compatibility test or proof of complete extraction; no vacancy was compared.')}


def save_report(workspace: Workspace, path: str, report: str) -> None:
    if Path(path).suffix.casefold() != '.json':
        raise InputError
    with workspace.parent(path) as (parent, name):
        fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as handle:
                handle.write(report + '\n')
                handle.flush()
                os.fsync(handle.fileno())
        except (OSError, ValueError):
            os.unlink(name, dir_fd=parent)
            raise


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace', required=True, help='Existing private workspace outside Git and the installation')
    p.add_argument('--cv', required=True, help='Approved local file inside that workspace: .txt, .md, .docx or .pdf')
    p.add_argument('--lang', choices=('en', 'es'), default='en')
    p.add_argument('--output', help='Optional new JSON file within the workspace; never overwrites')
    args = p.parse_args()
    try:
        with workspace_access(args.workspace) as ws:
            suffix = Path(args.cv).suffix.casefold()
            if ws is None or suffix not in FORMATS:
                raise InputError
            data = cv_bytes(ws, args.cv)
            result = json.dumps(inspect(data, suffix, args.lang), indent=2, ensure_ascii=False)
            if args.output is not None:
                save_report(ws, args.output, result)
        print(result)
        return 0
    except (OSError, UnsafeWorkspace, SelectionError, ValueError):
        print('ERROR: se requiere un CV local seguro y, si se indica, una salida JSON nueva dentro de la carpeta privada.' if args.lang == 'es' else
              'ERROR: use a safe local CV and, if requested, a new JSON output inside the private workspace.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
