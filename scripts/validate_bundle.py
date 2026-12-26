#!/usr/bin/env python3
"""Validate the Career Copilot distribution before commit or release."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "plugin.json",
    "distribution.yaml",
    "SOUL.md",
    "config.yaml",
    ".gitignore",
    "README.md",
    "README.es.md",
    "assets/career-copilot-wordmark.png",
    "QUICKSTART_NONTECH.md",
    "QUICKSTART_NONTECH.es.md",
    "skills/career-copilot/SKILL.md",
    "skills/career-copilot/references/onboarding.md",
    "skills/career-copilot/references/role-exploration.md",
    "skills/career-copilot/references/practice-evidence.md",
    "skills/career-copilot/scripts/practice_evidence.py",
    "skills/career-copilot/examples/synthetic/practice-evidence.json",
    "skills/career-copilot/references/confirmed-events.md",
    "skills/career-copilot/scripts/confirmed_events.py",
    "skills/career-copilot/examples/synthetic/confirmed-events.json",
    "skills/career-copilot/references/conversion-report.md",
    "skills/career-copilot/scripts/conversion_report.py",
    "skills/career-copilot/examples/synthetic/conversion-report.json",
    "skills/career-copilot/references/gmail-inbox-pilot.md",
    "skills/career-copilot/scripts/gmail_inbox_pilot.py",
    "skills/career-copilot/examples/synthetic/gmail-inbox-pilot.json",
    "skills/career-copilot/references/factual-close.md",
    "skills/career-copilot/scripts/factual_close.py",
    "skills/career-copilot/examples/synthetic/factual-close-entry.json",
    "skills/career-copilot/references/workflow.md",
    "skills/career-copilot/references/acquisition-and-actions.md",
    "skills/career-copilot/references/acquisition-and-actions.es.md",
    "skills/career-copilot/references/evaluation.md",
    "skills/career-copilot/references/encrypted-backups.md",
    "skills/career-copilot/references/requirement-matrix-and-cv-review.md",
    "skills/career-copilot/scripts/cv_format.py",
    "skills/career-copilot/scripts/cv_export.py",
    "skills/career-copilot/references/base-cv-docx-export.md",
    "skills/career-copilot/references/tracker-schema.md",
    "skills/career-copilot/references/google-sheets-tracker-backend.md",
    "skills/career-copilot/references/assessment-prep.md",
    "skills/career-copilot/references/privacy-and-actions.md",
    "skills/career-copilot/references/hunter-process-review.md",
    "skills/career-copilot/references/provider-selection.md",

    "skills/career-copilot/references/guided-story-capture.md",
    "skills/career-copilot/references/guided-interview-intake.md",
    "skills/career-copilot/references/linkedin-human-path-import.md",
    "skills/career-copilot/references/adapters.md",
    "skills/career-copilot/references/demo.md",
    "skills/career-copilot/references/offers-and-negotiation.md",
    "docs/WORKFLOWS.md",
    "docs/es/WORKFLOWS.md",
    "skills/career-copilot/references/ally-introductions.md",
    "skills/career-copilot/references/debrief-star.md",
    "skills/career-copilot/references/gmail-inbox.md",
    "skills/career-copilot/scripts/ally_introductions.py",
    "skills/career-copilot/scripts/debrief_star.py",
    "skills/career-copilot/scripts/gmail_inbox.py",
    "skills/career-copilot/scripts/offer_decision.py",
    "skills/career-copilot/examples/synthetic/ally-introduction.json",
    "skills/career-copilot/examples/synthetic/offer-decision.json",
    "skills/career-copilot/templates/candidate-profile.template.yaml",
    "skills/career-copilot/templates/base-cv.en.md",
    "skills/career-copilot/templates/base-cv.es.md",
    "skills/career-copilot/templates/rules.template.yaml",
    "skills/career-copilot/templates/tracker.template.csv",
    "skills/career-copilot/templates/tracker-backend.template.yaml",
    "skills/career-copilot/templates/hunter-process-mapping.template.yaml",
    "skills/career-copilot/scripts/bootstrap_workspace.py",
    "skills/career-copilot/scripts/workspace_backup.py",
    "skills/career-copilot/scripts/onboarding.py",
    "skills/career-copilot/scripts/onboarding_sources.py",
    "skills/career-copilot/references/onboarding-radar-sources.md",
    "skills/career-copilot/scripts/readiness.py",
    "skills/career-copilot/scripts/initial_plan.py",
    "skills/career-copilot/scripts/role_flow.py",
    "skills/career-copilot/scripts/interview_rehearsal.py",
    "skills/career-copilot/references/interview-rehearsal-prototype.md",
    "skills/career-copilot/scripts/vacancy_discovery.py",
    "skills/career-copilot/scripts/radar_tracker.py",
    "skills/career-copilot/scripts/radar_search.py",
    "skills/career-copilot/scripts/radar_schedule.py",
    "skills/career-copilot/references/radar-tracker.md",
    "skills/career-copilot/references/radar-search.md",
    "skills/career-copilot/examples/synthetic/radar-search-config.json",
    "skills/career-copilot/references/radar-schedule.md",
    "skills/career-copilot/examples/synthetic/radar-schedule-config.json",
    "skills/career-copilot/examples/synthetic/radar-potential.json",
    "skills/career-copilot/examples/synthetic/radar-verified.json",
    "skills/career-copilot/scripts/vacancy_acquisition.py",
    "skills/career-copilot/scripts/pipeline.py",
    "skills/career-copilot/scripts/tracker_reconciliation.py",
    "skills/career-copilot/scripts/run_synthetic_demo.py",
    "skills/career-copilot/scripts/adapters.py",
    "skills/career-copilot/scripts/requirement_matrix.py",
    "skills/career-copilot/scripts/cv_review.py",
    "skills/career-copilot/scripts/privacy_scan.py",
    "skills/career-copilot/scripts/hunter_process_review.py",
    "skills/career-copilot/scripts/provider_selection.py",

    "skills/career-copilot/scripts/story_capture.py",
    "skills/career-copilot/scripts/interview_intake.py",
    "skills/career-copilot/scripts/linkedin_human_path_import.py",
    "skills/career-copilot/scripts/linkedin_headline_review.py",
    "skills/career-copilot/scripts/linkedin_profile_review.py",
    "skills/career-copilot/references/linkedin-profile-review.md",
    "skills/career-copilot/references/linkedin-headline-review-prototype.md",
    "skills/career-copilot/examples/synthetic/linkedin-headline.es.json",
    "skills/career-copilot/examples/synthetic/linkedin-headline.en.json",
    "skills/career-copilot/examples/synthetic/assessment-prep.json",
    "skills/career-copilot/examples/synthetic/profile.json",
    "skills/career-copilot/examples/synthetic/rules.json",
    "skills/career-copilot/examples/synthetic/vacancy.json",
    "skills/career-copilot/examples/synthetic/hunter-process-snapshot.json",
    "skills/career-copilot/examples/synthetic/hunter-process-mapping.yaml",
    "skills/career-copilot/examples/synthetic/hunter-process-context.json",

    "skills/career-copilot/examples/synthetic/story-capture.json",
    "skills/career-copilot/examples/synthetic/interview-intake.json",
    "skills/career-copilot/examples/synthetic/linkedin-connections.csv",
    "skills/career-copilot/examples/synthetic/linkedin-vacancy.json",
    "docs/INSTALL.md",
    "docs/es/INSTALL.md",
    "docs/HERMES.md",
    "docs/es/HERMES.md",
    "docs/PLUGIN_MARKETPLACE.md",
    "docs/es/PLUGIN_MARKETPLACE.md",
    "catalog-submission/README.md",
    "docs/QUICKSTART.md",
    "docs/es/QUICKSTART.md",
    "docs/DEMO.md",
    "docs/es/DEMO.md",
    "docs/ADAPTERS.md",
    "docs/es/ADAPTERS.md",
    "docs/PRIVACY.md",
    "docs/es/PRIVACY.md",
    "docs/TROUBLESHOOTING.md",
    "docs/es/TROUBLESHOOTING.md",
    "docs/ROADMAP-0.7.md",
    "docs/es/ROADMAP-0.7.md",
    "docs/ROADMAP-0.9.1.md",
    "docs/es/ROADMAP-0.9.1.md",
    "docs/ROADMAP-0.10.0.md",
    "docs/es/ROADMAP-0.10.0.md",
    "docs/ROADMAP-0.10.1.md",
    "docs/es/ROADMAP-0.10.1.md",
    "docs/ROADMAP-0.11.0.md",
    "docs/es/ROADMAP-0.11.0.md",
    "docs/ROADMAP-0.12.0.md",
    "docs/es/ROADMAP-0.12.0.md",
    "docs/ROADMAP-0.13.0.md",
    "docs/es/ROADMAP-0.13.0.md",
    "docs/ROADMAP-0.14.0.md",
    "docs/es/ROADMAP-0.14.0.md",
    "docs/AGENT-HOSTS.md",
    "docs/es/AGENT-HOSTS.md",
    "docs/CLAUDE_CODE.md",
    "docs/es/CLAUDE_CODE.md",
    "docs/CODEX.md",
    "docs/es/CODEX.md",
    "docs/ROADMAP-0.19.2.md",
    "docs/es/ROADMAP-0.19.2.md",
    "docs/ROADMAP-0.20.0.md",
    "docs/es/ROADMAP-0.20.0.md",
    "docs/ROADMAP-0.21.0.md",
    "docs/es/ROADMAP-0.21.0.md",
    "docs/ROADMAP-0.22.0.md",
    "docs/es/ROADMAP-0.22.0.md",
    "docs/ROADMAP-0.23.0.md",
    "docs/es/ROADMAP-0.23.0.md",
    "docs/ROADMAP-0.24.0.md",
    "docs/es/ROADMAP-0.24.0.md",
    "docs/ROADMAP-0.25.0.md",
    "docs/es/ROADMAP-0.25.0.md",
    "docs/ROADMAP-1.0.0.md",
    "docs/es/ROADMAP-1.0.0.md",
    "docs/OPENCLAW.md",
    "docs/es/OPENCLAW.md",
    "contracts/host-capabilities.json",
    "contracts/conformance.py",
    "contracts/host-contract.md",
    "contracts/host-contract.es.md",
    "scripts/build_claude_marketplace.py",
    "scripts/claude_lifecycle.py",
    "scripts/build_codex_marketplace.py",
    "scripts/codex_lifecycle.py",
    "scripts/hermes_lifecycle.py",
    "scripts/openclaw_lifecycle.py",
    "tests/test_hermes_loader.py",
    ".claude/skills/career-copilot/SKILL.md",
    ".openclaw/skills/career-copilot/SKILL.md",
    "agent-adapters/chatgpt/INSTRUCTIONS.md",
    "cron/README.md",
    "cron/README.es.md",
]
FORBIDDEN = [".env", "auth.json", "memories", "sessions", "state.db", "local"]
FORBIDDEN_PORTABLE_FILES = ["mcp.json", "plugin.yaml", "__init__.py"]
PORTABLE_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
PORTABLE_FORBIDDEN_KEYS = {
    "capabilities",
    "config_schema",
    "requires_env",
    "telemetry",
    "tools",
    "hooks",
    "middleware",
    "mcp",
    "lifecycle",
    "cron",
}

DOC_LINK_PAIRS = [
    ("README.md", "README.es.md", "README.es.md"),
    ("QUICKSTART_NONTECH.md", "QUICKSTART_NONTECH.es.md", "QUICKSTART_NONTECH.es.md"),
    ("docs/INSTALL.md", "docs/es/INSTALL.md", "es/INSTALL.md"),
    ("docs/HERMES.md", "docs/es/HERMES.md", "es/HERMES.md"),
    ("docs/QUICKSTART.md", "docs/es/QUICKSTART.md", "es/QUICKSTART.md"),
    ("docs/DEMO.md", "docs/es/DEMO.md", "es/DEMO.md"),
    ("docs/ADAPTERS.md", "docs/es/ADAPTERS.md", "es/ADAPTERS.md"),
    ("docs/PRIVACY.md", "docs/es/PRIVACY.md", "es/PRIVACY.md"),
    ("docs/PLUGIN_MARKETPLACE.md", "docs/es/PLUGIN_MARKETPLACE.md", "es/PLUGIN_MARKETPLACE.md"),
    ("docs/TROUBLESHOOTING.md", "docs/es/TROUBLESHOOTING.md", "es/TROUBLESHOOTING.md"),
    ("docs/AGENT-HOSTS.md", "docs/es/AGENT-HOSTS.md", "es/AGENT-HOSTS.md"),
    ("docs/CLAUDE_CODE.md", "docs/es/CLAUDE_CODE.md", "es/CLAUDE_CODE.md"),
    ("docs/CODEX.md", "docs/es/CODEX.md", "es/CODEX.md"),
    ("docs/ROADMAP-0.19.2.md", "docs/es/ROADMAP-0.19.2.md", "es/ROADMAP-0.19.2.md"),
    ("docs/ROADMAP-0.20.0.md", "docs/es/ROADMAP-0.20.0.md", "es/ROADMAP-0.20.0.md"),
    ("docs/ROADMAP-0.21.0.md", "docs/es/ROADMAP-0.21.0.md", "es/ROADMAP-0.21.0.md"),
    ("docs/ROADMAP-0.22.0.md", "docs/es/ROADMAP-0.22.0.md", "es/ROADMAP-0.22.0.md"),
    ("docs/ROADMAP-0.23.0.md", "docs/es/ROADMAP-0.23.0.md", "es/ROADMAP-0.23.0.md"),
    ("docs/ROADMAP-0.24.0.md", "docs/es/ROADMAP-0.24.0.md", "es/ROADMAP-0.24.0.md"),
    ("docs/ROADMAP-0.25.0.md", "docs/es/ROADMAP-0.25.0.md", "es/ROADMAP-0.25.0.md"),
    ("docs/ROADMAP-1.0.0.md", "docs/es/ROADMAP-1.0.0.md", "es/ROADMAP-1.0.0.md"),
    ("docs/OPENCLAW.md", "docs/es/OPENCLAW.md", "es/OPENCLAW.md"),
    ("docs/ROADMAP-0.7.md", "docs/es/ROADMAP-0.7.md", "es/ROADMAP-0.7.md"),
    ("docs/ROADMAP-0.9.1.md", "docs/es/ROADMAP-0.9.1.md", "es/ROADMAP-0.9.1.md"),
    ("docs/ROADMAP-0.10.0.md", "docs/es/ROADMAP-0.10.0.md", "es/ROADMAP-0.10.0.md"),
    ("docs/ROADMAP-0.10.1.md", "docs/es/ROADMAP-0.10.1.md", "es/ROADMAP-0.10.1.md"),
    ("docs/ROADMAP-0.11.0.md", "docs/es/ROADMAP-0.11.0.md", "es/ROADMAP-0.11.0.md"),
    ("docs/ROADMAP-0.13.0.md", "docs/es/ROADMAP-0.13.0.md", "es/ROADMAP-0.13.0.md"),
    ("docs/ROADMAP-0.14.0.md", "docs/es/ROADMAP-0.14.0.md", "es/ROADMAP-0.14.0.md"),
    ("docs/ROADMAP-0.16.0.md", "docs/es/ROADMAP-0.16.0.md", "es/ROADMAP-0.16.0.md"),
    ("docs/ROADMAP-0.17.0.md", "docs/es/ROADMAP-0.17.0.md", "es/ROADMAP-0.17.0.md"),
    ("cron/README.md", "cron/README.es.md", "README.es.md"),
]

CONTRACT_DOC_LINK_PAIRS = [
    ("contracts/host-contract.md", "contracts/host-contract.es.md", "host-contract.es.md", "host-contract.md"),
]


def load_privacy_module():
    module_path = ROOT / "skills/career-copilot/scripts/privacy_scan.py"
    spec = importlib.util.spec_from_file_location("career_privacy_scan", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load privacy scanner")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_host_conformance_module():
    module_path = ROOT / "contracts/conformance.py"
    spec = importlib.util.spec_from_file_location("host_conformance", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load host conformance module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def validate_frontmatter(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        return [f"missing YAML frontmatter: {path}"]
    frontmatter = text.split("---", 2)[1]
    for field in ("name", "description", "version"):
        if not re.search(rf"(?m)^{field}:\s*\S", frontmatter):
            errors.append(f"missing {field} in {path}")
    match = re.search(r"(?m)^description:\s*(.+)$", frontmatter)
    if match and len(match.group(1).strip().strip('"')) > 60:
        errors.append("skill description must be 60 characters or fewer")
    return errors


def main() -> int:
    errors: list[str] = []
    for relative in REQUIRED:
        if not (ROOT / relative).is_file():
            errors.append(f"missing required file: {relative}")

    for name in FORBIDDEN:
        if (ROOT / name).exists():
            errors.append(f"forbidden runtime/private path in repository: {name}")

    distribution = (ROOT / "distribution.yaml").read_text(encoding="utf-8")
    distribution_version_match = re.search(r"(?m)^version:\s*(\S+)\s*$", distribution)
    distribution_version = distribution_version_match.group(1) if distribution_version_match else None
    for key in ("name", "version", "description", "hermes_requires"):
        if not re.search(rf"(?m)^{key}:\s*\S", distribution):
            errors.append(f"distribution.yaml missing {key}")

    release_version: str | None = None
    try:
        plugin = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"plugin.json is not valid JSON: {exc}")
    else:
        if plugin.get("$schema") != PORTABLE_SCHEMA:
            errors.append("plugin.json must target Agent Plugins v1 schema")
        if plugin.get("name") != "career-copilot":
            errors.append("plugin.json name must be career-copilot")
        release_version = plugin.get("version")
        if not isinstance(release_version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", release_version):
            errors.append("plugin.json version must be a semantic version")
            release_version = None
        elif distribution_version != release_version:
            errors.append("distribution.yaml version must match plugin.json version")
        if PORTABLE_FORBIDDEN_KEYS.intersection(plugin):
            errors.append("plugin.json declares prohibited portable capabilities")

    for relative in FORBIDDEN_PORTABLE_FILES:
        if (ROOT / relative).exists():
            errors.append(f"forbidden portable runtime file in repository: {relative}")

    skill_path = ROOT / "skills/career-copilot/SKILL.md"
    errors.extend(validate_frontmatter(skill_path))
    skill_version_match = re.search(r"(?m)^version:\s*(\S+)\s*$", skill_path.read_text(encoding="utf-8"))
    skill_version = skill_version_match.group(1) if skill_version_match else None
    if release_version and skill_version != release_version:
        errors.append("skills/career-copilot/SKILL.md version must match plugin.json version")

    loader_test = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_hermes_loader.py"],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    if loader_test.returncode:
        errors.append(f"Hermes portable loader test failed: {loader_test.stdout}{loader_test.stderr}".strip())

    try:
        matrix = json.loads((ROOT / "contracts/host-capabilities.json").read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"host-capabilities.json is not valid JSON: {exc}")
    else:
        conformance = load_host_conformance_module()
        errors.extend(
            f"host capabilities: {error}"
            for error in conformance.validate_matrix(matrix, conformance.REQUIRED_HOST_IDS)
        )

    for source_rel, spanish_rel, spanish_link in DOC_LINK_PAIRS:
        source = (ROOT / source_rel).read_text(encoding="utf-8")
        spanish = (ROOT / spanish_rel).read_text(encoding="utf-8")
        if spanish_link not in source:
            errors.append(f"missing Spanish link in {source_rel}: {spanish_link}")
        if source_rel == "README.md":
            expected_back_link = "README.md"
        elif source_rel == "QUICKSTART_NONTECH.md":
            expected_back_link = "QUICKSTART_NONTECH.md"
        elif source_rel.startswith("docs/"):
            expected_back_link = source_rel.split("docs/", 1)[1]
            if not expected_back_link.startswith("README"):
                expected_back_link = f"../{expected_back_link}"
        else:
            expected_back_link = source_rel
        if source_rel == "cron/README.md":
            expected_back_link = "README.md"
        if expected_back_link not in spanish:
            errors.append(f"missing English link in {spanish_rel}: {expected_back_link}")

    for source_rel, spanish_rel, spanish_link, english_link in CONTRACT_DOC_LINK_PAIRS:
        source = (ROOT / source_rel).read_text(encoding="utf-8")
        spanish = (ROOT / spanish_rel).read_text(encoding="utf-8")
        if spanish_link not in source:
            errors.append(f"missing Spanish link in {source_rel}: {spanish_link}")
        if english_link not in spanish:
            errors.append(f"missing English link in {spanish_rel}: {english_link}")

    privacy = load_privacy_module()
    for finding in privacy.scan(ROOT):
        relative = finding.path.relative_to(ROOT)
        errors.append(f"privacy: {relative}:{finding.line}: {finding.kind}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"bundle validation failed: {len(errors)} error(s)")
        return 1

    print("bundle validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
