#!/usr/bin/env python3
"""Run the real local Hermes plugin lifecycle in disposable state only."""

from __future__ import annotations

import json
import os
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

        print("Hermes lifecycle passed: install -> discover/enable -> synthetic operation -> disable -> remove")
        print("Evidence: local file:// source; temporary HERMES_HOME; synthetic external workspace preserved; no host profile or candidate workspace selected.")
        print("Transcript steps captured: install, list-disabled, enable, list-enabled, synthetic-operation, disable, remove, list-empty.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
