"""Duplicate scoring without a language model (shortened).

A match is only a suggestion with reasons. The editors decide whether to merge.
"""

from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher

from register.models import Offering

PROVIDER_SIMILARITY_THRESHOLD = 0.85
NUMBER_PENALTY = 0.25

_UMLAUTS = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"})


def _normalize(text: str) -> str:
    lowered = unicodedata.normalize("NFC", text).lower().translate(_UMLAUTS)
    ascii_only = unicodedata.normalize("NFKD", lowered).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", ascii_only).strip()


def _normalize_municipality(text: str) -> str:
    norm = _normalize(text)
    return "zuerich" if norm == "stadt zuerich" else norm


def _title_score(left: str, right: str) -> float:
    left_tokens, right_tokens = set(left.split()), set(right.split())
    union = left_tokens | right_tokens
    jaccard = len(left_tokens & right_tokens) / len(union) if union else 0.0
    score = 0.6 * SequenceMatcher(None, left, right).ratio() + 0.4 * jaccard

    # «Schwimmkurs 6–8 Jahre» und «Schwimmkurs 9–12 Jahre» sind zwei Angebote.
    left_numbers = set(re.findall(r"\d+", left))
    right_numbers = set(re.findall(r"\d+", right))
    if left_numbers and right_numbers and left_numbers != right_numbers:
        score -= NUMBER_PENALTY
    return max(0.0, min(1.0, score))


def score_pair(
    left: Offering, right: Offering, threshold: float
) -> tuple[float, list[str]] | None:
    """Return score and reasons for a likely duplicate, otherwise None."""
    left_title, right_title = _normalize(left.title), _normalize(right.title)
    if not left_title or not right_title:
        return None
    score = _title_score(left_title, right_title)

    left_provider, right_provider = _normalize(left.provider), _normalize(right.provider)
    same_provider = bool(left_provider and right_provider) and (
        SequenceMatcher(None, left_provider, right_provider).ratio()
        >= PROVIDER_SIMILARITY_THRESHOLD
    )
    both_online = left.is_online and right.is_online
    left_place = _normalize_municipality(left.municipality)
    same_municipality = (
        not left.is_online
        and not right.is_online
        and bool(left_place)
        and left_place == _normalize_municipality(right.municipality)
    )
    same_location = both_online or same_municipality

    if score < threshold or not (same_provider or same_location):
        return None

    reasons = ["similar_title"]
    if same_provider:
        reasons.append("same_provider")
    if same_municipality:
        reasons.append("same_municipality")
    if both_online:
        reasons.append("both_online")
    if left.dates & right.dates:
        reasons.append("overlapping_dates")
    return round(score, 4), reasons
