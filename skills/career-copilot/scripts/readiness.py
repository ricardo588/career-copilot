#!/usr/bin/env python3
"""Report Career Copilot readiness from local evidence, without changing state."""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import stat
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Any

# The standalone CLI must not generate caches even without Python's -B flag.
if __name__ == '__main__':
    sys.dont_write_bytecode = True

from pipeline import _tracker_schema_kind
from provider_selection import (
    SelectionError, _canonical_system_path, _ensure_workspace_not_git,
    _open_absolute_directory, _validate_private_path,
)
from story_bank import VISIBLE_CONFIDENTIALITY, _validate_story

READY, MISSING, UNKNOWN, SKIP = 'ready', 'missing', 'unverified', 'not_applicable'
MAX_METADATA = 2 * 1024 * 1024
CV_SUFFIXES = {'.pdf', '.docx', '.txt', '.md'}
NAMES = {
    'workspace': ('Private workspace', 'Espacio de trabajo privado'),
    'onboarding': ('Onboarding', 'Configuración inicial'),
    'cv': ('Base CV', 'CV base'), 'stories': ('STAR stories', 'Historias STAR'),
    'profile': ('Candidate profile', 'Perfil profesional'),
    'search': ('Search criteria', 'Criterios de búsqueda'),
    'tracker': ('Tracker', 'Seguimiento'), 'artifacts': ('Artifacts', 'Materiales'),
    'external_action_mode': ('External action mode', 'Modo de acciones externas'),
    'host': ('Host', 'Host'), 'skill': ('Career Copilot skill', 'Skill de Career Copilot'),
    'plugin': ('Career Copilot plugin', 'Plugin de Career Copilot'),
    'obsidian': ('Obsidian', 'Obsidian'), 'gmail': ('Gmail', 'Gmail'),
    'google_sheets': ('Google Sheets', 'Google Sheets'),
}
LABELS = {READY: ('Ready', 'Listo'), MISSING: ('Missing', 'Falta'),
          UNKNOWN: ('Unverified', 'No verificado'), SKIP: ('Not applicable', 'No aplica')}
READ_ERRORS = (OSError, ValueError, TypeError, RecursionError, csv.Error)


class UnsafeWorkspace(ValueError):
    pass


def mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def populated_list(value: Any) -> bool:
    return isinstance(value, list) and bool(value) and all(isinstance(x, str) and x.strip() for x in value)


@contextmanager
def workspace_access(raw: str | None):
    if raw is None:
        yield None
        return
    path = _canonical_system_path(Path(os.path.abspath(os.path.expanduser(raw))))
    fd = None
    try:
        _validate_private_path(path, path, 'workspace')
        if any(os.path.lexists(parent / '.git') for parent in (path, *path.parents)):
            raise UnsafeWorkspace('Git workspace')
        fd = _open_absolute_directory(path)
        _ensure_workspace_not_git(fd)
    except FileNotFoundError:
        if fd is not None:
            os.close(fd)
        yield None
        return
    except (OSError, SelectionError, ValueError):
        if fd is not None:
            os.close(fd)
        raise UnsafeWorkspace('Choose a safe directory outside Git and the installation; symlinks are not accepted.') from None
    try:
        yield Workspace(path, fd)
    finally:
        os.close(fd)


class Workspace:
    def __init__(self, root: Path, fd: int) -> None:
        self.root, self.fd = root, fd

    def inside(self, raw: str) -> Path:
        path = _canonical_system_path(Path(raw).expanduser())
        if path.is_absolute():
            path = path.relative_to(self.root)
        if not path.parts or '..' in path.parts:
            raise ValueError('invalid workspace path')
        return path

    @contextmanager
    def parent(self, raw: str):
        path = self.inside(raw)
        _ensure_workspace_not_git(self.fd)
        fd = os.dup(self.fd)
        try:
            for part in path.parts[:-1]:
                sub = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                os.close(fd)
                fd = sub
                _ensure_workspace_not_git(fd)
            yield fd, path.name
        finally:
            os.close(fd)

    def metadata(self, raw: str, *, directory: bool = False) -> os.stat_result:
        with self.parent(raw) as (fd, name):
            info = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if directory:
                if not stat.S_ISDIR(info.st_mode):
                    raise ValueError('not a directory')
                child_fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                try:
                    _ensure_workspace_not_git(child_fd)
                finally:
                    os.close(child_fd)
            elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError('not a private regular file')
            return info

    def read(self, raw: str, *, header: bool = False) -> str:
        with self.parent(raw) as (fd, name):
            info = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError('not a private regular file')
            descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
            # Do not prefetch private tracker rows when only the header is needed.
            with os.fdopen(descriptor, 'rb', buffering=0 if header else -1) as handle:
                opened = os.fstat(handle.fileno())
                if not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1:
                    raise ValueError('not a private regular file')
                limit = 8192 if header else MAX_METADATA
                data = handle.readline(limit + 1) if header else handle.read(limit + 1)
                if len(data) > limit:
                    raise ValueError('metadata exceeds read budget')
                return data.decode('utf-8-sig')

    def document(self, name: str) -> tuple[str, dict[str, Any]]:
        try:
            raw = self.read(name)
            try:
                value = json.loads(raw)
            except json.JSONDecodeError:
                if not name.endswith('.yaml'):
                    raise
                try:
                    import yaml  # optional, as in the pipeline
                except ImportError:
                    return UNKNOWN, {}
                try:
                    value = yaml.safe_load(raw)
                except yaml.YAMLError:
                    return UNKNOWN, {}
            return (READY, value) if isinstance(value, dict) else (UNKNOWN, {})
        except FileNotFoundError:
            return MISSING, {}
        except READ_ERRORS:
            return UNKNOWN, {}


def file_state(check) -> str:
    try:
        check()
        return READY
    except FileNotFoundError:
        return MISSING
    except READ_ERRORS:
        return UNKNOWN


def cv_state(ws: Workspace | None, source: str, metadata: dict, attested: bool) -> tuple[str, str, str]:
    review = 'unverified'
    raw = metadata.get('primary_cv')
    if source == UNKNOWN or ws is None:
        return UNKNOWN, 'unverified', review
    if raw is None or raw == '':
        return MISSING, 'not_registered', review
    if not isinstance(raw, str) or Path(raw).suffix.casefold() not in CV_SUFFIXES:
        return UNKNOWN, 'unverified', review
    def check_cv() -> None:
        if ws.metadata(raw).st_size == 0:
            raise ValueError('empty CV file')

    state = file_state(check_cv)
    if state != READY:
        return state, 'missing_file' if state == MISSING else 'unverified', review
    if attested:
        return READY, 'available', 'confirmed_this_run'
    return UNKNOWN, 'available', review


def story_state(ws: Workspace | None) -> tuple[str, dict[str, int] | None]:
    if ws is None:
        return UNKNOWN, None
    counts = dict(draft=0, confirmed=0, reusable=0, unverified=0)
    try:
        text = ws.read('stories.jsonl')
        seen = set()
        for line in text.splitlines():
            if not line.strip():
                continue
            raw = json.loads(line)
            story = _validate_story(raw)
            if story['id'] in seen:
                return UNKNOWN, None
            seen.add(story['id'])
            confirmation = raw.get('user_confirmed')
            if confirmation is True:
                counts['confirmed'] += 1
                if (story['confidentiality'] in VISIBLE_CONFIDENTIALITY and story['context']
                        and story['challenge'] and story['actions']):
                    counts['reusable'] += 1
            elif confirmation is False:
                counts['draft'] += 1
            else:
                counts['unverified'] += 1
    except FileNotFoundError:
        return MISSING, counts
    except READ_ERRORS:
        return UNKNOWN, None
    if counts['reusable']:
        return READY, counts
    return (UNKNOWN if counts['unverified'] else MISSING), counts


def tracker_state(ws: Workspace | None, rules_status: str, rules: dict) -> tuple[str, str | None]:
    if ws is None or rules_status == UNKNOWN:
        return UNKNOWN, None
    settings = rules.get('tracker', {})
    if not isinstance(settings, dict):
        return UNKNOWN, None
    backend = settings.get('backend', 'local_csv')
    if backend == 'google_sheets':
        return UNKNOWN, 'google_sheets'
    if backend != 'local_csv':
        return UNKNOWN, None
    filename = settings.get('file', 'tracker.csv')
    if not isinstance(filename, str) or Path(filename).suffix.casefold() != '.csv':
        return UNKNOWN, 'local_csv'
    return file_state(lambda: _tracker_schema_kind(next(csv.reader(io.StringIO(ws.read(filename, header=True))), []))), 'local_csv'


def active_configuration(checkpoint_status, checkpoint, profile_status, profile):
    if checkpoint.get('status') == 'in_progress':
        answers = checkpoint.get('answers')
        return (READY if isinstance(answers, dict) else UNKNOWN), mapping(answers)
    if profile_status == MISSING and checkpoint_status == UNKNOWN:
        return UNKNOWN, profile
    return profile_status, profile


def report(args: argparse.Namespace, ws: Workspace | None) -> dict[str, Any]:
    es = int(args.lang == 'es')
    items: dict[str, dict[str, Any]] = {}

    def add(key, state, en, spanish, **extra):
        items[key] = dict(id=key, label=NAMES[key][es], status=state, status_label=LABELS[state][es],
                          reason=(en, spanish)[es], **extra)

    add('workspace', READY if ws else MISSING,
        'Selected directory verified outside Git and the installation.' if ws else 'No existing workspace was selected.',
        'Carpeta seleccionada verificada fuera de Git y de la instalación.' if ws else 'No se seleccionó una carpeta existente.')
    checkpoint_status, checkpoint = ws.document('.career_copilot_onboarding.json') if ws else (UNKNOWN, {})
    profile_status, profile = ws.document('profile.yaml') if ws else (UNKNOWN, {})
    rules_status, rules = ws.document('rules.yaml') if ws else (UNKNOWN, {})
    phase = checkpoint.get('status')
    if phase not in ('in_progress', 'complete'):
        phase = 'not_started' if checkpoint_status == MISSING else 'unverified'
    onboarding_status = READY if phase == 'complete' else UNKNOWN if phase == 'unverified' else MISSING
    add('onboarding', onboarding_status,
        'Saved onboarding checkpoint: ' + {'complete': 'complete.', 'in_progress': 'in progress.', 'not_started': 'not started.', 'unverified': 'not verified.'}[phase],
        'Configuración guardada: ' + {'complete': 'completa.', 'in_progress': 'en curso.', 'not_started': 'sin iniciar.', 'unverified': 'no verificada.'}[phase], phase=phase)
    source, cfg = active_configuration(checkpoint_status, checkpoint, profile_status, profile)
    cv, available, review = cv_state(ws, source, mapping(cfg.get('documents')), args.confirm_reviewed_cv)
    cv_reason = {
        'not_registered': ('No base CV is registered.', 'No hay un CV base registrado.'),
        'missing_file': ('The registered file was not found in the workspace.', 'No se encontró el archivo registrado en el espacio privado.'),
        'unverified': ('The registered file or its metadata could not be verified safely.', 'No se pudo verificar de forma segura el archivo registrado o sus metadatos.'),
        'available': ('A local file exists; CV import confirmation alone does not confirm review of the full CV.', 'Hay un archivo local; confirmar la importación no equivale a revisar el CV completo.'),
    }[available] if review != 'confirmed_this_run' else ('Candidate confirmed review for this run only.', 'La persona confirmó la revisión sólo para esta consulta.')
    add('cv', cv, *cv_reason, availability=available, review=review, required_for_personalization=True)
    stories, counts = story_state(ws)
    add('stories', stories, 'Counts only; reusable stories require explicit confirmation, visible classification and STAR context, task and action.',
        'Sólo conteos; para reutilizar una historia debe estar confirmada, ser visible y tener contexto, tarea y acción.',
        counts=counts, required_for_personalization=False, recommended_before_active_search=True)
    fields = mapping(profile.get('profile'))
    profile_state = (READY if populated_list(fields.get('target_roles')) and populated_list(fields.get('target_seniority')) else MISSING) if profile_status == READY else profile_status
    add('profile', profile_state, 'Checks for a saved profile with role and seniority, not the truth of its contents.',
        'Comprueba que el perfil guardado indique rol y nivel, no la veracidad del contenido.')
    constraints = mapping(profile.get('constraints'))
    search_state = (READY if (populated_list(constraints.get('countries')) or populated_list(constraints.get('locations')))
                    and populated_list(mapping(rules.get('search')).get('source_priority')) else MISSING) if rules_status == profile_status == READY else UNKNOWN if UNKNOWN in (rules_status, profile_status) else MISSING
    add('search', search_state, 'Checks saved geography and source priorities; no job sources were queried.',
        'Comprueba geografía y prioridades guardadas; no consulta fuentes de vacantes.')
    tracker, backend = tracker_state(ws, rules_status, rules)
    add('tracker', tracker, 'Only the local CSV header is checked; an external tracker is never contacted.',
        'Sólo comprueba el encabezado del CSV local; no consulta trackers externos.', backend=backend)
    def artifact_status(name: str) -> str:
        current = ws
        if current is None:
            return UNKNOWN
        return file_state(lambda: current.metadata(name, directory=True))

    destinations = {name + '/': artifact_status(name) for name in ('notes', 'applications')}
    local = UNKNOWN if UNKNOWN in destinations.values() else MISSING if MISSING in destinations.values() else READY
    integrations = mapping(cfg.get('integrations'))
    obsidian_settings = mapping(integrations.get('obsidian'))
    obsidian_selected = obsidian_settings.get('enabled') is True
    obsidian_destination = 'configured' if obsidian_selected and isinstance(obsidian_settings.get('folder'), str) and obsidian_settings['folder'].strip() else 'unverified' if obsidian_selected or source == UNKNOWN else 'not_selected'
    add('artifacts', local, 'Local destinations are relative to the selected directory; Obsidian is optional and not accessed.',
        'Las rutas locales son relativas a la carpeta elegida; Obsidian es opcional y no se consulta.',
        local_status=local, local_destinations=destinations, obsidian_destination=obsidian_destination,
        obsidian_config_key='integrations.obsidian.folder' if obsidian_destination == 'configured' else None)
    raw_permissions = cfg.get('permissions', {})
    permissions = mapping(raw_permissions)
    locked = permissions.get('external_action_mode_locked', False)
    legacy = permissions.get('external_actions')
    defaulted = 'external_action_mode' not in permissions and legacy is None
    fallback = 'confirm_each_external' if legacy == 'explicit_confirmation' else 'draft_only'
    mode = permissions.get('external_action_mode', fallback)
    if (source == UNKNOWN or not isinstance(raw_permissions, dict) or not isinstance(locked, bool)
            or mode not in ('draft_only', 'confirm_each_external') or (locked and mode != 'draft_only')):
        mode = None
    add('external_action_mode', READY if mode else UNKNOWN, 'Reports the saved policy or draft-only default; grants no permission.',
        'Muestra la política guardada o el valor predeterminado de sólo borradores; no otorga permisos.', mode=mode,
        defaulted=mode is not None and defaulted, locked=locked if mode else None)
    add('host', READY if args.host else UNKNOWN, 'Host reported by the caller; not automatically detected.',
        'Host declarado por quien hizo la consulta; no se detecta automáticamente.', reported=args.host)
    for kind in ('skill', 'plugin'):
        refs = {key: getattr(args, f'{kind}_{key}') or 'unknown' for key in ('installed', 'enabled', 'available')}
        state = SKIP if kind == 'plugin' and args.plugin_not_applicable else {'yes': READY, 'no': MISSING}.get(refs['available'], UNKNOWN)
        add(kind, state, 'Only explicit host evidence is shown; installation, enablement and session availability are separate.',
            'Sólo muestra evidencia explícita del host; instalación, habilitación y disponibilidad en sesión son distintas.',
            **refs, version=getattr(args, f'{kind}_version'))
    for key in ('obsidian', 'gmail', 'google_sheets'):
        raw = mapping(integrations.get(key)).get('enabled')
        configured = raw if type(raw) is bool else False if raw is None and source != UNKNOWN and key not in integrations else None
        add(key, SKIP if configured is False else UNKNOWN, 'Optional; local configuration does not prove access.',
            'Opcional; la configuración local no demuestra acceso.', optional=True, configured=configured, access='not_checked')

    if not ws:
        next_step = ('workspace', 'Select or prepare a private local folder outside Git.', 'Elige o prepara una carpeta privada local fuera de Git.')
    elif args.goal == 'setup' and phase == 'not_started':
        next_step = ('onboarding', 'Start the Career Copilot onboarding.', 'Inicia la configuración de Career Copilot.')
    elif cv != READY:
        if available == 'available':
            next_step = ('cv', 'Review your current base CV before tailoring advice.',
                         'Revisa tu CV base actual antes de personalizar.')
        else:
            next_step = ('cv', 'Find a CV you can review or start with the blank template using only facts you can support.',
                         'Ubica un CV que puedas revisar o empieza con la plantilla en blanco usando sólo hechos que puedas respaldar.')
    elif args.goal == 'interview':
        next_step = ('interview', 'Start with the interview and the reviewed evidence; prepare a STAR story if needed.', 'Empieza por la entrevista y la evidencia revisada; prepara una historia STAR si hace falta.')
    elif args.goal == 'vacancy':
        next_step = ('vacancy', 'Review the specific vacancy against the confirmed evidence.', 'Revisa la vacante concreta contra la evidencia confirmada.')
    elif args.goal == 'explore':
        next_step = ('explore', 'Compare role hypotheses against the confirmed evidence; do not set a target role yet.',
                     'Compara hipótesis de rol contra la evidencia confirmada; no fijes todavía un puesto objetivo.')
    elif phase != 'complete' or profile_state != READY or search_state != READY:
        next_step = ('onboarding', 'Review or finish the private profile and search criteria.', 'Revisa o completa el perfil privado y los criterios de búsqueda.')
    elif stories != READY:
        next_step = ('stories', 'Prepare and confirm one evidence-backed STAR story before an active search.', 'Prepara y confirma una historia STAR con evidencia antes de una búsqueda activa.')
    elif local != READY:
        next_step = ('artifacts', 'Check the local destinations for notes and application materials.', 'Revisa los destinos locales para notas y materiales de postulación.')
    elif tracker != READY:
        next_step = ('tracker', 'Review the tracker setup without granting external access here.', 'Revisa la configuración del tracker sin conceder acceso externo aquí.')
    else:
        next_step = ('search', 'Choose the next opportunity to explore.', 'Elige la siguiente oportunidad que quieras explorar.')
    step = {'item': next_step[0], 'text': next_step[es + 1]}
    if next_step[0] == 'cv' and available != 'available':
        step['template'] = f'templates/base-cv.{args.lang}.md'
    return {'schema_version': 1, 'language': args.lang, 'goal': args.goal, 'read_only': True,
            'network_requests': 0, 'external_actions': 0, 'items': list(items.values()),
            'next_step': step}


def version(raw: str) -> str:
    if not re.fullmatch(r'\d{1,5}\.\d{1,5}\.\d{1,5}', raw):
        raise argparse.ArgumentTypeError('expected a numeric version such as 0.19.2')
    return raw


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument('--lang', choices=('en', 'es'), default='en')
    parser.add_argument('--goal', choices=('setup', 'explore', 'vacancy', 'interview'), default='setup')
    parser.add_argument('--confirm-reviewed-cv', action='store_true', help='Candidate explicitly confirmed review of the registered CV for this run only')
    parser.add_argument('--host', choices=('hermes', 'claude-code', 'openclaw', 'codex', 'other'), help='Host identified by the caller')
    parser.add_argument('--plugin-not-applicable', action='store_true', help='Explicitly using a skill-only route')
    for kind in ('skill', 'plugin'):
        for state in ('installed', 'enabled', 'available'):
            parser.add_argument(f'--{kind}-{state}', choices=('yes', 'no'), help='Explicit host evidence only')
        parser.add_argument(f'--{kind}-version', type=version, help='Version from explicit host evidence')


def run(args: argparse.Namespace) -> int:
    if args.plugin_not_applicable and any(getattr(args, 'plugin_' + key) is not None
                                          for key in ('installed', 'enabled', 'available', 'version')):
        print('ERROR: plugin evidence and --plugin-not-applicable cannot be combined.', file=sys.stderr)
        return 2
    try:
        with workspace_access(args.workspace) as ws:
            print(json.dumps(report(args, ws), ensure_ascii=False, indent=2))
    except UnsafeWorkspace as error:
        message = str(error) if args.lang == 'en' else 'Elige una carpeta segura fuera de Git y de la instalación; no se permiten enlaces simbólicos.'
        print(f'ERROR: {message}', file=sys.stderr)
        return 2
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', help='Explicit private candidate workspace; never created by this command')
    add_arguments(parser)
    return run(parser.parse_args())


if __name__ == '__main__':
    raise SystemExit(main())
