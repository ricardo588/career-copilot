"""Read-only bilingual view of an existing offer negotiation record."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

MAX_BYTES = 256 * 1024
METADATA = (
    ("source", "Source", "Fuente"),
    ("date_received", "Date received", "Fecha de recepción"),
    ("currency", "Currency", "Moneda"),
    ("geography", "Geography", "Geografía"),
    ("employment_type", "Employment type", "Tipo de contratación"),
)
TOPICS = (
    ("scope", "Role scope", "Alcance del rol"),
    ("manager", "Manager", "Responsable directo"),
    ("team", "Team", "Equipo"),
    ("learning", "Learning", "Aprendizaje"),
    ("trajectory", "Career path", "Trayectoria profesional"),
    ("work_mode", "Work arrangement", "Modalidad de trabajo"),
    ("location", "Location", "Ubicación"),
    ("flexibility", "Flexibility", "Flexibilidad"),
    ("conditions", "Employment conditions", "Condiciones de contratación"),
    ("base", "Base pay", "Sueldo base"),
    ("variable", "Bonus or variable pay", "Bono o pago variable"),
    ("equity", "Equity", "Capital o acciones"),
    ("benefits", "Benefits", "Prestaciones"),
    ("risk", "Risks and dependencies", "Riesgos y dependencias"),
)


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field")
        result[key] = value
    return result


def _reject_constant(_: str) -> None:
    raise ValueError("Invalid JSON constant")


def load_offer_record(path: Path) -> dict[str, Any]:
    """Read one bounded local JSON file without printing its path or contents on error."""
    try:
        if not path.is_file():
            raise ValueError
        with path.open("rb") as source:
            data = source.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError
        raw = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_object,
                         parse_constant=_reject_constant)
    except (OSError, ValueError, RecursionError) as exc:
        raise ValueError("Expected one valid UTF-8 offer JSON file (at most 256 KiB, with unique keys).") from exc
    return _mapping(raw, "offer")


def _mapping(raw: Any, field: str) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError(f"{field} must be an object.")
    return raw


def _text(raw: Any, field: str) -> str:
    if raw is None or raw == "":
        return ""
    if not isinstance(raw, str) or not raw.isprintable():
        raise ValueError(f"{field} must be single-line printable text.")
    return raw.strip()


def _confirmed(raw: Any, field: str, status: str | None = None) -> str:
    if isinstance(raw, dict):
        if status is not None:
            raise ValueError(f"{field} must put status in just one place.")
        status = raw.get("status")
        raw = raw.get("value", raw.get("text", raw.get("label")))
    if status not in (None, "unknown", "confirmed"):
        raise ValueError(f"{field} status must be confirmed or unknown.")
    if status != "confirmed":
        return ""
    value = str(raw) if type(raw) is int else _text(raw, field)
    if not value:
        raise ValueError(f"{field} marked confirmed must include a value.")
    return value


def _lists(offer: dict[str, Any], field: str) -> list[str]:
    items = offer.get(field, [])
    if not isinstance(items, list) or not all(isinstance(item, str) for item in items):
        raise ValueError(f"{field} must be a list of text entries.")
    return [value for item in items if (value := _text(item, field))]


def render_offer_decision(offer: dict[str, Any], lang: str) -> str:
    """Use only stated terms and preferences; never infer a score, choice or action."""
    if offer.get("requested_action") not in (None, ""):
        raise ValueError("The offer decision card is only a review; remove requested_action.")
    record = _mapping(offer.get("record", offer), "record")
    package = _mapping(offer.get("package", {}), "package")
    es = lang == "es"
    unknown = "Sin confirmar" if es else "Not confirmed"
    confirmed = "Confirmado" if es else "Confirmed"
    no_priority = "Sin prioridad indicada" if es else "No priority stated"
    priority_label = "Tu prioridad" if es else "Your priority"

    def row(en: str, local: str, value: str, priority: str | None = None) -> str:
        label = local if es else en
        status = f"{confirmed}: {value}" if value else unknown
        line = f"- {label} — {status}"
        if priority is not None:
            line += f" | {priority_label}: {priority}" if priority else f" | {no_priority}"
        return line

    company = _text(offer.get("company", record.get("company")), "company")
    role = _text(offer.get("role", record.get("role")), "role")
    lines = ["# Ficha de decisión de oferta" if es else "# Offer decision card"]
    if company or role:
        lines.extend(["", " / ".join(item for item in (company, role) if item)])
    lines.extend(["", "## Registro de la oferta" if es else "## Offer record"])
    for key, en, local in METADATA:
        lines.append(row(en, local, _confirmed(record.get(key, offer.get(key)), key)))
    lines.extend(["", "## Condiciones de la oferta frente a tus prioridades" if es else "## Offer terms alongside your priorities"])
    for key, en, local in TOPICS:
        entry = package.get(key)
        value = priority = ""
        if isinstance(entry, dict):
            value = _confirmed(entry.get("offer", entry.get("value", entry.get("text"))), key, entry.get("status"))
            raw_priority = entry.get("candidate_priority", entry.get("priority"))
            priority = (_confirmed(raw_priority, f"{key} priority") if isinstance(raw_priority, dict)
                        else _text(raw_priority, f"{key} priority"))
        lines.append(row(en, local, value, priority))
    for key, en, local in (
        ("candidate_priorities", "Your overall priorities", "Tus prioridades generales"),
        ("decision_tradeoffs", "Trade-offs you noted", "Qué estás dispuesto a ceder y a cambio de qué"),
        ("questions", "Questions to verify", "Preguntas por aclarar"),
    ):
        items = _lists(offer, key)
        lines.extend(["", f"## {local if es else en}"])
        lines.extend(f"- {item}" for item in (items or ["No indicaste ninguna." if es else "None supplied."]))
    lines.extend(["", (
        "Vista local: «confirmado» refleja lo que marcaste en el registro, no una verificación independiente. "
        "Lo que falta no equivale a cero ni a una negativa. No se guarda ni se envía nada; tú decides."
        if es else
        "Local review: confirmed reflects what you marked in the record, not independent verification. "
        "Missing is not zero or a negative. Nothing is saved or sent; you decide."
    )])
    return "\n".join(lines) + "\n"
