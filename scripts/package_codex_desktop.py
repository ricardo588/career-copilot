#!/usr/bin/env python3
"""Build the standalone Codex Desktop release ZIP from a clean checkout."""

import argparse
import hashlib
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import zipfile

from build_codex_marketplace import ROOT, build, release_version, source_files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='new directory outside the repository')
    args = parser.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(ROOT) or output.exists():
        parser.error('output must be a new directory outside the repository')
    status = subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=all'], cwd=ROOT)
    if status:
        parser.error('build from a clean checkout')
    core = Path('skills/career-copilot')
    tracked = subprocess.check_output(
        ['git', 'ls-tree', '-r', '-z', '--name-only', 'HEAD', '--', core.as_posix()], cwd=ROOT,
    ).decode().split('\0')
    if set(filter(None, tracked)) != {p.relative_to(ROOT).as_posix() for p in source_files(ROOT / core)}:
        parser.error('skill tree does not match the tracked source inventory')
    name = 'career-copilot-codex-desktop'
    basename = f'{name}-v{release_version()}.zip'
    with tempfile.TemporaryDirectory(prefix='career-copilot-desktop-') as temp:
        temp = Path(temp).resolve()
        source = build(temp / name)
        archive = temp / basename
        expected = {}
        with zipfile.ZipFile(archive, 'x') as bundle:
            for path in sorted(source_files(source)):
                member = path.relative_to(temp).as_posix()
                expected[member] = path.read_bytes()
                info = zipfile.ZipInfo(member)
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                bundle.writestr(info, expected[member], compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(archive) as bundle:
            if bundle.testzip() is not None or bundle.namelist() != list(expected):
                raise RuntimeError('ZIP failed integrity validation')
            if any(bundle.read(p) != data for p, data in expected.items()):
                raise RuntimeError('ZIP content differs from the generated package')
        checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
        output.mkdir(parents=True)
        try:
            shutil.copyfile(archive, output / basename)
            (output / 'SHA256SUMS').write_text(f'{checksum}  {basename}\n', encoding='ascii')
        except BaseException:
            shutil.rmtree(output)
            raise
    print(f'{output / basename}: {len(expected)} files; SHA-256 {checksum}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())