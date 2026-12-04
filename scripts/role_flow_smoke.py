"""Opt-in Mac terminal smoke test with synthetic data and the actual on-device model."""
from __future__ import annotations

import argparse
import errno
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
CV = ('Coordinated cross-team dependencies and tracked blockers for three teams.',
      'Organized training workshops and wrote adoption and training guides.')
CASES = {
    'en': ('Paste a CV excerpt', 'Choose A, B, BOTH or NEITHER:', 'Type SAVE', 'Preview', 'SAVE', 'yes',
           ('Program coordination', 'Change enablement'), 'CV excerpt', 'Step', 'Created (UTC)', 'existing'),
    'es': ('Pega un fragmento del CV', 'Selecciona A, B, AMBOS o NINGUNO:', 'Escribe GUARDAR', 'Vista previa', 'GUARDAR', 'sí',
           ('Coordinación de programas', 'Gestión del cambio'), 'Fragmento del CV', 'Paso', 'Creado (UTC)', 'flujo directo'),
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def interactive(base, ws, lang, approve):
    import pty
    import termios
    fragment, choose, confirm, preview_label, keyword, generic, roles, label, step_label, _, _ = CASES[lang]
    master, slave = pty.openpty()
    try:
        settings = termios.tcgetattr(slave)
        settings[3] &= ~termios.ECHO
        termios.tcsetattr(slave, termios.TCSANOW, settings)
        process = subprocess.Popen(base + ['explore', '--confirm-reviewed-cv'], stdin=slave, stdout=slave, stderr=slave)
    except BaseException:
        os.close(master)
        raise
    finally:
        os.close(slave)
    buffer = b''

    def read(marker=None):
        nonlocal buffer
        deadline = time.monotonic() + 60
        end = marker.encode() if marker else None
        while end is None or end not in buffer:
            timeout = max(0, deadline - time.monotonic())
            require(timeout > 0 and select.select([master], [], [], timeout)[0], f'timeout waiting for {marker!r}')
            try:
                chunk = os.read(master, 8192)
            except OSError as error:
                if error.errno != errno.EIO:
                    raise
                chunk = b''
            if not chunk:
                require(end is None, f'missing {marker!r}: {buffer.decode(errors="replace")}')
                break
            buffer += chunk
            require(len(buffer) <= 32768, 'unexpectedly large terminal output')
        if end:
            output, _, buffer = buffer.partition(end)
        else:
            output, buffer = buffer, b''
        return output.decode().replace('\r\n', '\n')

    def send(text):
        os.write(master, (text + '\n').encode())

    plan = ws / '.career-copilot-initial-plan.json'
    try:
        for excerpt in CV:
            read(fragment)
            send(excerpt)
        output = read(choose)
        lines = output.splitlines()
        for role, excerpt in zip(roles, CV):
            require(any(line.endswith(': ' + role) and next_line.startswith('  ' + label)
                        and excerpt in next_line for line, next_line in zip(lines, lines[1:])),
                    f'model did not associate the expected role and excerpt: {output}')
        steps = [line.removeprefix(f'  {step_label}: ') for line in lines if line.startswith(f'  {step_label}: ')]
        require(len(steps) == 2, 'expected two candidate steps')
        send('B')
        shown = read(confirm)
        require(preview_label in shown and str(plan) in shown and '- ' + steps[1] in shown and steps[0] not in shown,
                'preview did not match exact destination and option B')
        require(not plan.exists(), 'plan created without confirmation')
        send(keyword if approve else generic)
        result = read()
        require(process.wait(timeout=5) == 0 and plan.exists() == approve, f'wrong save result: {result}')
        return steps
    finally:
        if process.poll() is None:
            process.kill()
            process.wait(timeout=5)
        os.close(master)


def checked_resume(base, ws, steps, lang):
    cv, profile, tracker = (ws / name for name in ('cv.txt', 'profile.yaml', 'tracker.csv'))
    # SBPL expects quoted literals. Fail rather than disable the guard for an unusual temp path.
    require(not any(any(c in str(path) for c in ('"', '\\', '\n', '\r')) for path in (cv, profile, tracker)),
            'choose a conventional TMPDIR for the sandbox test')
    denied = ' '.join(f'(literal "{file}")' for file in (cv, profile, tracker))
    policy = f'(version 1)(allow default)(deny network*)(deny file-write*)(deny file-read* {denied})'
    sandbox = ['/usr/bin/sandbox-exec', '-p', policy]
    controls = [('import sys; open(sys.argv[1]).read()', str(file)) for file in (cv, profile, tracker)]
    controls += [('import sys; open(sys.argv[1], "w")', str(ws / 'negative-control')),
                 ('import socket; socket.create_connection(("127.0.0.1", 9), 1)', '')]
    for code, arg in controls:
        result = subprocess.run(sandbox + [sys.executable, '-B', '-c', code, arg], capture_output=True, text=True, timeout=5)
        require(result.returncode and 'Operation not permitted' in result.stderr, 'sandbox negative control did not deny access')
    resumed = subprocess.check_output(sandbox + base + ['resume'], text=True, timeout=10)
    require(steps[1] in resumed and steps[0] not in resumed and CASES[lang][4] not in resumed and CASES[lang][9] in resumed,
            'resume did not return exactly the selected saved step')


def smoke(lang, package):
    with tempfile.TemporaryDirectory(prefix='cc-role-flow-') as scratch:
        root = Path(scratch).resolve()
        bundle = root / 'bundle'
        subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / f'build_{package}_marketplace.py'),
                        '--output', str(bundle)], check=True, timeout=40)
        script, = bundle.rglob('skills/career-copilot/scripts/role_flow.py')
        ws = root / 'workspace'
        ws.mkdir(mode=0o700)
        originals = {'cv.txt': ('\n'.join(CV) + '\n').encode(),
                     'profile.yaml': b'{"documents":{"primary_cv":"cv.txt"}}', 'tracker.csv': b'id,status\n'}
        for filename, content in originals.items():
            (ws / filename).write_bytes(content)
        base = [sys.executable, '-B', str(script), '--workspace', str(ws), '--lang', lang, '--mode']
        interactive(base, ws, lang, False)
        steps = interactive(base, ws, lang, True)
        plan = ws / '.career-copilot-initial-plan.json'
        stored = plan.read_bytes()
        require(json.loads(stored)['steps'] == [{'action': steps[1], 'status': 'pending'}], 'incorrect persisted step')
        checked_resume(base, ws, steps, lang)
        for mode in ('vacancy', 'interview'):
            direct = subprocess.check_output(base + [mode, '--confirm-reviewed-cv'], text=True, timeout=10)
            require(CASES[lang][10] in direct, f'{mode} did not take the direct route')
        require(plan.read_bytes() == stored, 'read-only case modified the plan')
        require({name: (ws / name).read_bytes() for name in originals} == originals, 'fixture changed')
        require({f.name for f in ws.iterdir()} == set(originals) | {plan.name}, 'unexpected workspace output')
        print(f'PASS ({package}, {lang}): real on-device comparison, exact preview, no generic consent, verified save, protected resume, direct routes')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=('en', 'es'), required=True)
    parser.add_argument('--package', choices=('claude', 'codex'), required=True)
    args = parser.parse_args()
    if sys.platform != 'darwin' or not all(Path(path).is_file() for path in ('/usr/bin/fm', '/usr/bin/sandbox-exec')):
        parser.exit(2, 'Requires macOS, on-device fm and sandbox-exec. No cloud or mock fallback.\n')
    try:
        smoke(args.lang, args.package)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f'Pilot failed: {error}\n')


if __name__ == '__main__':
    main()
