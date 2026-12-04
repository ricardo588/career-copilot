#!/usr/bin/env python3
"""Export one reviewed Markdown base CV to a new private editable DOCX."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata
from uuid import uuid4
from xml.etree import ElementTree as ET
import zipfile

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from cv_format import docx
from provider_selection import SelectionError, _ensure_workspace_not_git
from readiness import workspace_access

MAX_SOURCE = 128 * 1024
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
PKG = 'http://schemas.openxmlformats.org/package/2006/'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
XML_SPACE = '{http://www.w3.org/XML/1998/namespace}space'
ET.register_namespace('w', W)
INLINE = re.compile(r'\*\*([^*]+)\*\*|\*([^*]+)\*')
PRIVATE_MARK = re.compile(r'\b(?:TODO|TBD|FIXME|POR CONFIRMAR|PENDIENTE DE CONFIRMAR|NOTA INTERNA|INTERNAL NOTE)\b', re.I)
STOP_SYNTAX = re.compile(r'(?:^\s|^[+>|]|^\d+[.)]\s|^#{4,}|^#(?!#{0,2} )|^[\-=]{2,}$|^[*-]{2,}$|^_+\s*$|^-(?! ))')
MESSAGES = {
    'en': ('Preview (no write)', 'Source', 'New output', 'Paragraphs', 'EXPORT',
           'Type [{token}]: only if you reviewed and approved this source and want this exact new file: ',
           'A local terminal is required to approve writing.', 'No file was created.',
           'New DOCX created and checked.', 'Expected a supported reviewed Markdown CV and a safe, unused DOCX destination.',
           'The reviewed source or workspace changed. Start again and review the source.'),
    'es': ('Vista previa (sin escritura)', 'Origen', 'Archivo nuevo', 'Párrafos', 'EXPORTAR',
           'Escribe [{token}]: sólo si revisaste y aprobaste el origen y quieres crear este archivo nuevo: ',
           'Para autorizar la escritura necesitas una terminal local.', 'No se creó ningún archivo.',
           'DOCX nuevo creado y verificado.', 'Se requiere un CV Markdown revisado y compatible, y un destino DOCX seguro que no exista.',
           'Cambió el origen revisado o el espacio de trabajo. Reinicia y revisa el origen.'),
}
INTERRUPTED = {'en': 'Interrupted. Check the named output before retrying.',
               'es': 'Operación interrumpida. Revisa el destino indicado antes de reintentar.'}
UNVERIFIED = {'en': 'The file was created but could not be read back. Check it before use.',
              'es': 'Se creó el archivo, pero no se pudo verificar la lectura. Revísalo antes de usarlo.'}


class Changed(ValueError):
    pass


class Unverified(ValueError):
    pass


@dataclass(frozen=True)
class Paragraph:
    style: str
    runs: tuple[tuple[str, str], ...]

    @property
    def text(self) -> str:
        return ''.join(text for text, _ in self.runs)


def inline_runs(line: str) -> tuple[tuple[str, str], ...]:
    pos = 0
    runs = []
    for match in INLINE.finditer(line):
        plain = line[pos:match.start()]
        if plain:
            runs.append((plain, ''))
        runs.append((match.group(1) or match.group(2), 'b' if match.group(1) else 'i'))
        pos = match.end()
    if pos < len(line):
        runs.append((line[pos:], ''))
    if any('*' in text for text, _ in runs):
        raise ValueError('unmatched emphasis')
    return tuple(runs)


def paragraphs(source: bytes) -> list[Paragraph]:
    text = source.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')
    if any(c != '\n' and (unicodedata.category(c)[0] == 'C' or c in '\u2028\u2029') for c in text):
        raise ValueError('control character')
    result = []
    for raw in text.split('\n'):
        line = raw.rstrip()
        if not line:
            continue
        # Reject rather than flatten markup or silently export visible review markers.
        if (len(line) > 2000 or any(c in line for c in '[]<>`|\\') or PRIVATE_MARK.search(line)
                or STOP_SYNTAX.search(line) or re.search(r'(^|\s)_{1,2}\S', line)):
            raise ValueError('unsupported or private markup')
        heading = re.match(r'^(#{1,3}) (\S.*)$', line)
        if heading:
            content = heading[2]
            if content.endswith(' #') or re.search(r'\s#+$', content):
                raise ValueError('unsupported heading delimiter')
            style = ('Title', 'Heading1', 'Heading2')[len(heading[1])-1]
        elif line.startswith(('- ', '* ')):
            style, content = 'CVBullet', line[2:].lstrip()
        else:
            style, content = 'Normal', line
        if not content or not content.strip() or line.startswith(('# ', '## ', '### ')) and not heading:
            raise ValueError('empty formatting block')
        result.append(Paragraph(style, inline_runs(content)))
    if not result or len(result) > 250:
        raise ValueError('empty or oversized document')
    return result


def word(parent, tag, **attrs):
    return ET.SubElement(parent, f'{{{W}}}{tag}', {f'{{{W}}}{name}': value for name, value in attrs.items()})


def styles_xml():
    styles = ET.Element(f'{{{W}}}styles')
    for style_id, name, size in [('Normal', 'Normal', '22'), ('Title', 'Title', '36'),
                                 ('Heading1', 'heading 1', '26'), ('Heading2', 'heading 2', '23'),
                                 ('CVBullet', 'CV Bullet', '22')]:
        attrs = {'default': '1'} if style_id == 'Normal' else {}
        style = word(styles, 'style', type='paragraph', styleId=style_id, **attrs)
        word(style, 'name', val=name)
        if style_id != 'Normal':
            word(style, 'basedOn', val='Normal')
            word(style, 'next', val='Normal')
        props = word(style, 'pPr')
        if style_id in {'Title', 'Heading1', 'Heading2'}:
            word(props, 'keepNext')
        word(props, 'spacing', before='120' if style_id.startswith('Heading') else '0', after='80')
        if style_id.startswith('Heading'):
            word(props, 'outlineLvl', val=str(int(style_id[-1])-1))
        run = word(style, 'rPr')
        word(run, 'rFonts', ascii='Arial', hAnsi='Arial')
        if style_id in {'Title', 'Heading1', 'Heading2'}:
            word(run, 'b')
        word(run, 'sz', val=size)
    return styles


def numbering_xml():
    root = ET.Element(f'{{{W}}}numbering')
    abstract = word(root, 'abstractNum', abstractNumId='0')
    word(abstract, 'multiLevelType', val='singleLevel')
    level = word(abstract, 'lvl', ilvl='0')
    word(level, 'start', val='1')
    word(level, 'numFmt', val='bullet')
    word(level, 'lvlText', val='•')
    word(level, 'lvlJc', val='left')
    props = word(level, 'pPr')
    word(word(props, 'tabs'), 'tab', val='num', pos='360')
    word(props, 'ind', left='360', hanging='240')
    word(word(root, 'num', numId='1'), 'abstractNumId', val='0')
    return root


def relationships(entries):
    root = ET.Element('Relationships', xmlns=PKG + 'relationships')
    for index, (kind, target) in enumerate(entries, 1):
        ET.SubElement(root, 'Relationship', Id=f'rId{index}', Type=REL + kind, Target=target)
    return root


def build_docx(blocks: list[Paragraph]) -> bytes:
    document = ET.Element(f'{{{W}}}document')
    body = word(document, 'body')
    for block in blocks:
        p = word(body, 'p')
        props = word(p, 'pPr')
        word(props, 'pStyle', val=block.style)
        if block.style == 'CVBullet':
            num = word(props, 'numPr')
            word(num, 'ilvl', val='0')
            word(num, 'numId', val='1')
        for value, emphasis in block.runs:
            run = word(p, 'r')
            if emphasis:
                word(word(run, 'rPr'), emphasis)
            text = word(run, 't')
            text.set(XML_SPACE, 'preserve')
            text.text = value
    section = word(body, 'sectPr')
    word(section, 'pgSz', w='12240', h='15840')
    word(section, 'pgMar', top='1008', right='1008', bottom='1008', left='1008', header='0', footer='0', gutter='0')
    types = ET.Element('Types', xmlns=PKG + 'content-types')
    ET.SubElement(types, 'Default', Extension='rels', ContentType='application/vnd.openxmlformats-package.relationships+xml')
    ET.SubElement(types, 'Default', Extension='xml', ContentType='application/xml')
    for part, mime in [('document', 'document.main'), ('styles', 'styles'), ('numbering', 'numbering')]:
        ET.SubElement(types, 'Override', PartName=f'/word/{part}.xml',
                      ContentType=f'application/vnd.openxmlformats-officedocument.wordprocessingml.{mime}+xml')
    pkg = io.BytesIO()
    with zipfile.ZipFile(pkg, 'w', zipfile.ZIP_DEFLATED) as archive:
        for path, root in {
            '[Content_Types].xml': types,
            '_rels/.rels': relationships([('officeDocument', 'word/document.xml')]),
            'word/document.xml': document,
            'word/styles.xml': styles_xml(),
            'word/numbering.xml': numbering_xml(),
            'word/_rels/document.xml.rels': relationships([('styles', 'styles.xml'), ('numbering', 'numbering.xml')]),
        }.items():
            archive.writestr(path, ET.tostring(root, encoding='utf-8', xml_declaration=True))
    data = pkg.getvalue()
    extracted, layout = docx(data)
    if extracted != '\n'.join(block.text for block in blocks) or any(layout.values()):
        raise ValueError('DOCX text or layout mismatch')
    return data


def identity(info):
    return info.st_dev, info.st_ino


def private_parent(fd):
    info = os.fstat(fd)
    if info.st_uid != os.geteuid() or info.st_mode & 0o022:
        raise ValueError('unsafe output directory')
    return identity(info)


def source_snapshot(workspace, rel):
    with workspace.parent(rel) as (parent, name):
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.geteuid()
                    or info.st_size > MAX_SOURCE):
                raise ValueError('unsafe source')
            source = stream.read(MAX_SOURCE + 1)
            after = os.fstat(stream.fileno())
            if len(source) > MAX_SOURCE or info.st_mtime_ns != after.st_mtime_ns or info.st_ctime_ns != after.st_ctime_ns:
                raise Changed
        return identity(os.fstat(parent)), identity(info), source


def ensure_unused(parent, name):
    try:
        os.stat(name, dir_fd=parent, follow_symlinks=False)
    except FileNotFoundError:
        return
    raise FileExistsError


def write_new(parent, name, data):
    ensure_unused(parent, name)
    staging = f'.cv-export-{uuid4().hex}.tmp'
    fd = os.open(staging, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=parent)
    try:
        with os.fdopen(fd, 'wb') as file:
            os.fchmod(file.fileno(), 0o600)
            file.write(data)
            file.flush()
            os.fsync(file.fileno())
        _ensure_workspace_not_git(parent)
        os.link(staging, name, src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
    finally:
        os.unlink(staging, dir_fd=parent)
    try:
        actual = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(actual, 'rb') as file:
            info = os.fstat(file.fileno())
            if (not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600
                    or info.st_nlink != 1 or info.st_uid != os.geteuid() or file.read(len(data) + 1) != data):
                raise Unverified
    except OSError:
        raise Unverified from None


def relative(value, suffix):
    path = Path(value)
    if path.is_absolute() or path.suffix.lower() != suffix or any(part.startswith('.') for part in path.parts):
        raise ValueError('expected relative path')
    if any(unicodedata.category(c)[0] == 'C' or c in '\u2028\u2029' for c in value):
        raise ValueError('invalid path text')
    return str(path)


def run(args):
    preview, src_label, dst_label, count_label, token, confirm, tty_msg, cancel, ok, invalid, stale = MESSAGES[args.lang]
    try:
        src, dst = relative(args.cv, '.md'), relative(args.output, '.docx')
        if args.write and not (sys.stdin.isatty() and sys.stdout.isatty()):
            print(tty_msg, file=sys.stderr)
            return 2
        with workspace_access(args.workspace) as workspace:
            if workspace is None:
                raise ValueError('workspace not found')
            root_id = identity(os.fstat(workspace.fd))
            snapshot = source_snapshot(workspace, src)
            blocks = paragraphs(snapshot[2])
            with workspace.parent(dst) as (parent, name):
                parent_id = private_parent(parent)
                ensure_unused(parent, name)
            # Paths are escaped; neither preview nor diagnostics prints CV text.
            print(f'{preview}\n{src_label}: {json.dumps(str(workspace.root / src))}\n'
                  f'{dst_label}: {json.dumps(str(workspace.root / dst))}\n{count_label}: {len(blocks)}', flush=True)
        if not args.write:
            return 0
        print(confirm.format(token=token), end='', flush=True)
        if sys.stdin.readline(32).rstrip('\r\n') != token:
            print(cancel)
            return 1
        data = build_docx(blocks)
        with workspace_access(args.workspace) as workspace:
            if workspace is None or identity(os.fstat(workspace.fd)) != root_id or source_snapshot(workspace, src) != snapshot:
                raise Changed
            with workspace.parent(dst) as (parent, name):
                if private_parent(parent) != parent_id:
                    raise Changed
                write_new(parent, name, data)
        print(ok)
        return 0
    except Changed:
        print(stale, file=sys.stderr)
    except Unverified:
        print(UNVERIFIED[args.lang], file=sys.stderr)
    except KeyboardInterrupt:
        print(INTERRUPTED[args.lang], file=sys.stderr)
        return 1
    except (OSError, ValueError, SelectionError, zipfile.BadZipFile, ET.ParseError):
        print(invalid, file=sys.stderr)
    return 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', required=True, help='Existing private directory outside Git and the installation')
    parser.add_argument('--cv', required=True, help='Reviewed Markdown path, relative to the workspace')
    parser.add_argument('--output', required=True, help='New DOCX path, relative to the workspace')
    parser.add_argument('--lang', choices=tuple(MESSAGES), default='en')
    parser.add_argument('--write', action='store_true', help='Show the preview and ask for confirmation in your terminal')
    return run(parser.parse_args())


if __name__ == '__main__':
    raise SystemExit(main())
