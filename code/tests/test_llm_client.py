import json
from decimal import Decimal

import httpx
import pytest
from pydantic import BaseModel

from register.llm_client import (
    BudgetExceededError,
    LlmResponseError,
    OpenAICompatibleLlmClient,
)
from register.models import ResolvedLlmConfig


class Course(BaseModel):
    title: str
    age_min: int | None = None


CONFIG = ResolvedLlmConfig(
    provider="example",
    base_url="https://llm.example.test/v1",
    model="test-model",
    api_key="dummy",
    price_input_per_1m_chf=Decimal("1.00"),
    price_output_per_1m_chf=Decimal("2.00"),
)


def _client(answers: list[str], calls: list[dict], budget: str = "2.00"):
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": answers[len(calls) - 1]}}],
                "usage": {"prompt_tokens": 10_000, "completion_tokens": 2_000},
            },
        )

    return OpenAICompatibleLlmClient(
        CONFIG, daily_budget_chf=Decimal(budget), transport=httpx.MockTransport(handler)
    )


def test_invalid_answer_is_repaired_once_and_cost_is_summed():
    calls: list[dict] = []
    with _client(['{"title": ', '```json\n{"title": "Lesekurs"}\n```'], calls) as client:
        course, usage = client.complete_structured("System", "Seitentext", Course)
    assert course == Course(title="Lesekurs")
    assert len(calls) == 2
    assert usage.estimated_cost_chf == Decimal("0.028000")


def test_gives_up_after_one_repair():
    calls: list[dict] = []
    with (
        _client(["kaputt", "immer noch kaputt"], calls) as client,
        pytest.raises(LlmResponseError),
    ):
        client.complete_structured("System", "Seitentext", Course)
    assert len(calls) == 2


def test_daily_budget_is_a_hard_stop():
    calls: list[dict] = []
    with _client(['{"title": "Lesekurs"}'], calls, budget="0.01") as client:
        client.complete_structured("System", "Seitentext", Course)
        with pytest.raises(BudgetExceededError):
            client.complete_structured("System", "Seitentext", Course)
    assert len(calls) == 1
