from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
LIFECYCLE_PATH = ROOT / "scripts" / "codex_lifecycle.py"
SPEC = importlib.util.spec_from_file_location("codex_lifecycle", LIFECYCLE_PATH)
assert SPEC and SPEC.loader
lifecycle = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(lifecycle)


class CodexLifecycleSafetyTests(unittest.TestCase):
    def test_prepare_writes_all_safety_controls_only_to_a_new_external_root(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "lifecycle"
            lifecycle.prepare(root)
            codex_home, marketplace, workspace = lifecycle.root_paths(root)
            self.assertTrue(codex_home.is_dir())
            self.assertFalse(marketplace.exists())
            self.assertFalse(workspace.exists())
            config = (codex_home / "config.toml").read_text(encoding="utf-8")
            for expected in (
                'web_search = "disabled"',
                "apps = false",
                "remote_plugin = false",
                "hooks = false",
                "multi_agent = false",
                "enabled = false",
            ):
                self.assertIn(expected, config)

    def test_prepare_refuses_a_root_inside_the_repository(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "outside the repository"):
            lifecycle.prepare(ROOT / "temporary-codex-state")

    def test_trace_rejects_a_mutating_or_network_command(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text(
                '{"type":"item.completed","item":{"type":"command_execution","command":"/bin/zsh -lc \'curl https://example.test\'"}}\n',
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RuntimeError, "prohibited command"):
                lifecycle.inspect_trace(trace)

    def test_json_command_parses_stdout_when_codex_emits_a_warning_on_stderr(self) -> None:
        completed = SimpleNamespace(returncode=0, stdout='{"installed": []}\n', stderr="safe warning\n")
        with patch.object(lifecycle.subprocess, "run", return_value=completed):
            self.assertEqual(
                {"installed": []},
                lifecycle.json_command(["codex", "plugin", "list", "--json"], {}, ROOT),
            )

    def test_trace_allows_a_read_only_git_marker_check(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            trace = Path(temporary) / "trace.jsonl"
            trace.write_text(
                '{"type":"item.completed","item":{"type":"command_execution","command":"/bin/zsh -lc \'[[ -e .git ]] && print git-marker\'"}}\n',
                encoding="utf-8",
            )
            lifecycle.inspect_trace(trace)


if __name__ == "__main__":
    unittest.main()
