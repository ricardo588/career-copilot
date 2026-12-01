#!/usr/bin/env python3
"""Run an isolated OpenClaw managed-skill lifecycle without a registry."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills" / "career-copilot"


def run(command: list[str], environment: dict[str, str], cwd: Path, *, check: bool = True) -> str:
    completed = subprocess.run(command, cwd=cwd, env=environment, text=True, capture_output=True)
    transcript = f"$ {' '.join(command)}\n{completed.stdout}{completed.stderr}"
    if check and completed.returncode:
        raise RuntimeError(transcript)
    return transcript


def main() -> int:
    openclaw = shutil.which("openclaw")
    if not openclaw:
        print("BLOCKED: openclaw command not found", file=sys.stderr)
        return 2
    if not (CORE / "SKILL.md").is_file():
        print(f"FAILED: canonical skill source is missing: {CORE / 'SKILL.md'}", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="career-copilot-openclaw-") as temporary:
        temp = Path(temporary)
        state = temp / "state"
        installed = state / "skills" / "career-copilot"
        private_workspace = temp / "private-workspace"
        private_workspace.mkdir()
        sentinel = private_workspace / "synthetic-private-workspace.txt"
        sentinel.write_text("synthetic only\n", encoding="utf-8")
        environment = os.environ.copy()
        environment.update(
            {
                "HOME": str(temp / "home"),
                "OPENCLAW_HOME": str(temp / "home"),
                "OPENCLAW_STATE_DIR": str(state),
                "OPENCLAW_CONFIG_PATH": str(temp / "config.json"),
            }
        )
        try:
            # The installed 2026.5.18 CLI does not yet parse `skills install ./path`.
            # Its actual documented managed-skill discovery root is nevertheless
            # `<state-dir>/skills`; copy the canonical source there in disposable
            # state, exactly as a private managed-library install would materialize it.
            installed.parent.mkdir(parents=True)
            shutil.copytree(CORE, installed, symlinks=False)
            if not (installed / "SKILL.md").is_file():
                raise RuntimeError("managed install did not create its SKILL.md")

            info = run([openclaw, "skills", "info", "career-copilot"], environment, temp)
            for required in (
                "career-copilot",
                "Source: openclaw-managed",
                f"Path: {(installed / 'SKILL.md').resolve()}",
                "Visible to model: yes",
            ):
                if required not in info:
                    raise RuntimeError(f"managed skill discovery missing expected evidence: {required}")
            status = run([openclaw, "skills", "check"], environment, temp)
            if "career-copilot" not in status or "Ready and visible to model:" not in status:
                raise RuntimeError("managed skill was not ready and visible to the OpenClaw model")

            demo_output = private_workspace / "demo"
            run([sys.executable, str(installed / "scripts" / "run_synthetic_demo.py"), "--output-dir", str(demo_output)], environment, temp)
            result = json.loads((demo_output / "demo-result.json").read_text(encoding="utf-8"))
            if result.get("external_actions") != 0 or result.get("synthetic_acquisition", {}).get("network_executed") is not False:
                raise RuntimeError("installed synthetic operation did not preserve the no-action/no-network contract")

            shutil.rmtree(installed)
            removed = subprocess.run(
                [openclaw, "skills", "info", "career-copilot"],
                cwd=temp,
                env=environment,
                text=True,
                capture_output=True,
            )
            removal_transcript = removed.stdout + removed.stderr
            if "not found" not in removal_transcript.lower():
                raise RuntimeError(f"managed removal left the skill discoverable: {removal_transcript}")
            if sentinel.read_text(encoding="utf-8") != "synthetic only\n":
                raise RuntimeError("managed removal modified the external private workspace")
        except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
            print(f"FAILED: {exc}", file=sys.stderr)
            return 1

    print("OpenClaw lifecycle passed: disposable managed install -> discover -> synthetic operation -> removal")
    print("Evidence: configured state/skills root; installed-core operation; no registry, gateway, login, network, or publication; external synthetic workspace preserved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
