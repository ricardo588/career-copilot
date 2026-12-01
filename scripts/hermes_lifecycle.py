#!/usr/bin/env python3
"""Run the real local Hermes plugin lifecycle in disposable state only."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = "career-copilot"


def run(command: list[str], environment: dict[str, str]) -> str:
    completed = subprocess.run(command, cwd=ROOT, env=environment, text=True, capture_output=True)
    transcript = f"$ {' '.join(command)}\n{completed.stdout}{completed.stderr}"
    if completed.returncode:
        raise RuntimeError(transcript)
    return transcript


def installed_status(transcript: str, expected: str) -> None:
    listing = json.loads(transcript.split("\n", 1)[1])
    if len(listing) != 1 or listing[0].get("name") != PLUGIN or listing[0].get("status") != expected:
        raise RuntimeError(f"unexpected plugin listing: {listing!r}")


def verify_installed_loader(hermes: str, plugin_root: Path, data_root: Path, environment: dict[str, str]) -> None:
    runtime = subprocess.run(
        [hermes, "--print-runtime-command"], cwd=ROOT, env=environment, text=True, capture_output=True
    )
    if runtime.returncode:
        raise RuntimeError(f"unable to discover Hermes runtime:\n{runtime.stdout}{runtime.stderr}")
    command = json.loads(runtime.stdout)
    launcher = next((part for part in command if isinstance(part, str) and "sys.path.insert(0," in part), "")
    match = re.search(r"sys\.path\.insert\(0, '([^']+)'\)", launcher)
    if not isinstance(command, list) or not command or not isinstance(command[0], str) or not match:
        raise RuntimeError(f"unexpected Hermes runtime command: {command!r}")
    code = f"""
import json
import sys
from pathlib import Path
sys.path.insert(0, {match.group(1)!r})
import hermes_bootstrap
from hermes_cli.agent_plugins import load_agent_plugin
package = load_agent_plugin(Path({str(plugin_root)!r}), Path({str(data_root)!r}))
print(json.dumps({{
    'skills': [{{'name': skill.name, 'metadata': skill.frontmatter.get('metadata')}} for skill in package.skills],
    'diagnostics': [{{'scope': diagnostic.scope, 'message': diagnostic.message}} for diagnostic in package.diagnostics],
}}))
"""
    loaded = subprocess.run(
        [command[0], "-I", "-c", code], cwd=ROOT, env=environment, text=True, capture_output=True
    )
    if loaded.returncode:
        raise RuntimeError(f"installed portable loader failed:\n{loaded.stdout}{loaded.stderr}")
    result = json.loads(loaded.stdout)
    diagnostics = result.get("diagnostics")
    skills = result.get("skills")
    if diagnostics or not isinstance(skills, list) or len(skills) != 1 or skills[0].get("name") != PLUGIN:
        raise RuntimeError(f"installed portable loader did not discover exactly {PLUGIN!r}: {result!r}")
    metadata = skills[0].get("metadata")
    if not isinstance(metadata, dict) or "hermes" in metadata or not all(
        isinstance(key, str) and isinstance(value, str) for key, value in metadata.items()
    ):
        raise RuntimeError(f"installed skill metadata is not a flat string map: {metadata!r}")
    print("Installed loader evidence: skills_loaded == 1; skill == career-copilot; diagnostics == 0")


def main() -> int:
    hermes = shutil.which("hermes")
    if not hermes:
        print("BLOCKED: hermes command not found", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory(prefix="career-copilot-hermes-") as temporary:
        temporary_root = Path(temporary)
        private_workspace = temporary_root / "private-workspace"
        private_workspace.mkdir()
        sentinel = private_workspace / "synthetic-private-workspace.txt"
        sentinel.write_text("synthetic only\n", encoding="utf-8")
        environment = os.environ.copy()
        environment["HERMES_HOME"] = str(temporary_root / "hermes-home")
        # Hermes may prepare its disposable runtime. These settings make any
        # package-resolution attempt fail rather than fetch from a registry.
        environment["PIP_NO_INDEX"] = "1"
        environment["UV_OFFLINE"] = "1"
        source = f"file://{ROOT}"
        try:
            install = run([hermes, "plugins", "install", source, "--no-enable"], environment)
            disabled = run([hermes, "plugins", "list", "--user", "--json"], environment)
            installed_status(disabled, "not enabled")
            enable = run([hermes, "plugins", "enable", PLUGIN, "--no-allow-tool-override"], environment)
            enabled = run([hermes, "plugins", "list", "--user", "--json"], environment)
            installed_status(enabled, "enabled")
            installed_skill = temporary_root / "hermes-home" / "plugins" / PLUGIN / "skills" / PLUGIN
            verify_installed_loader(hermes, installed_skill.parents[1], temporary_root / "plugin-data", environment)
            demo_output = private_workspace / "demo"
            operation = run(
                [sys.executable, str(installed_skill / "scripts" / "run_synthetic_demo.py"), "--output-dir", str(demo_output)],
                environment,
            )
            result_path = demo_output / "demo-result.json"
            if not result_path.is_file():
                raise RuntimeError("installed synthetic operation did not create demo-result.json")
            result = json.loads(result_path.read_text(encoding="utf-8"))
            if result.get("external_actions") != 0 or result.get("synthetic_acquisition", {}).get("network_executed") is not False:
                raise RuntimeError("installed synthetic operation did not preserve the no-action/no-network contract")
            disable = run([hermes, "plugins", "disable", PLUGIN], environment)
            remove = run([hermes, "plugins", "remove", PLUGIN], environment)
            empty = run([hermes, "plugins", "list", "--user", "--json"], environment)
            if json.loads(empty.split("\n", 1)[1]) != []:
                raise RuntimeError("remove left a user-installed plugin")
            if sentinel.read_text(encoding="utf-8") != "synthetic only\n":
                raise RuntimeError("remove modified the external private workspace")
        except RuntimeError as exc:
            print(f"FAILED: {exc}", file=sys.stderr)
            return 1

        print("Hermes lifecycle passed: install -> discover/enable -> installed loader -> synthetic operation -> disable -> remove")
        print("Evidence: local file:// source; temporary HERMES_HOME; synthetic external workspace preserved; no host profile or candidate workspace selected.")
        print("Transcript steps captured: install, list-disabled, enable, list-enabled, installed-loader, synthetic-operation, disable, remove, list-empty.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
