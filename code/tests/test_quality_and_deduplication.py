from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from register.deduplication import score_pair
from register.models import Offering
from register.quality import load_topic_config, validate_offering

CONFIG = load_topic_config(Path(__file__).parents[1] / "config" / "topic.yaml")
THRESHOLD = CONFIG.duplicate_title_similarity_threshold

VALID = Offering(
    title="Comic zeichnen für Kids",
    provider="Quartierverein Beispiel",
    municipality="Zürich",
    summary="Kinder zeichnen an sechs Nachmittagen einen eigenen Comic.",
    domain="creativity_crafts",
    direct_url="https://verein.example/comic",
    age_min=9,
    age_max=12,
    cost_type="paid",
    access_type="registration",
)


def test_valid_offering_has_no_issues():
    assert validate_offering(VALID, CONFIG) == []


@pytest.mark.parametrize(
    ("change", "code", "severity"),
    [
        ({"title": " "}, "missing_title", "error"),
        ({"domain": "unknown"}, "invalid_domain", "error"),
        ({"municipality": "Bern"}, "municipality_out_of_scope", "error"),
        ({"age_min": 25, "age_max": None}, "age_out_of_scope", "error"),
        ({"age_min": 12, "age_max": 9}, "invalid_age_range", "error"),
        ({"summary": "Anmeldung bei Kim Muster, 079 123 45 67."}, "pii_detected", "error"),
        ({"cost_type": "unknown"}, "missing_cost_info", "warning"),
    ],
)
def test_rule_violations(change, code, severity):
    issues = validate_offering(replace(VALID, **change), CONFIG)
    assert [(issue.code, issue.severity) for issue in issues] == [(code, severity)]


def test_same_offering_from_two_sources_is_suggested():
    day = frozenset({date(2027, 1, 15)})
    left = replace(VALID, dates=day)
    right = replace(
        VALID, title="Comic-Zeichnen für Kids", municipality="Stadt Zürich", dates=day
    )
    result = score_pair(left, right, THRESHOLD)
    assert result is not None
    assert result[1] == [
        "similar_title",
        "same_provider",
        "same_municipality",
        "overlapping_dates",
    ]


def test_age_variants_are_not_duplicates():
    left = replace(VALID, title="Schwimmkurs 6 bis 8 Jahre")
    right = replace(VALID, title="Schwimmkurs 9 bis 12 Jahre")
    assert score_pair(left, right, THRESHOLD) is None
