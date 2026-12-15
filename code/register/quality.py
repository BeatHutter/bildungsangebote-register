"""Deterministic quality rules, run before an offering reaches the editors (shortened)."""

from __future__ import annotations

from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

import yaml
from pydantic import BaseModel

from register.models import Offering
from register.pii import scrub_text

MIN_SUMMARY_LENGTH = 20


class TopicConfig(BaseModel):
    """Topic rules, kept in YAML and separate from the code."""

    domains: list[str]
    age_max: int
    valid_municipalities: list[str]
    duplicate_title_similarity_threshold: float


class ValidationIssue(BaseModel):
    code: str
    severity: Literal["error", "warning"]
    field: str


def load_topic_config(path: Path) -> TopicConfig:
    return TopicConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def _is_http_url(url: str) -> bool:
    parsed = urlsplit(url.strip())
    return parsed.scheme.lower() in {"http", "https"} and bool(parsed.hostname)


def _contains_pii(text: str) -> bool:
    # scrub_text normalisiert auch Leerraum, deshalb ohne Leerraum vergleichen.
    return "".join(scrub_text(text).split()) != "".join(text.split())


def validate_offering(offering: Offering, config: TopicConfig) -> list[ValidationIssue]:
    """Return all rule violations; errors block approval, warnings are shown to the editors."""
    issues: list[ValidationIssue] = []

    def add(code: str, field: str, severity: Literal["error", "warning"] = "error") -> None:
        issues.append(ValidationIssue(code=code, severity=severity, field=field))

    if not offering.title.strip():
        add("missing_title", "title")
    if len(offering.summary.strip()) < MIN_SUMMARY_LENGTH:
        add("missing_summary", "summary")
    if offering.domain not in config.domains:
        add("invalid_domain", "domain")
    if not _is_http_url(offering.direct_url):
        add("missing_direct_url", "direct_url")

    if not offering.is_online:
        municipality = offering.municipality.strip().casefold()
        if not municipality:
            add("missing_location", "municipality")
        elif municipality not in {m.casefold() for m in config.valid_municipalities}:
            add("municipality_out_of_scope", "municipality")

    low, high = offering.age_min, offering.age_max
    if low is not None and not 0 <= low <= config.age_max:
        add("age_out_of_scope", "age_min")
    if low is not None and high is not None and low > high:
        add("invalid_age_range", "age_max")

    for field in ("title", "summary"):
        if _contains_pii(getattr(offering, field)):
            add("pii_detected", field)

    if offering.cost_type == "unknown":
        add("missing_cost_info", "cost_type", "warning")
    if offering.access_type == "unknown":
        add("missing_access_info", "access_type", "warning")
    return issues
