#!/usr/bin/env python3
"""Safely probe whether this OpenClaw CLI supports local skill lifecycle tests."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills" / "career-copilot"


def main() -> int:
    openclaw = shutil.which("openclaw")
    if not openclaw:
        print("BLOCKED: openclaw command not found", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory(prefix="career-copilot-openclaw-") as temporary:
        temp = Path(temporary)
        workspace = temp / "workspace"
        private_workspace = temp / "private-workspace"
        workspace.mkdir()
        private_workspace.mkdir()
        sentinel = private_workspace / "synthetic-private-workspace.txt"
        sentinel.write_text("synthetic only\n", encoding="utf-8")
        environment = os.environ.copy()
        environment["OPENCLAW_STATE_DIR"] = str(temp / "state")
        environment["OPENCLAW_CONFIG_PATH"] = str(temp / "config.json")
        # The current OpenClaw documentation describes local paths, but this
        # installed CLI's help only names a slug. Probe the documented relative
        # form in disposable state: parser rejection happens before any registry
        # operation, so it is safer and more conclusive than guessing a gateway.
        result = subprocess.run(
            [openclaw, "skills", "install", "./skills/career-copilot"],
            cwd=ROOT,
            env=environment,
            text=True,
            capture_output=True,
        )
        transcript = result.stdout + result.stderr
        if result.returncode != 0 and "Invalid skill slug" in transcript:
            if sentinel.read_text(encoding="utf-8") != "synthetic only\n":
                print("FAILED: temporary probe modified private workspace", file=sys.stderr)
                return 1
            if (workspace / "skills" / "career-copilot").exists():
                print("FAILED: rejected local path left an installed skill", file=sys.stderr)
                return 1
            print("BLOCKED: installed OpenClaw CLI rejects the documented local-path source as an invalid skill slug.")
            print("No ClawHub/network/login/gateway action occurred; temporary state and synthetic workspace were removed.")
            print("Captured `openclaw skills install ./skills/career-copilot`:")
            print(transcript.strip())
            return 2

        print("FAILED: expected local-path parser rejection; inspect this CLI before changing lifecycle status.", file=sys.stderr)
        print(transcript, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
