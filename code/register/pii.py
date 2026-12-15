from __future__ import annotations

import copy
import re
from typing import Any

FUNCTIONAL_EMAIL_PREFIXES: frozenset[str] = frozenset(
    {
        "info",
        "kontakt",
        "beratung",
        "sekretariat",
        "anmeldung",
        "schule",
        "jugend",
        "eltern",
        "familien",
        "bildung",
        "kurs",
        "kurse",
        "office",
        "mail",
        "post",
        "zuerich",
        "stadt",
        "team",
        "hello",
        "hallo",
        "support",
        "admin",
        "bibliothek",
        "pbz",
        "fachstelle",
        "kanzlei",
        "zentrale",
        "empfang",
        "service",
        "events",
        "veranstaltungen",
    }
)

# Fremde Prosatexte oder Roh-HTML dürfen niemals in raw_findings persistiert werden.
STRIPPED_FACT_KEYS: frozenset[str] = frozenset(
    {"raw_summary_hint", "raw_html", "raw_text"}
)

_CONTACT_PERSON_LINE_RE = re.compile(
    r"(?im)^\s*(?:leitung|kursleitung|kontaktperson|ansprechperson)\s*:\s*[^\n]+$"
)
_EMAIL_RE = re.compile(r"\b([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
_SWISS_MOBILE_RE = re.compile(
    r"(?<!\d)(?:\+41|0041|0)\s*(?:\(0\)\s*)?7[5-9](?:[\s\-/]*\d){7}(?!\d)"
)


def _is_functional_email(local_part: str) -> bool:
    tokens = [tok for tok in re.split(r"[._+-]+", local_part.lower()) if tok]
    if not tokens:
        return False
    return all(token in FUNCTIONAL_EMAIL_PREFIXES for token in tokens)


def _replace_personal_email(match: re.Match[str]) -> str:
    local_part = match.group(1)
    if _is_functional_email(local_part):
        return match.group(0)
    return ""


def scrub_text(text: str) -> str:
    """Remove personal emails, Swiss mobile numbers, and named contact-person lines."""
    if not text:
        return ""

    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = _CONTACT_PERSON_LINE_RE.sub("", cleaned)
    cleaned = _EMAIL_RE.sub(_replace_personal_email, cleaned)
    cleaned = _SWISS_MOBILE_RE.sub("", cleaned)

    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in cleaned.split("\n")]
    return "\n".join(line for line in lines if line)


def _scrub_value(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: _scrub_value(item)
            for key, item in value.items()
            if key not in STRIPPED_FACT_KEYS
        }
    if isinstance(value, list):
        return [_scrub_value(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_scrub_value(item) for item in value)
    if isinstance(value, str):
        return scrub_text(value)
    return copy.deepcopy(value)


def scrub_extracted_facts(facts: dict[str, Any]) -> dict[str, Any]:
    """Deep-copy extracted facts, scrub PII in strings, and strip raw third-party prose."""
    return _scrub_value(facts)
