#!/usr/bin/env python3
"""Build a local Codex plugin marketplace from the canonical portable core."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills" / "career-copilot"
PLUGIN_NAME = "career-copilot"
MARKETPLACE_NAME = "career-copilot-local"
PORTABLE_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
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
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    version = manifest.get("version")
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("plugin.json must declare a semantic version")
    return version


def source_revision() -> str:
    completed = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True
    )
    if completed.returncode:
        return "unavailable"
    revision = completed.stdout.strip()
    return revision if re.fullmatch(r"[0-9a-f]{40}", revision) else "unavailable"


def source_files(source: Path) -> list[Path]:
    """Return regular canonical files, refusing links and private/runtime state."""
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
            if candidate.is_symlink():
                raise ValueError(f"refusing symbolic-link source file: {candidate}")
            if not candidate.is_file():
                raise ValueError(f"refusing non-regular source file: {candidate}")
            files.append(candidate)
    return sorted(files, key=lambda path: path.relative_to(source).as_posix())


def verify_equivalent(source: Path, copied: Path) -> None:
    source_map = {path.relative_to(source): sha256(path) for path in source_files(source)}
    copied_map = {path.relative_to(copied): sha256(path) for path in source_files(copied)}
    if source_map != copied_map:
        raise ValueError("generated Codex skill tree does not match the canonical core")


def build(output: Path) -> Path:
    """Build a new local marketplace outside the checkout and return its root."""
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

        license_source = ROOT / "LICENSE"
        if license_source.read_text(encoding="utf-8").splitlines()[0] != "Apache License":
            raise ValueError("root LICENSE must be Apache-2.0 text")
        shutil.copy2(license_source, output / "LICENSE", follow_symlinks=False)

        plugin_manifest = {
            "$schema": PORTABLE_SCHEMA,
            "name": PLUGIN_NAME,
            "version": release_version(),
            "description": "Private, reviewable job-search skill with draft-only defaults.",
            "license": "Apache-2.0",
        }
        if FORBIDDEN_MANIFEST_KEYS.intersection(plugin_manifest):
            raise ValueError("Codex manifest declares prohibited capabilities")
        (plugin_root / "plugin.json").parent.mkdir(parents=True, exist_ok=True)
        (plugin_root / "plugin.json").write_text(
            json.dumps(plugin_manifest, indent=2) + "\n", encoding="utf-8"
        )

        marketplace = {
            "name": MARKETPLACE_NAME,
            "interface": {"displayName": "Career Copilot Local"},
            "plugins": [
                {
                    "name": PLUGIN_NAME,
                    "source": {"source": "local", "path": "./plugins/career-copilot"},
                    "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                    "category": "Productivity",
                    "interface": {"displayName": "Career Copilot"},
                }
            ],
        }
        source = marketplace["plugins"][0]["source"]["path"]
        if ".." in Path(source).parts or not source.startswith("./"):
            raise ValueError("marketplace plugin source must be local, relative and contain no '..'")
        marketplace_path = output / ".agents" / "plugins" / "marketplace.json"
        marketplace_path.parent.mkdir(parents=True, exist_ok=True)
        marketplace_path.write_text(json.dumps(marketplace, indent=2) + "\n", encoding="utf-8")

        provenance = {
            "source_repository": "https://github.com/ricardo588/career-copilot",
            "source_revision": source_revision(),
            "source_version": release_version(),
            "artifact": "local Codex marketplace",
            "license": "Apache-2.0",
            "core_file_count": len(source_files(CORE)),
        }
        (output / "SOURCE.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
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
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Codex marketplace built and hash-verified: {generated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
