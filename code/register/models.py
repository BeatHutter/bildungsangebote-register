"""Minimal stand-ins for the database models and settings of the full application."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class SourceStatus(StrEnum):
    ACTIVE = "active"
    BLOCKED = "blocked"
    EXCLUDED = "excluded"


class TosStatus(StrEnum):
    UNCHECKED = "unchecked"
    BLOCKED = "blocked"


@dataclass
class Source:
    url: str
    status: SourceStatus = SourceStatus.ACTIVE
    tos_status: TosStatus = TosStatus.UNCHECKED
    ai_crawler_blocked: bool = False


@dataclass
class Offering:
    title: str
    provider: str = ""
    municipality: str = ""
    is_online: bool = False
    summary: str = ""
    domain: str = ""
    direct_url: str = ""
    age_min: int | None = None
    age_max: int | None = None
    cost_type: str = "unknown"
    access_type: str = "unknown"
    dates: frozenset[date] = field(default_factory=frozenset)


class LlmUsage(BaseModel):
    """Token counts and estimated CHF cost for one or more LLM calls."""

    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost_chf: Decimal = Decimal(0)

    def __add__(self, other: LlmUsage) -> LlmUsage:
        if not isinstance(other, LlmUsage):
            return NotImplemented
        return LlmUsage(
            input_tokens=self.input_tokens + other.input_tokens,
            output_tokens=self.output_tokens + other.output_tokens,
            estimated_cost_chf=self.estimated_cost_chf + other.estimated_cost_chf,
        )


class ResolvedLlmConfig(BaseModel):
    """Concrete provider endpoint, model, credentials, and token pricing."""

    provider: str
    base_url: str
    model: str
    api_key: str
    temperature: float | None = 0.0
    extra_body: dict[str, Any] = Field(default_factory=dict)
    price_input_per_1m_chf: Decimal
    price_output_per_1m_chf: Decimal
