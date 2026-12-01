#!/usr/bin/env python3
"""Build a local, self-contained Claude Code marketplace from the portable core."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills" / "career-copilot"
PLUGIN_NAME = "career-copilot"
FORBIDDEN_PARTS = frozenset({".git", ".env", "auth.json", "memories", "sessions", "state.db", "local"})
SKIPPED_DIRECTORIES = frozenset({"__pycache__", ".pytest_cache"})
FORBIDDEN_MANIFEST_KEYS = frozenset(
    {"capabilities", "config_schema", "requires_env", "telemetry", "tools", "hooks", "middleware", "mcp", "lifecycle", "cron"}
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(64 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def release_version() -> str:
    """Read the portable package version so generated artifacts retain provenance."""
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    version = manifest.get("version")
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("plugin.json must declare a semantic version")
    return version


def source_files(source: Path) -> list[Path]:
    """Return regular core files, refusing links and runtime/private state."""
    if not source.is_dir():
        raise ValueError(f"core directory is missing: {source}")
    files: list[Path] = []
    for current, dirs, names in os.walk(source, followlinks=False):
        current_path = Path(current)
        retained_dirs: list[str] = []
        for name in dirs:
            candidate = current_path / name
            if name in SKIPPED_DIRECTORIES:
                continue
            if name in FORBIDDEN_PARTS:
                raise ValueError(f"refusing forbidden source directory: {candidate}")
            if candidate.is_symlink():
                raise ValueError(f"refusing symbolic-link directory: {candidate}")
            retained_dirs.append(name)
        dirs[:] = retained_dirs
        for name in names:
            candidate = current_path / name
            if name in FORBIDDEN_PARTS:
                raise ValueError(f"refusing forbidden source file: {candidate}")
            if candidate.is_symlink() or not candidate.is_file():
                raise ValueError(f"refusing non-regular source file: {candidate}")
            files.append(candidate)
    return sorted(files, key=lambda path: path.relative_to(source).as_posix())


def verify_equivalent(source: Path, copied: Path) -> None:
    source_map = {path.relative_to(source): sha256(path) for path in source_files(source)}
    copied_map = {path.relative_to(copied): sha256(path) for path in source_files(copied)}
    if source_map != copied_map:
        raise ValueError("generated Claude skill tree does not match the canonical core")


def build(output: Path) -> Path:
    output = output.resolve()
    if output == ROOT or ROOT in output.parents:
        raise ValueError("output must be outside the repository")
    if output.exists():
        raise ValueError(f"output already exists: {output}")

    plugin_root = output / "plugins" / PLUGIN_NAME
    copied_core = plugin_root / "skills" / PLUGIN_NAME
    output.mkdir(parents=True)
    try:
        for source in source_files(CORE):
            destination = copied_core / source.relative_to(CORE)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination, follow_symlinks=False)
            if sha256(source) != sha256(destination):
                raise ValueError(f"hash mismatch after copy: {source.relative_to(CORE)}")
            destination.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)

        plugin_manifest = {
            "name": PLUGIN_NAME,
            "version": release_version(),
            "description": "Private, reviewable job-search skill with draft-only defaults.",
            "author": {"name": "Career Copilot contributors"},
        }
        if FORBIDDEN_MANIFEST_KEYS.intersection(plugin_manifest):
            raise ValueError("plugin manifest declares prohibited capabilities")
        manifest_path = plugin_root / ".claude-plugin" / "plugin.json"
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(plugin_manifest, indent=2) + "\n", encoding="utf-8")

        marketplace = {
            "name": "career-copilot-local",
            "description": "Local, reviewable Career Copilot skill-only plugin package.",
            "owner": {"name": "Career Copilot contributors"},
            "plugins": [
                {
                    "name": PLUGIN_NAME,
                    "source": "./plugins/career-copilot",
                    "description": plugin_manifest["description"],
                }
            ],
        }
        source = marketplace["plugins"][0]["source"]
        if ".." in Path(source).parts or not source.startswith("./"):
            raise ValueError("marketplace plugin source must be a local relative path without '..'")
        marketplace_path = output / ".claude-plugin" / "marketplace.json"
        marketplace_path.parent.mkdir(parents=True, exist_ok=True)
        marketplace_path.write_text(json.dumps(marketplace, indent=2) + "\n", encoding="utf-8")
        verify_equivalent(CORE, copied_core)
    except Exception:
        shutil.rmtree(output, ignore_errors=True)
        raise
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="new directory outside this repository")
    args = parser.parse_args()
    try:
        generated = build(args.output)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Claude marketplace built and hash-verified: {generated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
