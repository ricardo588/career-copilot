#!/usr/bin/env python3
"""Exercise the real local Hermes plugin lifecycle in disposable state only."""
from __future__ import annotations

import argparse
import hashlib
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
    result = subprocess.run(command, cwd=environment["HOME"], env=environment,
                            text=True, capture_output=True, timeout=120)
    if result.returncode:
        raise RuntimeError(f"$ {' '.join(command)}\n{result.stdout}{result.stderr}")
    return result.stdout


def plugin_inventory(stdout: str) -> dict[str, dict]:
    listing = json.loads(stdout)
    if not isinstance(listing, list):
        raise ValueError("plugin inventory must be a JSON list")
    rows = {}
    for item in listing:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"]:
            raise ValueError("plugin inventory contains an invalid name")
        if item["name"] in rows:
            raise ValueError(f"plugin inventory repeats {item['name']!r}")
        rows[item["name"]] = item
    return rows


def installed_status(stdout: str, baseline: dict[str, dict], expected: str | None) -> None:
    inventory = plugin_inventory(stdout)
    target = inventory.pop(PLUGIN, None)
    if inventory != baseline:
        raise RuntimeError("unrelated plugin inventory changed from the preinstall baseline")
    if expected is None:
        if target is not None:
            raise RuntimeError(f"{PLUGIN} is still present after removal")
    elif target is None or target.get("status") != expected:
        raise RuntimeError(f"{PLUGIN} did not reach {expected!r}: {target!r}")


def file_inventory(root: Path) -> dict[str, tuple[int, str]]:
    return {item.relative_to(root).as_posix(): (item.stat().st_mode, hashlib.sha256(item.read_bytes()).hexdigest())
            for item in root.rglob("*") if item.is_file()}


def runtime_parts(hermes: str, env: dict[str, str]) -> tuple[str, str]:
    command = json.loads(run([hermes, "--print-runtime-command"], env))
    if not isinstance(command, list) or not command or not isinstance(command[0], str):
        raise RuntimeError("unexpected Hermes runtime command")
    launcher = next((part for part in command if isinstance(part, str) and "sys.path.insert(0," in part), "")
    match = re.search(r"sys\.path\.insert\(0, '([^']+)'\)", launcher)
    if not match:
        raise RuntimeError("cannot locate Hermes checkout in its launcher")
    return command[0], match.group(1)


def verify_active_skill(hermes: str, skill: Path, env: dict[str, str], expected: bool,
                        offline: list[str]) -> None:
    executable, checkout = runtime_parts(hermes, env)
    code = f"""
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0, {checkout!r})
import hermes_bootstrap
from hermes_cli.plugins import get_plugin_manager
from tools.skills_tool import skills_list, skill_view
name = {f'{PLUGIN}:{PLUGIN}'!r}
listing = json.loads(skills_list())
view = json.loads(skill_view(name))
origin = get_plugin_manager().find_plugin_skill(name)
print(json.dumps({{
    'listed': sum(item['name'] == name for item in listing['skills']),
    'readable': view.get('success') is True,
    'origin': str(Path(origin).resolve()) if origin else None,
    'digest': hashlib.sha256(Path(origin).read_bytes()).hexdigest() if origin else None,
}}))
"""
    actual = json.loads(run([*offline, executable, "-I", "-c", code], env))
    want = {"listed": int(expected), "readable": expected, "origin": None, "digest": None}
    if expected:
        path = skill / "SKILL.md"
        want.update(origin=str(path.resolve()), digest=hashlib.sha256(path.read_bytes()).hexdigest())
    if actual != want:
        raise RuntimeError(f"active skill discovery mismatch: {actual!r}")


def verify_installed_loader(hermes: str, plugin_root: Path, data_root: Path, env: dict[str, str],
                            offline: list[str]) -> None:
    executable, checkout = runtime_parts(hermes, env)
    code = f"""
import json
import sys
from pathlib import Path
sys.path.insert(0, {checkout!r})
import hermes_bootstrap
from hermes_cli.agent_plugins import load_agent_plugin
package = load_agent_plugin(Path({str(plugin_root)!r}), Path({str(data_root)!r}))
print(json.dumps({{
    'skills': [{{'name': skill.name, 'metadata': skill.frontmatter.get('metadata')}} for skill in package.skills],
    'diagnostics': [{{'scope': diagnostic.scope, 'message': diagnostic.message}} for diagnostic in package.diagnostics],
}}))
"""
    result = json.loads(run([*offline, executable, "-I", "-c", code], env))
    skills = result.get("skills")
    if result.get("diagnostics") or not isinstance(skills, list) or len(skills) != 1 or skills[0].get("name") != PLUGIN:
        raise RuntimeError(f"unexpected installed skill or diagnostics: {result!r}")
    metadata = skills[0].get("metadata")
    if not isinstance(metadata, dict) or "hermes" in metadata or not all(
        isinstance(key, str) and isinstance(value, str) for key, value in metadata.items()
    ):
        raise RuntimeError("installed skill metadata is not a flat string map")
    print("Installed loader evidence: skills_loaded == 1; skill == career-copilot; diagnostics == 0")


def verify_skill_files(installed: Path, env: dict[str, str]) -> int:
    # The file:// installer reads HEAD, not the working tree. Do not let an
    # uncommitted change be silently tested against the old artifact.
    prefix = f"skills/{PLUGIN}/"
    tracked = run(["git", "-C", str(ROOT), "ls-tree", "-r", "--name-only", "-z", "HEAD", "--", prefix], env)
    source = file_inventory(ROOT / prefix)
    expected = {p: (source[p][0] & 0o111, source[p][1]) for name in tracked.split("\0") if name
                for p in (name.removeprefix(prefix),)}
    actual = {p: (m & 0o111, h) for p, (m, h) in file_inventory(installed).items()}
    if not expected or actual != expected:
        raise RuntimeError("installed skill does not match source paths, contents and executable bits")
    return len(actual)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hermes", default="hermes", help="Hermes executable or isolated runtime launcher")
    parser.add_argument("--uv-cache-seed", type=Path, help="copy an existing package cache into the disposable home")
    parser.add_argument("--offline-runner", help="optional executable wrapping loader, discovery, and demo processes")
    args = parser.parse_args()
    hermes = shutil.which(args.hermes)
    if not hermes:
        print("BLOCKED: hermes command not found", file=sys.stderr)
        return 2
    offline = [str(Path(args.offline_runner).resolve(strict=True))] if args.offline_runner else []

    with tempfile.TemporaryDirectory(prefix="career-copilot-hermes-") as temporary:
        root = Path(temporary)
        home = root / "home"
        home.mkdir()
        workspace = root / "private-workspace"
        workspace.mkdir()
        (workspace / "synthetic-private-workspace.txt").write_text("synthetic only\n", encoding="utf-8")
        env = {key: os.environ[key] for key in ("PATH", "LANG", "LC_ALL", "SYSTEMROOT", "TMPDIR") if key in os.environ}
        env.update(HOME=str(home), HERMES_HOME=str(home / ".hermes"), PIP_NO_INDEX="1", UV_OFFLINE="1",
                   HERMES_DISABLE_LAZY_INSTALLS="1", GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0",
                   GIT_ALLOW_PROTOCOL="file", PYTHONDONTWRITEBYTECODE="1")
        listing = [hermes, "plugins", "list", "--user", "--json"]
        plugin_dir = home / ".hermes" / "plugins" / PLUGIN
        try:
            if args.uv_cache_seed is not None:
                shutil.copytree(args.uv_cache_seed.resolve(strict=True), home / ".hermes/cache/uv", symlinks=True)
            baseline = plugin_inventory(run(listing, env))
            if PLUGIN in baseline or plugin_dir.exists():
                raise RuntimeError("target plugin already exists in the disposable baseline")
            run([hermes, "plugins", "install", ROOT.as_uri(), "--no-enable"], env)
            installed_status(run(listing, env), baseline, "not enabled")
            rev = run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], env).strip()
            metadata = plugin_dir.parent / ".install-metadata.json"
            if not metadata.is_file() or json.loads(metadata.read_text())[PLUGIN]["revision"] != rev:
                raise RuntimeError("installer provenance does not point to the reviewed revision")
            skill = plugin_dir / "skills" / PLUGIN
            verify_active_skill(hermes, skill, env, expected=False, offline=offline)
            print(f"Installed skill inventory: {verify_skill_files(skill, env)} files")
            verify_installed_loader(hermes, plugin_dir, root / "plugin-data", env, offline)
            run([hermes, "plugins", "doctor", str(plugin_dir), "--ci"], env)
            print("Installed bundle passed plugins doctor --ci")
            before_activation = file_inventory(workspace)
            try:
                run([hermes, "plugins", "enable", PLUGIN, "--no-allow-tool-override"], env)
            except RuntimeError:
                installed_status(run(listing, env), baseline, "not enabled")
                if file_inventory(workspace) != before_activation:
                    raise RuntimeError("failed activation modified the external private workspace")
                print("Activation failed closed: plugin remains not enabled; unrelated inventory and workspace unchanged.")
                raise
            installed_status(run(listing, env), baseline, "enabled")
            verify_active_skill(hermes, skill, env, expected=True, offline=offline)
            print("Session discovery and readback passed for the exact enabled skill")
            demo = workspace / "demo"
            run([*offline, sys.executable, str(skill / "scripts" / "run_synthetic_demo.py"), "--output-dir", str(demo)], env)
            result = json.loads((demo / "demo-result.json").read_text(encoding="utf-8"))
            if result.get("external_actions") != 0 or result.get("synthetic_acquisition", {}).get("network_executed") is not False:
                raise RuntimeError("installed synthetic operation did not preserve the no-action/no-network contract")
            print("Installed bundle completed its offline synthetic operation")
            before = file_inventory(workspace)
            run([hermes, "plugins", "disable", PLUGIN], env)
            installed_status(run(listing, env), baseline, "disabled")
            verify_active_skill(hermes, skill, env, expected=False, offline=offline)
            run([hermes, "plugins", "remove", PLUGIN], env)
            installed_status(run(listing, env), baseline, None)
            verify_active_skill(hermes, skill, env, expected=False, offline=offline)
            if plugin_dir.exists() or (metadata.is_file() and PLUGIN in json.loads(metadata.read_text())):
                raise RuntimeError("remove left plugin files or installer provenance")
            if file_inventory(workspace) != before:
                raise RuntimeError("remove modified the external private workspace")
        except (OSError, RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
            print(f"FAILED: {exc}", file=sys.stderr)
            return 1

        print("Hermes lifecycle passed: install -> loader -> doctor -> enable -> discovery -> synthetic operation -> disable -> remove")
        print(f"Evidence: local file:// source; disposable HOME and HERMES_HOME; {len(baseline)} unrelated inventory entries unchanged; synthetic workspace preserved.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
