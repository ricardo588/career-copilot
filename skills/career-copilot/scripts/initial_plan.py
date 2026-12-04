"""Save and resume explicitly selected steps in one private local workspace."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
import stat
import sys
import unicodedata
from uuid import uuid4

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from readiness import workspace_access

PLAN = '.career-copilot-initial-plan.json'
MAX_INPUT = 4096


class PlanExists(ValueError):
    pass


def unique_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError('duplicate field')
        out[key] = value
    return out


def decode(raw: bytes):
    if len(raw) > MAX_INPUT:
        raise ValueError('payload too large')
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object)


def actions(values) -> list[str]:
    if not isinstance(values, list) or not 1 <= len(values) <= 2:
        raise ValueError('expected one or two selected steps')
    clean = []
    for action in values:
        if (not isinstance(action, str) or not 1 <= len(action) <= 240 or not action.strip()
                or action != action.strip() or any(unicodedata.category(ch)[0] == 'C' or ch in '\u2028\u2029' for ch in action)):
            raise ValueError('invalid action')
        clean.append(action)
    if len({unicodedata.normalize('NFKC', ' '.join(step.split())).casefold() for step in clean}) != len(clean):
        raise ValueError('duplicate action')
    return clean


def selected_steps(data):
    if not isinstance(data, dict) or data.keys() != {'steps'}:
        raise ValueError('unexpected fields')
    return actions(data['steps'])


def make_plan(steps):
    return {'schema_version': 1, 'created_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'steps': [{'action': action, 'status': 'pending'} for action in steps]}


def read_plan(parent, name):
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    except FileNotFoundError:
        return {'status': 'not_saved', 'steps': []}
    with os.fdopen(fd, 'rb') as handle:
        info = os.fstat(handle.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.geteuid()
                or stat.S_IMODE(info.st_mode) != 0o600):
            raise ValueError('unsafe plan file')
        data = decode(handle.read(MAX_INPUT + 1))
    if (not isinstance(data, dict) or data.keys() != {'schema_version', 'created_at', 'steps'}
            or type(data['schema_version']) is not int or data['schema_version'] != 1
            or not isinstance(data['created_at'], str) or not isinstance(data['steps'], list)):
        raise ValueError('invalid plan')
    time_format = '%Y-%m-%dT%H:%M:%SZ'
    if datetime.strptime(data['created_at'], time_format).strftime(time_format) != data['created_at']:
        raise ValueError('invalid timestamp')
    if not all(isinstance(step, dict) and step.keys() == {'action', 'status'} and step['status'] == 'pending'
               for step in data['steps']):
        raise ValueError('invalid steps')
    actions([step['action'] for step in data['steps']])
    return {'status': 'resumed', **data}


def create_plan(parent, name, plan):
    data = (json.dumps(plan, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    if len(data) > MAX_INPUT:
        raise ValueError('payload too large')
    staging = f'{name}-{uuid4().hex}.tmp'
    fd = os.open(staging, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=parent)
    try:
        with os.fdopen(fd, 'wb') as handle:
            os.fchmod(handle.fileno(), 0o600)
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        # Atomic create without replacing an existing plan. The reader may
        # reject briefly during publication until the staging link is removed.
        try:
            os.link(staging, name, src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
        except FileExistsError:
            raise PlanExists from None
    finally:
        os.unlink(staging, dir_fd=parent)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', required=True, help='Existing private directory outside Git and the installation')
    parser.add_argument('--lang', choices=('en', 'es'), default='en')
    sub = parser.add_subparsers(dest='action', required=True)
    sub.add_parser('preview', help='Validate the selected steps from JSON stdin without writing')
    save = sub.add_parser('save', help='Read only the explicitly selected steps as JSON from stdin')
    save.add_argument('--confirm', action='store_true', help='Assert the person approved these exact steps; not implied by a preview')
    sub.add_parser('resume', help='Read the saved plan without changing it')
    args = parser.parse_args()
    if args.action == 'save' and not args.confirm:
        print('Confirma los pasos exactos antes de guardar.' if args.lang == 'es' else
              'Confirm these exact steps before saving.', file=sys.stderr)
        return 2
    try:
        with workspace_access(args.workspace) as ws:
            if ws is None:
                raise ValueError('workspace required')
            with ws.parent(PLAN) as (parent, name):
                info = os.fstat(parent)
                if info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) & 0o022:
                    raise ValueError('workspace not private')
                if args.action == 'resume':
                    result = read_plan(parent, name)
                else:
                    steps = selected_steps(decode(sys.stdin.buffer.read(MAX_INPUT + 1)))
                    if args.action == 'preview':
                        result = {'status': 'preview', 'steps': steps}
                    else:
                        create_plan(parent, name, make_plan(steps))
                        result = {'status': 'saved', 'step_count': len(steps)}
    except PlanExists:
        print('Ya existe un plan. No se sobrescribió.' if args.lang == 'es' else
              'A plan already exists. It was not overwritten.', file=sys.stderr)
        return 2
    except (OSError, ValueError, RecursionError):
        print('No se pudo procesar el plan. Revisa la carpeta privada, los permisos y el formato.' if args.lang == 'es' else
              'Could not process the plan. Check the private workspace, permissions, and format.', file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
