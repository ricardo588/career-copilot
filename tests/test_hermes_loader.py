from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any, cast


ROOT = Path(__file__).resolve().parents[1]


def hermes_runtime() -> tuple[str, str]:
    hermes = shutil.which("hermes")
    if not hermes:
        raise unittest.SkipTest("Hermes CLI is required for the portable loader test")
    completed = subprocess.run(
        [hermes, "--print-runtime-command"],
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode:
        raise RuntimeError(completed.stderr or completed.stdout)
    command = json.loads(completed.stdout)
    if not isinstance(command, list) or not command or not isinstance(command[0], str):
        raise RuntimeError(f"unexpected Hermes runtime command: {command!r}")
    launcher = next((part for part in command if isinstance(part, str) and "sys.path.insert(0," in part), "")
    match = re.search(r"sys\.path\.insert\(0, '([^']+)'\)", launcher)
    if not match:
        raise RuntimeError("Hermes runtime command did not declare its source path")
    return command[0], match.group(1)


def load_portable_package(plugin_root: Path, data_root: Path) -> dict[str, list[dict[str, Any]]]:
    python, hermes_root = hermes_runtime()
    code = f"""
import json
import sys
from pathlib import Path
sys.path.insert(0, {hermes_root!r})
import hermes_bootstrap
from hermes_cli.agent_plugins import load_agent_plugin
package = load_agent_plugin(Path({str(plugin_root)!r}), Path({str(data_root)!r}))
print(json.dumps({{
    'skills': [{{'name': skill.name, 'metadata': skill.frontmatter.get('metadata')}} for skill in package.skills],
    'diagnostics': [{{'scope': diagnostic.scope, 'message': diagnostic.message}} for diagnostic in package.diagnostics],
}}))
"""
    completed = subprocess.run(
        [python, "-I", "-c", code],
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode:
        raise RuntimeError(completed.stderr or completed.stdout)
    return cast(dict[str, list[dict[str, Any]]], json.loads(completed.stdout))


class HermesPortableLoaderTests(unittest.TestCase):
    def test_loader_accepts_exactly_one_skill_with_flat_string_metadata(self) -> None:
        with tempfile.TemporaryDirectory(prefix="career-copilot-loader-") as temporary:
            package = load_portable_package(ROOT, Path(temporary) / "data")

        self.assertEqual([], package["diagnostics"])
        self.assertEqual(1, len(package["skills"]))
        skill = package["skills"][0]
        self.assertEqual("career-copilot", skill["name"])
        metadata = skill["metadata"]
        self.assertIsInstance(metadata, dict)
        self.assertNotIn("hermes", metadata)
        self.assertTrue(all(isinstance(key, str) and isinstance(value, str) for key, value in metadata.items()))


if __name__ == "__main__":
    unittest.main()
