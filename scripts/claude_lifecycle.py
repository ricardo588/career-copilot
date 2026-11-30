#!/usr/bin/env python3
"""Run a real local Claude Code plugin lifecycle in disposable state only."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = "career-copilot@career-copilot-local"
MARKETPLACE = "career-copilot-local"


def run(command: list[str], environment: dict[str, str]) -> str:
    completed = subprocess.run(command, cwd=ROOT, env=environment, text=True, capture_output=True)
    transcript = f"$ {' '.join(command)}\n{completed.stdout}{completed.stderr}"
    if completed.returncode:
        raise RuntimeError(transcript)
    return transcript


def json_result(transcript: str) -> object:
    try:
        return json.loads(transcript.split("\n", 1)[1])
    except (IndexError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"expected JSON command output: {transcript}") from exc


def main() -> int:
    claude = shutil.which("claude")
    if not claude:
        print("BLOCKED: claude command not found", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory(prefix="career-copilot-claude-") as temporary:
        temporary_root = Path(temporary)
        marketplace = temporary_root / "marketplace"
        private_workspace = temporary_root / "private-workspace"
        private_workspace.mkdir()
        sentinel = private_workspace / "synthetic-private-workspace.txt"
        sentinel.write_text("synthetic only\n", encoding="utf-8")
        environment = os.environ.copy()
        environment["CLAUDE_CONFIG_DIR"] = str(temporary_root / "claude-config")
        try:
            run([sys.executable, str(ROOT / "scripts" / "build_claude_marketplace.py"), "--output", str(marketplace)], environment)
            run([claude, "plugin", "validate", str(marketplace)], environment)
            added = json_result(run([claude, "plugin", "marketplace", "add", str(marketplace), "--scope", "user", "--json"], environment))
            if not isinstance(added, dict) or added.get("outcome") != "ok":
                raise RuntimeError(f"marketplace add did not succeed: {added!r}")
            installed = json_result(run([claude, "plugin", "install", PLUGIN, "--scope", "user", "--json"], environment))
            if not isinstance(installed, dict) or installed.get("outcome") != "ok":
                raise RuntimeError(f"plugin install did not succeed: {installed!r}")
            listed = json_result(run([claude, "plugin", "list", "--json"], environment))
            if not isinstance(listed, list) or len(listed) != 1:
                raise RuntimeError(f"unexpected installed-plugin list: {listed!r}")
            record = listed[0]
            if record.get("id") != PLUGIN or record.get("enabled") is not True:
                raise RuntimeError(f"plugin was not enabled after install: {record!r}")
            install_path = Path(str(record.get("installPath", "")))
            config_root = Path(environment["CLAUDE_CONFIG_DIR"])
            if config_root not in install_path.parents:
                raise RuntimeError(f"plugin install escaped disposable config directory: {install_path}")
            details = run([claude, "plugin", "details", PLUGIN], environment)
            for required in ("Skills (1)", "career-copilot", "Hooks (0)", "MCP servers (0)", "LSP servers (0)"):
                if required not in details:
                    raise RuntimeError(f"plugin discovery missing expected inventory item: {required}")
            installed_skill = install_path / "skills" / "career-copilot"
            demo_output = private_workspace / "demo"
            run([sys.executable, str(installed_skill / "scripts" / "run_synthetic_demo.py"), "--output-dir", str(demo_output)], environment)
            result = json.loads((demo_output / "demo-result.json").read_text(encoding="utf-8"))
            if result.get("external_actions") != 0 or result.get("synthetic_acquisition", {}).get("network_executed") is not False:
                raise RuntimeError("installed synthetic operation did not preserve the no-action/no-network contract")
            disabled = json_result(run([claude, "plugin", "disable", PLUGIN, "--scope", "user", "--json"], environment))
            if not isinstance(disabled, dict) or disabled.get("outcome") != "ok":
                raise RuntimeError(f"plugin disable did not succeed: {disabled!r}")
            removed = json_result(run([claude, "plugin", "uninstall", PLUGIN, "--scope", "user", "--json"], environment))
            if not isinstance(removed, dict) or removed.get("outcome") != "ok":
                raise RuntimeError(f"plugin removal did not succeed: {removed!r}")
            marketplace_removed = json_result(run([claude, "plugin", "marketplace", "remove", MARKETPLACE, "--scope", "user", "--json"], environment))
            if not isinstance(marketplace_removed, dict) or marketplace_removed.get("outcome") != "ok":
                raise RuntimeError(f"marketplace removal did not succeed: {marketplace_removed!r}")
            final_list = json_result(run([claude, "plugin", "list", "--json"], environment))
            if final_list != []:
                raise RuntimeError(f"remove left installed plugins: {final_list!r}")
            if sentinel.read_text(encoding="utf-8") != "synthetic only\n":
                raise RuntimeError("remove modified the external private workspace")
        except (OSError, RuntimeError, ValueError) as exc:
            print(f"FAILED: {exc}", file=sys.stderr)
            return 1

        print("Claude lifecycle passed: validate -> marketplace add -> install -> discover -> synthetic operation -> disable -> uninstall -> marketplace remove")
        print("Evidence: local generated marketplace; disposable CLAUDE_CONFIG_DIR; installed-core synthetic operation; external synthetic workspace preserved.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
