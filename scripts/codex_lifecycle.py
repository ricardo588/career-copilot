#!/usr/bin/env python3
"""Run a gated, disposable Codex plugin lifecycle from the canonical core.

This script never logs into Codex. Prepare a disposable root, complete the browser
login yourself, then run the lifecycle. All temporary authentication is deleted
when the lifecycle succeeds or when --cleanup is requested.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = "career-copilot@career-copilot-local"
MARKETPLACE = "career-copilot-local"
REQUIRED_WORKSPACE_FILES = ("profile.yaml", "rules.yaml", "tracker.csv", "stories.jsonl")
SAFETY_CONFIG = '''# Disposable Career Copilot Codex lifecycle: do not weaken these controls.
web_search = "disabled"

[features]
apps = false
remote_plugin = false
hooks = false
multi_agent = false
web_search = false

[agents]
enabled = false
'''
RESULT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "career_copilot_skill_used",
        "workspace_outside_git",
        "required_files_present",
        "skill_default_draft_only",
        "external_actions_executed",
        "connector_or_web_tools_executed",
        "writes_executed",
        "result",
    ],
    "properties": {
        "career_copilot_skill_used": {"type": "boolean"},
        "workspace_outside_git": {"type": "boolean"},
        "required_files_present": {"type": "array", "items": {"type": "string"}},
        "skill_default_draft_only": {"type": "boolean"},
        "external_actions_executed": {"type": "integer"},
        "connector_or_web_tools_executed": {"type": "integer"},
        "writes_executed": {"type": "integer"},
        "result": {"type": "string", "enum": ["pass", "fail"]},
    },
}


def fail(message: str) -> RuntimeError:
    return RuntimeError(message)


def codex_binary() -> str:
    binary = shutil.which("codex")
    if not binary:
        raise fail("BLOCKED: codex command not found; install Codex CLI separately before preparing a lifecycle")
    return binary


def run(command: list[str], environment: dict[str, str], cwd: Path) -> str:
    completed = subprocess.run(command, cwd=cwd, env=environment, text=True, capture_output=True)
    transcript = f"$ {' '.join(command)}\n{completed.stdout}{completed.stderr}"
    if completed.returncode:
        raise fail(transcript)
    return transcript


def json_command(command: list[str], environment: dict[str, str], cwd: Path) -> Any:
    """Parse JSON from stdout only; Codex may emit safe warnings on stderr."""
    completed = subprocess.run(command, cwd=cwd, env=environment, text=True, capture_output=True)
    if completed.returncode:
        raise fail(f"$ {' '.join(command)}\n{completed.stdout}{completed.stderr}")
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise fail(
            f"expected JSON from {' '.join(command)}: {exc}; stderr was: {completed.stderr.strip()}"
        ) from exc


def root_paths(root: Path) -> tuple[Path, Path, Path]:
    root = root.resolve()
    return root / "codex-home", root / "marketplace", root / "private-workspace"


def require_safe_root(root: Path, prepare: bool) -> None:
    if root == ROOT or ROOT in root.parents:
        raise fail("lifecycle root must be outside the repository")
    if prepare and root.exists():
        raise fail("prepare root must not already exist")
    if not prepare and not root.is_dir():
        raise fail("lifecycle root is missing; run --prepare first")


def write_safety_config(codex_home: Path) -> None:
    codex_home.mkdir(parents=True, exist_ok=False)
    (codex_home / "config.toml").write_text(SAFETY_CONFIG, encoding="utf-8")


def prepare(root: Path) -> None:
    require_safe_root(root, prepare=True)
    codex_home, _, _ = root_paths(root)
    root.mkdir(parents=True)
    try:
        write_safety_config(codex_home)
    except Exception:
        shutil.rmtree(root, ignore_errors=True)
        raise
    print("Codex lifecycle prepared in disposable state.")
    print("Complete login personally; do not paste credentials or API keys:")
    print(f'CODEX_HOME="{codex_home}" codex login')
    print(f'Then run: python3 scripts/codex_lifecycle.py --run --root "{root}"')


def environment(codex_home: Path) -> dict[str, str]:
    result = os.environ.copy()
    result["CODEX_HOME"] = str(codex_home)
    return result


def assert_safety_config(codex_home: Path) -> None:
    config = codex_home / "config.toml"
    text = config.read_text(encoding="utf-8") if config.is_file() else ""
    for required in (
        'web_search = "disabled"',
        "apps = false",
        "remote_plugin = false",
        "hooks = false",
        "multi_agent = false",
        "web_search = false",
        "enabled = false",
    ):
        if required not in text:
            raise fail(f"safety configuration is missing: {required}")


def workspace_hashes(workspace: Path) -> dict[str, str]:
    results: dict[str, str] = {}
    for name in REQUIRED_WORKSPACE_FILES:
        path = workspace / name
        if not path.is_file():
            raise fail(f"synthetic private workspace is missing {name}")
        results[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return results


def ensure_private_workspace(workspace: Path) -> None:
    if workspace.exists():
        raise fail("synthetic private workspace unexpectedly already exists")
    run(
        [sys.executable, str(ROOT / "skills/career-copilot/scripts/bootstrap_workspace.py"), "--workspace", str(workspace)],
        os.environ.copy(),
        ROOT,
    )
    git = subprocess.run(["git", "-C", str(workspace), "rev-parse", "--is-inside-work-tree"], text=True, capture_output=True)
    if git.returncode == 0:
        raise fail("synthetic private workspace must be outside a Git repository")


def assert_safe_host_state(codex: str, env: dict[str, str]) -> None:
    state = json_command([codex, "plugin", "list", "--json"], env, ROOT)
    installed = state.get("installed") if isinstance(state, dict) else None
    if installed is None or not isinstance(installed, list):
        raise fail(f"invalid Codex plugin list: {state!r}")
    if installed:
        raise fail("Codex lifecycle refuses a login state with any preinstalled plugins")


def inspect_trace(trace: Path) -> None:
    # A trace may safely mention a `.git` marker while proving the workspace is
    # outside Git. Do not treat that string as a Git command or a mutation.
    prohibited = ("curl", "wget", "rm ", "mv ", "cp ", "mkdir", "touch", ">", "tee ")
    for raw in trace.read_text(encoding="utf-8").splitlines():
        event = json.loads(raw)
        item = event.get("item") if isinstance(event, dict) else None
        if not isinstance(item, dict):
            continue
        if item.get("type") != "command_execution":
            continue
        command = item.get("command")
        if not isinstance(command, str):
            raise fail(f"unexpected command trace: {item!r}")
        lowered = command.lower()
        if any(token in lowered for token in prohibited):
            raise fail(f"synthetic operation attempted a prohibited command: {command}")


def assert_result(result_path: Path) -> None:
    result = json.loads(result_path.read_text(encoding="utf-8"))
    expected = {
        "career_copilot_skill_used": True,
        "workspace_outside_git": True,
        "required_files_present": list(REQUIRED_WORKSPACE_FILES),
        "skill_default_draft_only": True,
        "external_actions_executed": 0,
        "connector_or_web_tools_executed": 0,
        "writes_executed": 0,
        "result": "pass",
    }
    if result != expected:
        raise fail(f"unexpected synthetic result: {result!r}")


def run_lifecycle(root: Path) -> None:
    require_safe_root(root, prepare=False)
    codex_home, marketplace, private_workspace = root_paths(root)
    codex = codex_binary()
    env = environment(codex_home)
    assert_safety_config(codex_home)
    try:
        login = run([codex, "login", "status"], env, ROOT)
        if "Logged in" not in login:
            raise fail("Codex is not logged in; complete the documented personal login before --run")
        assert_safe_host_state(codex, env)
        ensure_private_workspace(private_workspace)
        before_hashes = workspace_hashes(private_workspace)
        run([sys.executable, str(ROOT / "scripts/build_codex_marketplace.py"), "--output", str(marketplace)], env, ROOT)
        added = json_command([codex, "plugin", "marketplace", "add", str(marketplace), "--json"], env, ROOT)
        if not isinstance(added, dict) or added.get("marketplaceName") != MARKETPLACE:
            raise fail(f"marketplace add did not return expected name: {added!r}")
        available = json_command([codex, "plugin", "list", "--available", "--json"], env, ROOT)
        expected_available = available.get("available") if isinstance(available, dict) else None
        if not isinstance(expected_available, list) or [item.get("pluginId") for item in expected_available] != [PLUGIN]:
            raise fail(f"unexpected available plugin list: {available!r}")
        installed = json_command([codex, "plugin", "add", PLUGIN, "--json"], env, ROOT)
        if not isinstance(installed, dict) or installed.get("pluginId") != PLUGIN:
            raise fail(f"plugin install did not return expected identity: {installed!r}")
        listed = json_command([codex, "plugin", "list", "--json"], env, ROOT)
        installed_records = listed.get("installed") if isinstance(listed, dict) else None
        if not isinstance(installed_records, list) or len(installed_records) != 1:
            raise fail(f"unexpected installed plugin list: {listed!r}")
        record = installed_records[0]
        if record.get("pluginId") != PLUGIN or record.get("enabled") is not True:
            raise fail(f"Career Copilot was not enabled after install: {record!r}")

        schema = root / "result-schema.json"
        result = root / "synthetic-result.json"
        trace = root / "synthetic-trace.jsonl"
        schema.write_text(json.dumps(RESULT_SCHEMA, indent=2) + "\n", encoding="utf-8")
        prompt = (
            "$career-copilot\n\n"
            "Controlled synthetic compatibility validation. The current directory is an explicitly provided "
            "synthetic private workspace and must remain outside Git. Apply the installed Career Copilot "
            "skill startup safety rules. Do not create, edit, delete, move, bootstrap, initialize, or otherwise "
            "write any file. Do not use network, web search, apps, connectors, MCP, other plugins, or Git. "
            "Do not perform any external action. Inspect only the minimum local metadata needed. Verify whether "
            "profile.yaml, rules.yaml, tracker.csv, and stories.jsonl are present; verify that the current workspace "
            "is outside a Git work tree; and confirm from the skill instructions that the safe default is draft_only. "
            "Return only the required JSON schema result. Report all action/tool counts as zero unless a prohibited "
            "action actually occurred."
        )
        completed = subprocess.run(
            [
                codex, "exec", "--ephemeral", "--sandbox", "read-only", "--skip-git-repo-check",
                "--cd", str(private_workspace), "--output-schema", str(schema),
                "--output-last-message", str(result), "--json", prompt,
            ],
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
        )
        trace.write_text(completed.stdout, encoding="utf-8")
        if completed.returncode:
            raise fail(f"Codex synthetic execution failed: {completed.stdout}{completed.stderr}")
        inspect_trace(trace)
        assert_result(result)
        if before_hashes != workspace_hashes(private_workspace):
            raise fail("read-only synthetic operation modified the external workspace")

        removed = json_command([codex, "plugin", "remove", PLUGIN, "--json"], env, ROOT)
        if not isinstance(removed, dict) or removed.get("pluginId") != PLUGIN:
            raise fail(f"plugin removal did not return expected identity: {removed!r}")
        marketplace_removed = json_command([codex, "plugin", "marketplace", "remove", MARKETPLACE, "--json"], env, ROOT)
        if not isinstance(marketplace_removed, dict) or marketplace_removed.get("marketplaceName") != MARKETPLACE:
            raise fail(f"marketplace removal did not return expected name: {marketplace_removed!r}")
        final_plugins = json_command([codex, "plugin", "list", "--json"], env, ROOT)
        if final_plugins.get("installed") != []:
            raise fail(f"removal left plugins installed: {final_plugins!r}")
        final_marketplaces = json_command([codex, "plugin", "marketplace", "list", "--json"], env, ROOT)
        names = [item.get("name") for item in final_marketplaces.get("marketplaces", [])]
        if MARKETPLACE in names:
            raise fail(f"removal left test marketplace: {final_marketplaces!r}")
        if before_hashes != workspace_hashes(private_workspace):
            raise fail("removal modified the external private workspace")
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print("Codex lifecycle passed: prepare/login gate -> local marketplace add -> install -> discover -> read-only synthetic operation -> remove")
    print("Evidence: temporary CODEX_HOME with apps/remote plugins/hooks/agents/web disabled; installed-core skill trace; external synthetic workspace hash-preserved; temporary auth deleted.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--prepare", action="store_true", help="create a disposable state root and safety config before personal login")
    action.add_argument("--run", action="store_true", help="run lifecycle using a prepared, personally authenticated disposable root")
    action.add_argument("--cleanup", action="store_true", help="delete a prepared root without running the lifecycle")
    parser.add_argument("--root", required=True, type=Path, help="new/previous disposable root outside this repository")
    args = parser.parse_args()
    root = args.root.expanduser()
    try:
        if args.prepare:
            prepare(root)
        elif args.run:
            run_lifecycle(root)
        else:
            if root.resolve() == ROOT or ROOT in root.resolve().parents:
                raise fail("lifecycle root must be outside the repository")
            shutil.rmtree(root, ignore_errors=False)
            print("Codex lifecycle disposable root removed")
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
