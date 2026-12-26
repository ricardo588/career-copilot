#!/usr/bin/env python3
"""Checkpointed, privacy-first onboarding for Career Copilot."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import secrets
import shutil
import stat
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

# The CLI includes a read-only diagnostic; imports must not write bytecode.
if __name__ == "__main__":
    sys.dont_write_bytecode = True

from story_bank import migrate_empty_bank, story_bank_path
from vacancy_acquisition import audit_catalog
QUESTIONS = [
    {"phase": "documents", "field": "documents.has_cv", "prompt": "Do you already have a CV?", "required": True},
    {"phase": "documents", "field": "documents.primary_cv", "prompt": "Share or select the local CV only if you accept that its extracted text is processed by your configured Hermes model provider (unless you use a local model). I will propose onboarding facts for your confirmation.", "required": False},
    {"phase": "goals", "field": "profile.target_roles", "prompt": "Which roles are you targeting?", "required": True},
    {"phase": "goals", "field": "profile.target_seniority", "prompt": "Which seniority levels are appropriate?", "required": True},
    {"phase": "goals", "field": "profile.target_industries", "prompt": "Which industries should inform the search and portal coverage suggestions? You may leave this blank.", "required": False},
    {"phase": "evidence", "field": "profile.strengths", "prompt": "Which verified strengths should drive matching?", "required": True},
    {"phase": "evidence", "field": "profile.verified_evidence", "prompt": "Which real achievements or examples support those strengths?", "required": True},
    {"phase": "direction", "field": "profile.career_direction.success_criteria", "prompt": "What success criteria should be captured as factual, interpretive or preference-based?", "required": False},
    {"phase": "direction", "field": "profile.career_direction.values", "prompt": "What values should be captured as factual, interpretive or preference-based?", "required": False},
    {"phase": "direction", "field": "profile.career_direction.non_negotiables", "prompt": "What non-negotiables should be captured as factual, interpretive or preference-based?", "required": False},
    {"phase": "direction", "field": "profile.career_direction.tolerable_tradeoffs", "prompt": "What tolerable tradeoffs should be captured as factual, interpretive or preference-based?", "required": False},
    {"phase": "direction", "field": "profile.career_direction.development_gaps", "prompt": "What development gaps should be captured as factual, interpretive or preference-based?", "required": False},
    {"phase": "direction", "field": "profile.career_direction.departure_narrative", "prompt": "Capture a concise candidate-approved factual departure narrative with separate facts, interpretations and preferences.", "required": False},
    {"phase": "constraints", "field": "constraints.countries", "prompt": "Which countries are eligible?", "required": False},
    {"phase": "constraints", "field": "constraints.locations", "prompt": "Which locations are eligible?", "required": False},
    {"phase": "constraints", "field": "constraints.work_modes", "prompt": "Which work modes are acceptable?", "required": False},
    {"phase": "constraints", "field": "constraints.employment_types", "prompt": "Which employment types are acceptable? This can refine portal coverage suggestions; you may leave it blank.", "required": False},
    {"phase": "constraints", "field": "constraints.job_eligibility.work_authorization", "prompt": "Which work authorizations or eligibility facts do you explicitly declare?", "required": False},
    {"phase": "constraints", "field": "constraints.job_eligibility.travel", "prompt": "What travel availability do you explicitly declare?", "required": False},
    {"phase": "constraints", "field": "constraints.accommodations", "prompt": "Which job-process accommodations do you explicitly request, if any?", "required": False},
    {"phase": "constraints", "field": "constraints.excluded_roles", "prompt": "Which roles must be excluded?", "required": False},
    {"phase": "preferences", "field": "search.freshness_days", "prompt": "How many days should a vacancy remain fresh?", "required": False},
    {"phase": "search_strategy", "field": "search.target_companies", "prompt": "Which companies would you like to target? You may leave this blank and add them later.", "required": False},
    {"phase": "search_strategy", "field": "search.selected_job_portals", "prompt": "Which job portals do you want to use? Review the location- and role-aware suggestions first; you can add any portal or leave this blank.", "required": False},

    {"phase": "permissions", "field": "permissions.tracker_updates", "prompt": "May the copilot update the private tracker?", "required": True},
    {"phase": "permissions", "field": "permissions.external_action_mode", "prompt": "Keep draft-only mode, or explicitly opt in to confirmation for each external action?", "required": False},
]

DEFAULT_ANSWERS: dict[str, Any] = {
    "profile": {
        "display_name": "",
        "language": "auto",
        "target_roles": [],
        "target_seniority": [],
        "target_industries": [],
        "strengths": [],
        "verified_evidence": [],
        "gaps": [],
        "career_direction": {
            "success_criteria": {"facts": [], "interpretations": [], "preferences": []},
            "values": {"facts": [], "interpretations": [], "preferences": []},
            "non_negotiables": {"facts": [], "interpretations": [], "preferences": []},
            "tolerable_tradeoffs": {"facts": [], "interpretations": [], "preferences": []},
            "development_gaps": {"facts": [], "interpretations": [], "preferences": []},
            "departure_narrative": {
                "candidate_approved": False,
                "facts": [],
                "interpretations": [],
                "preferences": [],
            },
        },
    },
    "constraints": {
        "countries": [],
        "locations": [],
        "work_modes": [],
        "employment_types": [],
        "job_eligibility": {"work_authorization": [], "travel": ""},
        "accommodations": [],
        "excluded_roles": [],
        "excluded_industries": [],
    },
    "compensation": {
        "enabled": False,
        "policies": [],
        "below_floor_terminal_status": "withdrawn",
        "below_floor_reason": "budget_below_floor",
    },
    "permissions": {
        "tracker_updates": "ask",
        "draft_messages": "allow",
        "external_action_mode": "draft_only",
        "external_action_mode_locked": False,
    },
    "documents": {"has_cv": None, "primary_cv": "", "alternate_cvs": [], "cv_import_status": "not_started"},
    "search": {
        "source_priority": [
            "official_company_sites",
            "official_ats",
            "recruiters_and_headhunters",
            "professional_networks",
            "aggregators",
        ],
        "freshness_days": 14,
        "require_current_source": True,
        "target_companies": [],
        "selected_job_portals": [],
    },
    "integrations": {
        "google_sheets": {"enabled": False, "spreadsheet_id_env": "CAREER_COPILOT_SHEET_ID", "range": "Applications!A:U"},
        "gmail": {"enabled": False, "user_id": "me"},
        "obsidian": {"enabled": False, "vault_env": "OBSIDIAN_VAULT_PATH", "folder": "CareerCopilot"},
    },
}

REQUIRED_FIELDS = [
    "documents.has_cv",
    "profile.target_roles",
    "profile.target_seniority",
    "profile.strengths",
    "profile.verified_evidence",
    "permissions.tracker_updates",
]

LIST_FIELDS = {
    "profile.target_roles", "profile.target_seniority", "profile.target_industries",
    "profile.strengths", "profile.verified_evidence", "profile.gaps",
    "constraints.countries", "constraints.locations", "constraints.work_modes",
    "constraints.employment_types", "constraints.excluded_roles", "constraints.excluded_industries",
    "constraints.job_eligibility.work_authorization", "constraints.accommodations",
    "documents.alternate_cvs", "search.source_priority", "search.target_companies", "search.selected_job_portals",
}
BOOLEAN_FIELDS = {
    "documents.has_cv",
    "compensation.enabled", "search.require_current_source",
    "permissions.external_action_mode_locked",
    "integrations.google_sheets.enabled", "integrations.gmail.enabled", "integrations.obsidian.enabled",
}
CHOICE_FIELDS = {
    "permissions.tracker_updates": {"ask", "allow", "deny"},
    "permissions.draft_messages": {"ask", "allow", "deny"},
    "permissions.external_action_mode": {"draft_only", "confirm_each_external"},
    "compensation.below_floor_terminal_status": {"withdrawn", "discarded"},
}
NUMBER_OR_NULL_FIELDS: set[str] = set()

CV_PROPOSABLE_FIELDS = {
    "profile.display_name", "profile.target_roles",
    "profile.target_seniority", "profile.target_industries", "profile.strengths",
    "profile.verified_evidence", "constraints.countries", "constraints.locations",
}
CV_DIRECT_ONLY_FIELDS = {"profile.display_name", "profile.verified_evidence"}
CV_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
CV_IMPORT_QUESTION = {
    "phase": "documents", "field": "documents.cv_import",
    "prompt": "Read the local CV, extract only supported facts and clearly labeled inferences, then stage them with cv-propose.",
    "required": True,
}
CV_CONFIRMATION_QUESTION = {
    "phase": "documents", "field": "documents.cv_confirmation",
    "prompt": "Confirm or correct the proposed onboarding information extracted from the CV.",
    "required": True,
}

CAREER_DIRECTION_FIELDS = {
    "profile.career_direction.success_criteria",
    "profile.career_direction.values",
    "profile.career_direction.non_negotiables",
    "profile.career_direction.tolerable_tradeoffs",
    "profile.career_direction.development_gaps",
    "profile.career_direction.departure_narrative",
}


def _validate_direction_map(field: str, value: Any, require_approval: bool = False) -> None:
    if not isinstance(value, dict):
        raise ValueError(f"{field} must be a JSON object")
    for category in ("facts", "interpretations", "preferences"):
        items = value.get(category, [])
        if not isinstance(items, list) or any(not isinstance(item, str) or not item.strip() for item in items):
            raise ValueError(f"{field}.{category} must be a JSON array of non-empty strings")
    if require_approval:
        approved = value.get("candidate_approved")
        if not isinstance(approved, bool):
            raise ValueError(f"{field}.candidate_approved must be a JSON boolean")



def leaf_paths(data: dict[str, Any], prefix: str = "") -> set[str]:
    paths: set[str] = set()
    for key, value in data.items():
        dotted = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            paths.update(leaf_paths(value, dotted))
        else:
            paths.add(dotted)
    return paths


ALLOWED_FIELDS = leaf_paths(DEFAULT_ANSWERS) | CAREER_DIRECTION_FIELDS


def validate_answer(field: str, value: Any) -> None:
    if field not in ALLOWED_FIELDS:
        raise ValueError(f"unknown onboarding field: {field}")
    if field == "permissions.external_action_mode_locked":
        raise ValueError("permissions.external_action_mode_locked is managed by profile policy, not onboarding answers")
    if field == "documents.cv_import_status":
        raise ValueError("documents.cv_import_status is managed by the CV onboarding workflow")
    if field in CAREER_DIRECTION_FIELDS:
        _validate_direction_map(field, value, require_approval=field == "profile.career_direction.departure_narrative")
        return
    if field in LIST_FIELDS:
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise ValueError(f"{field} must be a JSON array of non-empty strings")
        return
    if field in BOOLEAN_FIELDS:
        if not isinstance(value, bool):
            raise ValueError(f"{field} must be a JSON boolean")
        return
    if field == "compensation.policies":
        if not isinstance(value, list):
            raise ValueError("compensation.policies must be a JSON array")
        allowed = {"employment_type", "currency", "periodicity", "target_base", "floor_base"}
        for index, policy in enumerate(value):
            if not isinstance(policy, dict) or set(policy) - allowed:
                raise ValueError(f"compensation policy {index} has an invalid shape")
            for key in ("employment_type", "currency", "periodicity"):
                if not isinstance(policy.get(key), str) or not policy[key].strip():
                    raise ValueError(f"compensation policy {index}.{key} must be a non-empty string")
            for key in ("target_base", "floor_base"):
                item = policy.get(key)
                if item is not None and (isinstance(item, bool) or not isinstance(item, (int, float)) or item < 0):
                    raise ValueError(f"compensation policy {index}.{key} must be null or a non-negative number")
        return
    if field in CHOICE_FIELDS:
        if value not in CHOICE_FIELDS[field]:
            allowed = ", ".join(sorted(CHOICE_FIELDS[field]))
            raise ValueError(f"{field} must be one of: {allowed}")
        return
    if field == "compensation.below_floor_reason":
        if not isinstance(value, str) or not value.strip():
            raise ValueError("compensation.below_floor_reason must be a non-empty string")
        return
    if field == "search.freshness_days":
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 365:
            raise ValueError("search.freshness_days must be an integer from 1 to 365")
        return
    if field in NUMBER_OR_NULL_FIELDS:
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0):
            raise ValueError(f"{field} must be null or a non-negative number")
        return
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def state_file(workspace: Path) -> Path:
    return workspace / ".career_copilot_onboarding.json"


def atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def containing_git_root(path: Path) -> Path | None:
    start = path if path.is_dir() else path.parent
    for candidate in (start, *start.parents):
        if (candidate / ".git").exists():
            return candidate
    return None


def ensure_private_workspace(workspace: Path) -> Path:
    resolved = workspace.expanduser().resolve()
    profile_root = Path(__file__).resolve().parents[3]
    if resolved == profile_root or profile_root in resolved.parents:
        raise ValueError("private workspace must be outside the Career Copilot profile/distribution directory")
    git_root = containing_git_root(resolved)
    if git_root is not None:
        raise ValueError(f"private workspace must be outside a Git repository: {git_root}")
    return resolved


def new_state(lock_draft_only: bool = False) -> dict[str, Any]:
    now = utc_now()
    answers = copy.deepcopy(DEFAULT_ANSWERS)
    if lock_draft_only:
        answers["permissions"]["external_action_mode"] = "draft_only"
        answers["permissions"]["external_action_mode_locked"] = True
    return {
        "schema_version": 5,
        "status": "in_progress",
        "created_at": now,
        "updated_at": now,
        "answered_fields": [],
        "answers": answers,
        "cv_import": {"status": "not_started", "proposals": {}},
    }


def load_state(workspace: Path) -> dict[str, Any]:
    path = state_file(workspace)
    if path.is_symlink() or not path.is_file():
        raise ValueError("onboarding has not started; run the start command first")
    state = json.loads(path.read_text(encoding="utf-8"))
    original_state = copy.deepcopy(state)
    permissions = state.setdefault("answers", {}).setdefault("permissions", {})
    if "external_action_mode" not in permissions:
        legacy = permissions.get("external_actions")
        permissions["external_action_mode"] = "confirm_each_external" if legacy == "explicit_confirmation" else "draft_only"
    permissions.setdefault("external_action_mode_locked", False)
    documents = state["answers"].setdefault("documents", {})
    documents.setdefault("has_cv", None)
    documents.setdefault("primary_cv", "")
    documents.setdefault("alternate_cvs", [])
    documents.setdefault("cv_import_status", "not_started")
    search = state["answers"].setdefault("search", {})
    for field in ("target_companies", "selected_job_portals"):
        if field not in search:
            search[field] = []
        elif not isinstance(search[field], list):
            raise ValueError(f"search.{field} must be a JSON array; correct it before resuming onboarding")
    profile = state["answers"].setdefault("profile", {})
    career_direction = profile.setdefault("career_direction", {})
    direction_defaults = DEFAULT_ANSWERS["profile"]["career_direction"]
    for field, default in direction_defaults.items():
        if not isinstance(career_direction.get(field), dict):
            career_direction[field] = copy.deepcopy(default)
            continue
        for category, category_default in default.items():
            career_direction[field].setdefault(category, copy.deepcopy(category_default))
    compensation = state["answers"].setdefault("compensation", {})
    if not isinstance(compensation.get("policies"), list):
        legacy_currency = compensation.get("currency", "")
        legacy_target = compensation.get("target")
        legacy_floor = compensation.get("floor")
        compensation["policies"] = [] if not any((legacy_currency, legacy_target is not None, legacy_floor is not None)) else [{
            "employment_type": "unspecified", "currency": legacy_currency or "unspecified", "periodicity": "unspecified",
            "target_base": legacy_target, "floor_base": legacy_floor,
        }]
    compensation.setdefault("enabled", False)
    compensation.setdefault("below_floor_terminal_status", "withdrawn")
    compensation.setdefault("below_floor_reason", "budget_below_floor")
    compensation.pop("currency", None)
    compensation.pop("target", None)
    compensation.pop("floor", None)
    if not isinstance(state.get("cv_import"), dict):
        state["cv_import"] = {"status": documents["cv_import_status"], "proposals": {}}
    state["schema_version"] = 5
    if state != original_state:
        atomic_write_json(path, state)
    return state


def get_nested(data: dict[str, Any], dotted: str) -> Any:
    current: Any = data
    for part in dotted.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def set_nested(data: dict[str, Any], dotted: str, value: Any) -> None:
    parts = dotted.split(".")
    current: dict[str, Any] = data
    for part in parts[:-1]:
        child = current.get(part)
        if not isinstance(child, dict):
            child = {}
            current[part] = child
        current = child
    current[parts[-1]] = value


def is_populated(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return bool(value)
    return True


PORTAL_CATALOG_VERSION = "2026-09-07"
_PORTAL_CATALOG_EVIDENCE: dict[str, dict[str, str]] = {
    "linkedin": {"evidence_url": "https://linkedin.com/help/linkedin/answer/a511260", "evidence_scope": "Official job-search documentation supports professional-network coverage; not a ranking."},
    "official_company_sites": {"evidence_url": "https://github.com/ricardo588/career-copilot/blob/v0.10.0/docs/ROADMAP-0.10.0.md#safety-boundaries", "evidence_scope": "Career Copilot safety policy requires canonical official-source coverage; not a market ranking."},
    "occ_mundial": {"evidence_url": "https://www.occ.com.mx/empleos/en-ciudad-de-mexico/", "evidence_scope": "Official Mexico job-listing page supports Mexico coverage; not a ranking."},
    "computrabajo": {"evidence_url": "https://mx.computrabajo.com/", "evidence_scope": "Official Mexico employment portal supports Mexico coverage; not a ranking."},
    "hireline": {"evidence_url": "https://hireline.io/mx", "evidence_scope": "Official Mexico technology-employment portal supports technology coverage; not a ranking."},
    "get_on_board": {"evidence_url": "https://www.getonbrd.com.mx/", "evidence_scope": "Official Mexico and remote technology-employment page supports declared coverage; not a ranking."},
    "behance": {"evidence_url": "https://help.behance.net/hc/en-us/articles/360034476413-Guide-Applying-For-Jobs-On-Behance", "evidence_scope": "Official creative-job guidance supports creative-field coverage; not a ranking."},
    "we_work_remotely": {"evidence_url": "https://weworkremotely.com/remote-jobs", "evidence_scope": "Official remote-job listing page supports remote-work coverage; not a ranking."},
    "upwork": {"evidence_url": "https://www.upwork.com/freelance-jobs/", "evidence_scope": "Official freelance-job page supports contract and freelance coverage; not a ranking."},
    "the_ladders": {"evidence_url": "https://theladders.com/signup/all-jobs", "evidence_scope": "Official job-search page supports senior-role coverage in the United States; not a ranking."},
    "indeed": {"evidence_url": "https://www.indeed.com/", "evidence_scope": "Official job-search page supports broad coverage while geography is unknown; not a ranking."},
}
PORTAL_CATALOG: dict[str, dict[str, str]] = {
    portal_id: {**entry, "evidence_checked_on": PORTAL_CATALOG_VERSION}
    for portal_id, entry in _PORTAL_CATALOG_EVIDENCE.items()
}


def portal_recommendation(portal_id: str, name: str, reason: str) -> dict[str, str]:
    catalog = PORTAL_CATALOG[portal_id]
    return {
        "id": portal_id,
        "name": name,
        "reason": reason,
        "catalog_version": PORTAL_CATALOG_VERSION,
        "evidence_url": catalog["evidence_url"],
        "evidence_checked_on": PORTAL_CATALOG_VERSION,
        "evidence_scope": catalog["evidence_scope"],
    }


def portal_recommendations(answers: dict[str, Any]) -> list[dict[str, str]]:
    """Return transparent coverage suggestions, never an asserted market ranking."""
    roles = " ".join(get_nested(answers, "profile.target_roles") or []).casefold()
    seniority = " ".join(get_nested(answers, "profile.target_seniority") or []).casefold()
    industries = " ".join(get_nested(answers, "profile.target_industries") or []).casefold()
    employment_types = " ".join(get_nested(answers, "constraints.employment_types") or []).casefold()
    geographies = " ".join(
        (get_nested(answers, "constraints.countries") or []) +
        (get_nested(answers, "constraints.locations") or [])
    ).casefold()
    recommendations = [
        portal_recommendation("linkedin", "LinkedIn", "Professional-network coverage for the declared roles and geography."),
        portal_recommendation("official_company_sites", "Official company career sites and ATS", "Canonical source, especially for the companies the candidate targets."),
    ]
    if "mexico" in geographies or "méxico" in geographies:
        recommendations.extend([
            portal_recommendation("occ_mundial", "OCC Mundial", "Mexico-focused job-board coverage."),
            portal_recommendation("computrabajo", "Computrabajo México", "Mexico-focused job-board coverage."),
        ])
    technology_terms = ("software", "engineering", "engineer", "data", "product", "technology", "tecnolog", "desarrollo")
    creative_terms = ("creative", "design", "diseño", "advertising", "marketing", "content")
    executive_terms = ("director", "executive", "vice president", "vp", "c-suite", "chief", "head of")
    contract_terms = ("contract", "contractor", "freelance", "consult", "independent", "por proyecto")
    latin_america_terms = ("mexico", "méxico", "latin america", "latinoamerica", "latinoamérica", "brazil", "brasil", "argentina", "chile", "colombia", "peru", "perú", "uruguay", "paraguay", "bolivia", "ecuador", "venezuela", "guatemala", "costa rica", "panama", "panamá", "dominican republic", "república dominicana")
    remote_declared = any("remote" in item.casefold() or "remoto" in item.casefold() for item in (get_nested(answers, "constraints.work_modes") or []))
    latin_america_declared = any(term in geographies for term in latin_america_terms)
    united_states_declared = "united states" in geographies or "usa" in geographies or "u.s." in geographies
    if any(term in roles for term in technology_terms):
        if "mexico" in geographies or "méxico" in geographies:
            recommendations.append(portal_recommendation("hireline", "Hireline", "Mexico technology-role coverage."))
        if latin_america_declared or remote_declared:
            recommendations.append(portal_recommendation("get_on_board", "Get on Board", "Declared Latin American or remote technology-role coverage."))
    if any(term in roles or term in industries for term in creative_terms):
        recommendations.append(portal_recommendation("behance", "Behance", "Creative-role and creative-industry coverage for the declared profile."))
    if remote_declared:
        recommendations.append(portal_recommendation("we_work_remotely", "We Work Remotely", "Remote-role coverage for the declared work-mode preference."))
    if any(term in employment_types for term in contract_terms):
        recommendations.append(portal_recommendation("upwork", "Upwork", "Contract and freelance coverage for the declared employment-type preference."))
    if united_states_declared and any(term in seniority for term in executive_terms):
        recommendations.append(portal_recommendation("the_ladders", "The Ladders", "Senior-level coverage for the declared seniority and United States geography."))
    if not geographies:
        recommendations.append(portal_recommendation("indeed", "Indeed", "Broad coverage while the eligible geography is still unknown."))
    return recommendations


def missing_fields(state: dict[str, Any]) -> list[str]:
    answers = state["answers"]
    explicitly_answered = set(state.get("answered_fields", []))
    missing = []
    for field in REQUIRED_FIELDS:
        if not is_populated(get_nested(answers, field)):
            missing.append(field)
        elif field.startswith("permissions.") and field not in explicitly_answered:
            missing.append(field)
    has_cv = get_nested(answers, "documents.has_cv")
    if has_cv is True:
        if not is_populated(get_nested(answers, "documents.primary_cv")):
            missing.append("documents.primary_cv")
        if state.get("cv_import", {}).get("status") not in {"confirmed", "manual"}:
            missing.append("documents.cv_confirmation")
    if not (is_populated(get_nested(answers, "constraints.countries")) or is_populated(get_nested(answers, "constraints.locations"))):
        missing.append("constraints.countries_or_locations")
    return missing


def next_question_for(state: dict[str, Any], missing: list[str]) -> dict[str, Any] | None:
    if "documents.has_cv" in missing:
        return next(item for item in QUESTIONS if item["field"] == "documents.has_cv")
    if "documents.primary_cv" in missing:
        return next(item for item in QUESTIONS if item["field"] == "documents.primary_cv")
    if "documents.cv_confirmation" in missing:
        if state.get("cv_import", {}).get("status") == "pending_confirmation":
            return CV_CONFIRMATION_QUESTION
        return CV_IMPORT_QUESTION
    required_order = [item for item in QUESTIONS if item.get("required")]
    optional_order = [item for item in QUESTIONS if not item.get("required")]
    for item in required_order:
        if item["field"] in missing:
            return item
    answers = state.get("answers", {})
    explicitly_answered = set(state.get("answered_fields", []))
    for item in optional_order:
        if item["field"] not in explicitly_answered and not is_populated(get_nested(answers, item["field"])):
            return item
    return None


def status_payload(state: dict[str, Any]) -> dict[str, Any]:
    missing = missing_fields(state)
    has_cv = get_nested(state["answers"], "documents.has_cv")
    required_total = len(REQUIRED_FIELDS) + 1 + (2 if has_cv is True else 0)
    completed = max(0, required_total - len(missing))
    optional_missing = [
        item["field"] for item in QUESTIONS
        if not item.get("required")
        and item["field"] not in state.get("answered_fields", [])
        and not is_populated(get_nested(state["answers"], item["field"]))
    ]
    permissions = state.get("answers", {}).get("permissions", {})
    cv_import = state.get("cv_import", {"status": "not_started", "proposals": {}})
    return {
        "status": state.get("status", "in_progress"),
        "completed_required": completed,
        "required_total": required_total,
        "missing": missing,
        "optional_missing": optional_missing,
        "next_question": next_question_for(state, missing),
        "cv_import": {
            "status": cv_import.get("status", "not_started"),
            "proposals": cv_import.get("proposals", {}) if cv_import.get("status") == "pending_confirmation" else {},
            **({"review_id": cv_import["review_id"]} if cv_import.get("status") == "pending_confirmation" and "review_id" in cv_import else {}),
        },
        "portal_recommendations": portal_recommendations(state["answers"]),
        "external_action_policy": {
            "mode": permissions.get("external_action_mode", "draft_only"),
            "locked": bool(permissions.get("external_action_mode_locked", False)),
        },
        "updated_at": state.get("updated_at"),
    }


def validate_local_cv_file(raw_path: str) -> Path:
    path = Path(raw_path).expanduser().resolve()
    if not path.is_file():
        raise ValueError(f"local CV file does not exist: {path}")
    if path.suffix.lower() not in CV_EXTENSIONS:
        allowed = ", ".join(sorted(CV_EXTENSIONS))
        raise ValueError(f"unsupported CV format; use one of: {allowed}")
    profile_root = Path(__file__).resolve().parents[3]
    if path == profile_root or profile_root in path.parents:
        raise ValueError("CV file must be outside the Career Copilot profile/distribution directory")
    git_root = containing_git_root(path)
    if git_root is not None:
        raise ValueError(f"CV file must be outside a Git repository: {git_root}")
    return path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def local_cv_path(state: dict[str, Any]) -> Path:
    if get_nested(state["answers"], "documents.has_cv") is not True:
        raise ValueError("CV import requires documents.has_cv to be true")
    raw_path = get_nested(state["answers"], "documents.primary_cv")
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise ValueError("set documents.primary_cv before importing the CV")
    return validate_local_cv_file(raw_path)


def first_cv_snapshot(raw_path: str) -> tuple[Path, str, list[dict[str, Any]]]:
    source = Path(raw_path).expanduser()
    if not source.is_absolute() or source.is_symlink():
        raise ValueError("first CV requires an absolute path to a regular text file, not a symlink")
    path = validate_local_cv_file(raw_path)
    if path.suffix.lower() not in {".md", ".txt"}:
        raise ValueError("first CV quick route accepts .md or .txt; use the full guide for other formats")
    limit = 64 * 1024
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            raise ValueError("first CV source is not a regular file")
        data = handle.read(limit + 1)
    if len(data) > limit:
        raise ValueError("first CV exceeds 64 KiB; use the full guide")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("first CV must be UTF-8 text") from exc
    section = "CV"
    lines = []
    for number, line in enumerate(text.splitlines(), start=1):
        heading = re.fullmatch(r"#{1,6}\s+(.{1,160})", line.strip()) if path.suffix.lower() == ".md" else None
        if heading:
            section = heading[1]
        elif line.strip() and len(line) <= 300:
            lines.append({"line": number, "section": section, "excerpt": line})
            if len(lines) == 30:
                break
    return path, hashlib.sha256(data).hexdigest(), lines


def first_cv_review_id(workspace: Path, cv_import: dict[str, Any]) -> str:
    value = {"workspace": str(workspace), **{key: cv_import[key] for key in ("source_file", "source_sha256", "proposals")}}
    return hashlib.sha256(b"career-copilot:first-cv:v1\0" + json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def first_cv_stage(ws: Any, raw_path: str, source_sha256: str, chosen_line: int) -> dict[str, Any]:
    checkpoint = state_file(ws.root).name
    if os.path.lexists(ws.root / checkpoint):
        raise ValueError("onboarding checkpoint already exists; use status or the full guide")
    path, digest, lines = first_cv_snapshot(raw_path)
    if digest != source_sha256:
        raise ValueError("CV changed since preview; review the current file before staging")
    selected = next((item for item in lines if item["line"] == chosen_line), None)
    if selected is None:
        raise ValueError("choose a line from the reviewed CV preview")
    state = new_state()
    documents = state["answers"]["documents"]
    documents.update(has_cv=True, primary_cv=str(path), cv_import_status="pending_confirmation")
    state["answered_fields"] = ["documents.has_cv", "documents.primary_cv"]
    proposal = {"value": [selected["excerpt"]], "basis": "direct", "source": selected["section"]}
    state["cv_import"] = {"status": "pending_confirmation", "source_file": str(path), "source_sha256": digest,
                          "proposals": {"profile.verified_evidence": proposal}, "proposed_at": utc_now()}
    state["cv_import"]["review_id"] = first_cv_review_id(ws.root, state["cv_import"])
    # Publish only after serialization. An existing checkpoint, including a concurrent first run, wins.
    temp = ".first-cv-" + secrets.token_hex(16)
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=ws.fd)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(state, indent=2, ensure_ascii=False) + "\n")
        if first_cv_snapshot(raw_path)[:2] != (path, digest):
            raise ValueError("CV changed while staging; review the current file again")
        with ws.parent(checkpoint) as (parent, name):
            if not os.path.samestat(os.stat(ws.root, follow_symlinks=False), os.fstat(parent)):
                raise ValueError("workspace moved before staging; no proposal was published")
            try:
                os.link(temp, name, src_dir_fd=ws.fd, dst_dir_fd=parent, follow_symlinks=False)
            except FileExistsError as exc:
                raise ValueError("onboarding checkpoint already exists; use status or the full guide") from exc
    finally:
        os.unlink(temp, dir_fd=ws.fd)
    saved = json.loads(ws.read(checkpoint))
    if saved != state:
        raise ValueError("onboarding checkpoint readback differs; inspect status before retrying")
    # This turn is for reviewing the staged fact, not suggesting portals or other steps.
    result = status_payload(saved)
    return {key: result[key] for key in ("cv_import", "next_question", "external_action_policy")}


def reset_cv_import(state: dict[str, Any], status: str = "not_started") -> None:
    state["cv_import"] = {"status": status, "proposals": {}}
    state["answers"]["documents"]["cv_import_status"] = status


def clear_cv_applied_fields(state: dict[str, Any]) -> None:
    applied = state.get("cv_import", {}).get("applied_fields", [])
    answered_fields = state.setdefault("answered_fields", [])
    for field in applied:
        if field not in CV_PROPOSABLE_FIELDS:
            continue
        set_nested(state["answers"], field, copy.deepcopy(get_nested(DEFAULT_ANSWERS, field)))
        if field in answered_fields:
            answered_fields.remove(field)


def stage_cv_proposals(state: dict[str, Any], payload: Any) -> None:
    if not isinstance(payload, dict):
        raise ValueError("CV proposal payload must be a JSON object")
    cv_path = local_cv_path(state)
    source_file = payload.get("source_file")
    if not isinstance(source_file, str) or Path(source_file).expanduser().resolve() != cv_path:
        raise ValueError("CV proposal source_file must match documents.primary_cv")
    proposals = payload.get("proposals")
    if not isinstance(proposals, dict) or not proposals:
        raise ValueError("CV proposal payload must contain non-empty proposals")
    validated: dict[str, Any] = {}
    for field, proposal in proposals.items():
        if field not in CV_PROPOSABLE_FIELDS:
            raise ValueError(f"{field} cannot be proposed from a CV")
        if not isinstance(proposal, dict):
            raise ValueError(f"CV proposal for {field} must be an object")
        basis = proposal.get("basis")
        source = proposal.get("source")
        if basis not in {"direct", "inferred"}:
            raise ValueError(f"CV proposal for {field} needs basis direct or inferred")
        if field in CV_DIRECT_ONLY_FIELDS and basis != "direct":
            raise ValueError(f"CV proposal for {field} must be direct evidence, not inferred")
        if not isinstance(source, str) or not source.strip():
            raise ValueError(f"CV proposal for {field} needs a source section")
        if "\n" in source or len(source.strip()) > 160:
            raise ValueError(f"CV proposal source for {field} must be a short section label, not extracted CV text")
        value = proposal.get("value")
        validate_answer(field, value)
        validated[field] = {"value": value, "basis": basis, "source": source.strip()}
    state["cv_import"] = {
        "status": "pending_confirmation",
        "source_file": str(cv_path),
        "source_sha256": sha256_file(cv_path),
        "proposals": validated,
        "proposed_at": utc_now(),
    }
    state["answers"]["documents"]["cv_import_status"] = "pending_confirmation"


def confirm_cv_proposals(state: dict[str, Any], overrides: Any, rejected_fields: Any) -> None:
    cv_import = state.get("cv_import", {})
    if cv_import.get("status") != "pending_confirmation":
        raise ValueError("there are no pending CV proposals to confirm")
    cv_path = local_cv_path(state)
    expected_sha256 = cv_import.get("source_sha256")
    if not isinstance(expected_sha256, str) or sha256_file(cv_path) != expected_sha256:
        raise ValueError("CV file changed since proposals were staged; run cv-propose again")
    proposals = cv_import.get("proposals", {})
    if not isinstance(overrides, dict):
        raise ValueError("CV overrides must be a JSON object")
    if not isinstance(rejected_fields, list) or any(not isinstance(item, str) for item in rejected_fields):
        raise ValueError("rejected CV fields must be a JSON array of field names")
    unknown = (set(overrides) | set(rejected_fields)) - set(proposals)
    if unknown:
        raise ValueError("CV confirmation references fields not proposed: " + ", ".join(sorted(unknown)))
    rejected = set(rejected_fields)
    applied = []
    answered_fields = state.setdefault("answered_fields", [])
    for field, proposal in proposals.items():
        if field in rejected:
            continue
        value = overrides.get(field, proposal["value"])
        validate_answer(field, value)
        set_nested(state["answers"], field, value)
        if field not in answered_fields:
            answered_fields.append(field)
        applied.append(field)
    cv_import["status"] = "confirmed"
    cv_import["confirmed_at"] = utc_now()
    cv_import["applied_fields"] = applied
    cv_import["rejected_fields"] = sorted(rejected)
    state["answers"]["documents"]["cv_import_status"] = "confirmed"


def skip_cv_import(state: dict[str, Any], reason: str) -> None:
    local_cv_path(state)
    if not reason.strip():
        raise ValueError("a short reason is required when falling back to manual onboarding")
    state["cv_import"] = {"status": "manual", "proposals": {}, "reason": reason.strip(), "updated_at": utc_now()}
    state["answers"]["documents"]["cv_import_status"] = "manual"


def backup_once(path: Path) -> None:
    if not path.exists():
        return
    backup = path.with_suffix(path.suffix + ".pre-onboarding.bak")
    if not backup.exists():
        shutil.copyfile(path, backup)
        os.chmod(backup, 0o600)


def finalize(workspace: Path, state: dict[str, Any]) -> dict[str, Any]:
    missing = missing_fields(state)
    if missing:
        raise ValueError("cannot finalize; missing: " + ", ".join(missing))

    answers = state["answers"]
    profile_document = {
        "schema_version": 5,
        "profile": answers["profile"],
        "constraints": answers["constraints"],
        "compensation": answers["compensation"],
        "permissions": answers["permissions"],
        "documents": answers["documents"],
        "integrations": answers["integrations"],
    }
    rules_document = {
        "schema_version": 2,
        "search": answers["search"],
        "evaluation": {"hard_exclusions": [], "preferred_signals": [], "unknown_is_not_match": True},
        "tracker": {"backend": "local_csv", "file": "tracker.csv", "update_policy": answers["permissions"]["tracker_updates"], "stable_identity": True},
        "communications": {
            "first_contact_style": "concise",
            "external_action_mode": answers["permissions"]["external_action_mode"],
            "external_action_mode_locked": answers["permissions"]["external_action_mode_locked"],
        },
        "human_path": {
            "enabled": True,
            "search_contacts": True,
            "search_recruiter_or_poster": True,
            "search_hiring_manager": True,
            "require_current_source": True,
        },
    }

    profile_path = workspace / "profile.yaml"
    rules_path = workspace / "rules.yaml"
    backup_once(profile_path)
    backup_once(rules_path)
    atomic_write_json(profile_path, profile_document)
    atomic_write_json(rules_path, rules_document)

    bank_path = story_bank_path(profile_path)
    legacy_evidence = answers.get("profile", {}).get("verified_evidence", [])
    stories = migrate_empty_bank(bank_path, legacy_evidence)

    state["status"] = "complete"
    state["completed_at"] = utc_now()
    state["updated_at"] = state["completed_at"]
    atomic_write_json(state_file(workspace), state)
    return {
        "status": "complete",
        "profile": str(profile_path),
        "rules": str(rules_path),
        "story_bank": str(bank_path),
        "story_count": len(stories),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, help="Private candidate workspace")
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("start", help="Start or resume onboarding")
    start.add_argument("--reset", action="store_true", help="Reset only the onboarding checkpoint")
    start.add_argument("--lock-draft-only", action="store_true", help="Permanently lock this checkpoint/workspace to draft-only mode")
    answer = commands.add_parser("answer", help="Store one answer and checkpoint")
    answer.add_argument("--field", required=True)
    value_group = answer.add_mutually_exclusive_group(required=True)
    value_group.add_argument("--value")
    value_group.add_argument("--json-value")
    cv_propose = commands.add_parser("cv-propose", help="Stage CV-derived fields for user confirmation")
    proposal_group = cv_propose.add_mutually_exclusive_group(required=True)
    proposal_group.add_argument("--json-value")
    proposal_group.add_argument("--json-file")
    proposal_group.add_argument("--json-stdin", action="store_true", help="Read the proposal JSON from standard input")
    cv_first_preview = commands.add_parser("cv-first-preview", help="Read-only preview of numbered CV excerpts (.md/.txt)")
    cv_first_preview.add_argument("--cv", required=True)
    cv_first_stage = commands.add_parser("cv-first-stage", help="Create a pending first CV proposal from one reviewed line")
    cv_first_stage.add_argument("--cv", required=True)
    cv_first_stage.add_argument("--source-sha256", required=True)
    cv_first_stage.add_argument("--line", type=int, required=True)
    cv_confirm = commands.add_parser("cv-confirm", help="Apply pending CV proposals after user confirmation")
    cv_confirm.add_argument("--expect-review-id", help="Exact ID shown by the first CV proposal")
    cv_confirm.add_argument("--overrides-json", default="{}")
    cv_confirm.add_argument("--reject-fields-json", default="[]")
    cv_skip = commands.add_parser("cv-skip", help="Fall back to manual onboarding when local CV extraction is unavailable")
    cv_skip.add_argument("--reason", required=True)
    commands.add_parser("status", help="Show progress and next question")
    from readiness import add_arguments

    add_arguments(commands.add_parser("readiness", help="Read-only readiness checklist; does not create or migrate workspace state"))
    commands.add_parser("questions", help="List the conversational question catalog")
    catalog_audit = commands.add_parser("catalog-audit", help="Audit dated catalog evidence locally without opening URLs")
    catalog_audit.add_argument("--as-of", required=True, help="Explicit YYYY-MM-DD review date")
    catalog_audit.add_argument("--max-age-days", type=int, default=90)
    commands.add_parser("finalize", help="Validate and write profile/rules")
    from onboarding_sources import add_commands

    add_commands(commands)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "readiness":
        from readiness import run

        return run(args)
    if args.command == "radar-sources":
        from onboarding_sources import run

        return run(args)
    try:
        workspace = ensure_private_workspace(Path(args.workspace))
        if args.command == "cv-first-preview":
            _, digest, lines = first_cv_snapshot(args.cv)
            print(json.dumps({"source_sha256": digest, "lines": lines}, indent=2, ensure_ascii=False))
            return 0
        if args.command == "cv-first-stage":
            from readiness import workspace_access

            with workspace_access(args.workspace) as private:
                if private is None:
                    raise ValueError("first CV needs an existing private workspace directory")
                staged = first_cv_stage(private, args.cv, args.source_sha256, args.line)
            print(json.dumps(staged, indent=2, ensure_ascii=False))
            return 0
        workspace_was_new = not workspace.exists()
        workspace.mkdir(parents=True, exist_ok=True)
        if workspace_was_new:
            os.chmod(workspace, 0o700)
        path = state_file(workspace)

        if args.command == "start":
            if path.exists() and not args.reset:
                state = load_state(workspace)
            else:
                preserve_lock = False
                if path.exists():
                    preserve_lock = bool(load_state(workspace)["answers"]["permissions"].get("external_action_mode_locked", False))
                state = new_state(lock_draft_only=args.lock_draft_only or preserve_lock)
                atomic_write_json(path, state)
            if args.lock_draft_only:
                state["answers"]["permissions"]["external_action_mode"] = "draft_only"
                state["answers"]["permissions"]["external_action_mode_locked"] = True
                atomic_write_json(path, state)
            print(json.dumps(status_payload(state), indent=2, ensure_ascii=False))
            return 0

        if args.command == "questions":
            print(json.dumps(QUESTIONS, indent=2, ensure_ascii=False))
            return 0
        if args.command == "catalog-audit":
            print(json.dumps(audit_catalog(PORTAL_CATALOG, date.fromisoformat(args.as_of), max_age_days=args.max_age_days), indent=2, ensure_ascii=False))
            return 0

        state = load_state(workspace)
        if args.command == "status":
            print(json.dumps(status_payload(state), indent=2, ensure_ascii=False))
            return 0
        if args.command == "cv-propose":
            if args.json_stdin:
                payload = json.load(sys.stdin)
            elif args.json_file is not None:
                payload = json.loads(Path(args.json_file).expanduser().read_text(encoding="utf-8"))
            else:
                payload = json.loads(args.json_value)
            stage_cv_proposals(state, payload)
            state["updated_at"] = utc_now()
            atomic_write_json(path, state)
            print(json.dumps(status_payload(state), indent=2, ensure_ascii=False))
            return 0
        if args.command == "cv-confirm":
            cv_import = state.get("cv_import", {})
            review_id = cv_import.get("review_id")
            if review_id is not None or args.expect_review_id is not None:
                if cv_import.get("status") != "pending_confirmation" or not review_id or args.expect_review_id != review_id or review_id != first_cv_review_id(workspace, cv_import):
                    raise ValueError("use the exact review_id of the current pending first CV proposal")
                if json.loads(args.overrides_json) or json.loads(args.reject_fields_json):
                    raise ValueError("first CV review_id approves only the exact pending proposal; use the full guide for edits")
            confirm_cv_proposals(
                state,
                json.loads(args.overrides_json),
                json.loads(args.reject_fields_json),
            )
            state["updated_at"] = utc_now()
            atomic_write_json(path, state)
            print(json.dumps(status_payload(state), indent=2, ensure_ascii=False))
            return 0
        if args.command == "cv-skip":
            skip_cv_import(state, args.reason)
            state["updated_at"] = utc_now()
            atomic_write_json(path, state)
            print(json.dumps(status_payload(state), indent=2, ensure_ascii=False))
            return 0
        if args.command == "answer":
            value = json.loads(args.json_value) if args.json_value is not None else args.value
            validate_answer(args.field, value)
            permissions = state["answers"]["permissions"]
            if args.field == "permissions.external_action_mode" and permissions.get("external_action_mode_locked"):
                raise ValueError("external action mode is locked to draft_only for this profile/workspace")
            if args.field == "documents.primary_cv":
                if get_nested(state["answers"], "documents.has_cv") is not True:
                    raise ValueError("documents.primary_cv requires documents.has_cv to be true")
                value = str(validate_local_cv_file(value))
            if args.field in state.get("cv_import", {}).get("applied_fields", []):
                state["cv_import"]["applied_fields"].remove(args.field)
            set_nested(state["answers"], args.field, value)
            if args.field == "documents.has_cv":
                clear_cv_applied_fields(state)
                if value is False:
                    state["answers"]["documents"]["primary_cv"] = ""
                    reset_cv_import(state, "not_applicable")
                else:
                    reset_cv_import(state)
            elif args.field == "documents.primary_cv":
                clear_cv_applied_fields(state)
                reset_cv_import(state)
            answered_fields = state.setdefault("answered_fields", [])
            if args.field not in answered_fields:
                answered_fields.append(args.field)
            state["updated_at"] = utc_now()
            atomic_write_json(path, state)
            print(json.dumps(status_payload(state), indent=2, ensure_ascii=False))
            return 0
        if args.command == "finalize":
            print(json.dumps(finalize(workspace, state), indent=2, ensure_ascii=False))
            return 0
        raise ValueError(f"unsupported command: {args.command}")
    except (ValueError, KeyError, TypeError, json.JSONDecodeError, OSError, UnicodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
