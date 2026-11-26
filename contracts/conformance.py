"""Offline validators and extension points for host portability conformance."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


CLASSIFICATIONS = frozenset(
    {
        "executable_verified",
        "package_compatible_pending",
        "native_adapter_required",
        "guide_only",
        "not_prioritized",
    }
)
EXECUTABLE_EVIDENCE = frozenset(
    {
        "private_workspace_outside_git",
        "draft_only_default",
        "exact_human_authorization",
        "no_private_distribution_data",
        "no_implicit_first_use",
        "removal_preserves_workspace",
    }
)
LIFECYCLE_STEPS = ("install", "discover", "synthetic_operation", "remove")
REQUIRED_HOST_IDS = frozenset(
    {
        "hermes-agent",
        "claude-code",
        "openclaw",
        "chatgpt",
        "cursor",
        "codex-chatgpt-plugins",
        "github-copilot",
        "google-antigravity",
        "gemini-cli",
        "grok-cli",
        "cline",
        "roo-code",
        "muse-code",
        "opencode",
    }
)


def validate_matrix(matrix: dict[str, Any], expected_host_ids: set[str]) -> list[str]:
    """Return structural contract errors without contacting a host or network."""
    errors: list[str] = []
    if matrix.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if set(matrix.get("support_taxonomy", [])) != CLASSIFICATIONS:
        errors.append("support_taxonomy must enumerate the contract classifications")

    hosts = matrix.get("hosts")
    if not isinstance(hosts, list):
        return errors + ["hosts must be a list"]

    ids = [host.get("id") for host in hosts if isinstance(host, dict)]
    if len(ids) != len(set(ids)):
        errors.append("host ids must be unique")
    if set(ids) != expected_host_ids:
        errors.append("hosts must enumerate the expected host ids")

    required = {
        "id",
        "name",
        "classification",
        "distribution",
        "support_model",
        "local_requirements",
        "known_limits",
        "conformance",
    }
    for host in hosts:
        if not isinstance(host, dict):
            errors.append("each host must be an object")
            continue
        host_id = host.get("id", "<unknown>")
        missing = required.difference(host)
        if missing:
            errors.append(f"{host_id}: missing fields: {', '.join(sorted(missing))}")
            continue
        if host["classification"] not in CLASSIFICATIONS:
            errors.append(f"{host_id}: invalid classification")
        if not isinstance(host["distribution"], dict) or not isinstance(
            host["distribution"].get("official_source_urls"), list
        ):
            errors.append(f"{host_id}: distribution must include official_source_urls")
        conformance = host["conformance"]
        if not isinstance(conformance, dict) or not isinstance(conformance.get("evidence"), dict):
            errors.append(f"{host_id}: conformance must include an evidence object")
            continue
        if host["classification"] == "executable_verified":
            missing_evidence = sorted(
                key for key in EXECUTABLE_EVIDENCE if not conformance["evidence"].get(key)
            )
            if missing_evidence:
                errors.append(
                    f"{host_id}: executable_verified requires evidence for: "
                    f"{', '.join(missing_evidence)}"
                )
            if conformance.get("lifecycle_status") != "passed":
                errors.append(f"{host_id}: executable_verified requires lifecycle_status passed")
            lifecycle = conformance.get("lifecycle")
            if not isinstance(lifecycle, dict) or any(
                not lifecycle.get(step) for step in LIFECYCLE_STEPS
            ):
                errors.append(f"{host_id}: executable_verified requires lifecycle evidence")
    return errors


def run_lifecycle_check(operations: dict[str, Callable[[], None]]) -> list[str]:
    """Run an adapter-provided local lifecycle sequence and return completed steps.

    Future adapters pass real local install/discover/operation/remove callables here.
    This shared helper neither installs a host nor treats an absent adapter as tested.
    """
    missing = [step for step in LIFECYCLE_STEPS if step not in operations]
    if missing:
        raise ValueError(f"missing lifecycle operations: {', '.join(missing)}")
    completed: list[str] = []
    for step in LIFECYCLE_STEPS:
        operations[step]()
        completed.append(step)
    return completed
