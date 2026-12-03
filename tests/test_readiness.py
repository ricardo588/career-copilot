import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from typing import Any

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills' / 'career-copilot' / 'scripts'


class ReadinessTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.workspace = self.root / 'private'

    def call(self, *options, onboarding=False, workspace=True, code=0) -> Any:
        command = ['-B', str(SCRIPTS / ('onboarding.py' if onboarding else 'readiness.py'))]
        if workspace:
            command += ['--workspace', str(self.workspace)]
        if onboarding:
            command += ['readiness']
        result = subprocess.run([sys.executable, *command, *options], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, code, result.stderr)
        return json.loads(result.stdout) if not code else result.stderr

    def put(self, name, value):
        self.workspace.mkdir(exist_ok=True)
        (self.workspace / name).write_text(json.dumps(value), encoding='utf-8')

    def items(self, report):
        return {item['id']: item for item in report['items']}

    def complete(self):
        self.put('.career_copilot_onboarding.json', {'schema_version': 5, 'status': 'complete'})
        self.put('profile.yaml', {'profile': {'target_roles': ['FAKE_PRIVATE_ROLE'], 'target_seniority': ['senior']}, 'constraints': {'countries': ['Mexico']}, 'permissions': {'external_action_mode': 'draft_only'}, 'documents': {'primary_cv': 'cv.txt', 'cv_import_status': 'confirmed'}, 'integrations': {'obsidian': {'enabled': False}, 'gmail': {'enabled': True, 'user_id': 'FAKE_PRIVATE_ACCOUNT'}, 'google_sheets': {'enabled': False}}})
        self.put('rules.yaml', {'search': {'source_priority': ['official_company_sites']}, 'tracker': {'backend': 'local_csv', 'file': 'tracker.csv'}})
        (self.workspace / 'cv.txt').write_text('FAKE_CV_NOT_FOR_OUTPUT')
        (self.workspace / 'tracker.csv').write_bytes((SCRIPTS.parent / 'templates' / 'tracker.template.csv').read_bytes())
        for name in ('notes', 'applications'):
            (self.workspace / name).mkdir()
        (self.workspace / 'stories.jsonl').write_text('\n'.join(json.dumps(s) for s in ({'user_confirmed': False, 'title': 'FAKE_PRIVATE_DRAFT'}, {'user_confirmed': True, 'confidentiality': 'shareable', 'title': 'FAKE_PRIVATE_STORY', 'context': 'Example', 'challenge': 'Example', 'actions': ['Example']}, {'user_confirmed': True, 'confidentiality': 'restricted', 'context': 'Example', 'challenge': 'Example', 'actions': ['Example']}, {'title': 'legacy'})))

    def test_missing_and_unselected_workspaces_do_not_create_anything(self):
        for onboarding in (False, True):
            report = self.call(onboarding=onboarding, workspace=onboarding)
            self.assertEqual(self.items(report)['workspace']['status'], 'missing')
            self.assertEqual(self.items(report)['cv']['status'], 'unverified')
            self.assertEqual(report['next_step']['item'], 'workspace')
        self.assertFalse(self.workspace.exists())

    def test_both_entrypoints_run_without_creating_bytecode_caches(self):
        copied_skill = self.root / 'distribution' / 'skills' / 'career-copilot'
        shutil.copytree(SCRIPTS.parent, copied_skill, ignore=shutil.ignore_patterns('__pycache__'))
        scripts = copied_skill / 'scripts'
        env = {key: val for key, val in os.environ.items() if key not in ('PYTHONDONTWRITEBYTECODE', 'PYTHONPYCACHEPREFIX')}
        for args in ([str(scripts / 'readiness.py')],
                     [str(scripts / 'onboarding.py'), '--workspace', str(self.workspace), 'readiness']):
            result = subprocess.run([sys.executable, *args], env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.items(json.loads(result.stdout))['workspace']['status'], 'missing')
        self.assertFalse(list(copied_skill.rglob('__pycache__')))

    def test_empty_workspace_uses_default_draft_only_without_connecting(self):
        self.workspace.mkdir()
        report = self.call('--lang', 'es')
        items = self.items(report)
        self.assertEqual(items['onboarding']['status'], 'missing')
        self.assertEqual(items['obsidian']['status'], 'not_applicable')
        self.assertEqual(items['external_action_mode']['mode'], 'draft_only')
        self.assertEqual(items['host']['status'], 'unverified')
        self.assertIn('Inicia', report['next_step']['text'])
        self.assertEqual(sorted(self.workspace.iterdir()), [])

    def test_review_requires_explicit_evidence_not_import_confirmation(self):
        self.complete()
        first = self.call('--goal', 'interview')
        self.assertEqual(self.items(first)['cv']['review'], 'unverified')
        self.assertEqual(first['next_step']['item'], 'cv')
        verified = self.call('--confirm-reviewed-cv', '--goal', 'interview', '--skill-available', 'yes', '--skill-version', '0.19.2', '--plugin-installed', 'yes', '--plugin-enabled', 'no')
        items = self.items(verified)
        self.assertEqual(items['cv']['status'], 'ready')
        self.assertEqual(items['cv']['review'], 'confirmed_this_run')
        self.assertEqual(items['stories']['counts'], {'draft': 1, 'confirmed': 2, 'reusable': 1, 'unverified': 1})
        self.assertEqual(items['tracker']['status'], 'ready')
        self.assertEqual(items['gmail']['status'], 'unverified')
        self.assertEqual(items['gmail']['configured'], True)
        self.assertEqual(items['plugin']['installed'], 'yes')
        self.assertEqual(items['plugin']['enabled'], 'no')
        self.assertEqual(items['plugin']['available'], 'unknown')
        self.assertEqual(items['skill']['version'], '0.19.2')
        self.assertEqual(verified['next_step']['item'], 'interview')
        self.assertNotIn('FAKE_', json.dumps(verified))
        self.assertNotIn(str(self.workspace), json.dumps(verified))
        self.assertEqual(self.items(self.call())['cv']['review'], 'unverified')

    def test_in_progress_legacy_checkpoint_is_not_migrated(self):
        self.put('.career_copilot_onboarding.json', {'schema_version': 1, 'status': 'in_progress', 'answers': {'documents': {'has_cv': False}}})
        path = self.workspace / '.career_copilot_onboarding.json'
        before = path.stat(), path.read_bytes()
        report = self.call(onboarding=True)
        self.assertEqual(self.items(report)['onboarding']['status'], 'missing')
        self.assertEqual(self.items(report)['cv']['availability'], 'not_registered')
        self.assertEqual((path.stat().st_mtime_ns, path.read_bytes()), (before[0].st_mtime_ns, before[1]))
        self.assertEqual([p.name for p in self.workspace.iterdir()], [path.name])

    def test_unsafe_or_bad_inputs_never_leak_or_count_ready(self):
        self.complete()
        outside = self.root / 'FAKE_SECRET_FILE'; outside.write_text('FAKE_SECRET_CONTENT')
        (self.workspace / 'cv.txt').unlink(); (self.workspace / 'cv.txt').symlink_to(outside)
        (self.workspace / 'stories.jsonl').unlink(); os.mkfifo(self.workspace / 'stories.jsonl')
        (self.workspace / 'tracker.csv').write_text('NOT_TRACKER_HEADER\nFAKE_SECRET_CONTENT')
        report = self.call('--confirm-reviewed-cv')
        for key in ('cv', 'stories', 'tracker'):
            self.assertEqual(self.items(report)[key]['status'], 'unverified')
        self.assertNotIn('FAKE_SECRET', json.dumps(report))
        (self.workspace / '.git').mkdir()
        self.assertNotIn(str(self.workspace), self.call(code=2))

    def test_configured_external_destinations_are_not_read(self):
        self.complete()
        profile = json.loads((self.workspace / 'profile.yaml').read_text())
        profile['integrations']['obsidian'] = {'enabled': True, 'folder': 'FAKE_PRIVATE_FOLDER', 'vault_env': 'HOME'}
        self.put('profile.yaml', profile)
        self.put('rules.yaml', {'search': {}, 'tracker': {'backend': 'google_sheets'}})
        report = self.call()
        items = self.items(report)
        self.assertEqual(items['artifacts']['local_status'], 'ready')
        self.assertEqual(items['artifacts']['obsidian_config_key'], 'integrations.obsidian.folder')
        self.assertEqual(items['obsidian']['status'], 'unverified')
        self.assertEqual(items['tracker']['status'], 'unverified')
        self.assertEqual(report['external_actions'], 0)
        self.assertNotIn('FAKE_', json.dumps(report))

    def test_private_inputs_and_permissions_are_not_modified(self):
        self.complete()
        def snapshot():
            return {p.name: (p.stat().st_mode, p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
                    for p in self.workspace.iterdir()}
        before = snapshot()
        report = self.call('--confirm-reviewed-cv', '--plugin-not-applicable', onboarding=True)
        self.assertEqual(self.items(report)['plugin']['status'], 'not_applicable')
        self.assertEqual(before, snapshot())
        self.call('--plugin-not-applicable', '--plugin-version', '0.19.2', code=2)

    def test_conflicting_external_policy_and_malformed_inputs_are_unverified(self):
        self.complete()
        data = json.loads((self.workspace / 'profile.yaml').read_text())
        data['permissions'] = {'external_action_mode': 'confirm_each_external', 'external_action_mode_locked': True}
        self.put('profile.yaml', data)
        (self.workspace / 'cv.txt').write_bytes(b'')
        (self.workspace / 'stories.jsonl').write_text('{invalid PRIVATE_SENTINEL}')
        report = self.call('--confirm-reviewed-cv', '--lang', 'es')
        for key in ('external_action_mode', 'cv', 'stories'):
            self.assertEqual(self.items(report)[key]['status_label'], 'No verificado')
        self.assertNotIn('PRIVATE_SENTINEL', json.dumps(report))

    def test_does_not_follow_workspace_symlink_or_nested_git_tracker(self):
        self.complete()
        nested = self.workspace / 'nested'
        nested.mkdir()
        (nested / '.git').touch()
        (nested / 'track.csv').write_bytes((self.workspace / 'tracker.csv').read_bytes())
        self.put('rules.yaml', {'tracker': {'backend': 'local_csv', 'file': 'nested/track.csv'}})
        self.assertEqual(self.items(self.call())['tracker']['status'], 'unverified')
        alias = self.root / 'alias'
        alias.symlink_to(self.workspace, target_is_directory=True)
        self.workspace = alias
        self.call(code=2)

    def test_optional_accounts_and_empty_story_bank_do_not_block_direct_goals(self):
        self.complete()
        self.assertEqual(self.call('--confirm-reviewed-cv')['next_step']['item'], 'search')
        (self.workspace / 'stories.jsonl').unlink()
        self.assertEqual(self.call('--confirm-reviewed-cv')['next_step']['item'], 'stories')
        for goal in ('vacancy', 'interview'):
            report = self.call('--confirm-reviewed-cv', '--goal', goal)
            self.assertEqual(self.items(report)['stories']['status'], 'missing')
            self.assertEqual(report['next_step']['item'], goal)


if __name__ == '__main__':
    unittest.main()
