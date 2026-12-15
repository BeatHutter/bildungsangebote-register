from __future__ import annotations

import json
import re
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Protocol, Self, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from register.models import LlmUsage, ResolvedLlmConfig

T = TypeVar("T", bound=BaseModel)

_CODE_FENCE_RE = re.compile(
    r"^```(?:json)?\s*\n?(.*?)\n?```$",
    re.DOTALL | re.IGNORECASE,
)
_ONE_MILLION = Decimal(1000000)
_COST_QUANTUM = Decimal("0.000001")


class BudgetExceededError(RuntimeError):
    """Raised when the configured daily LLM CHF budget is exhausted."""


class LlmResponseError(RuntimeError):
    """Raised when an LLM endpoint fails or returns unparseable structured output."""


class LlmClient(Protocol):
    """Protocol for structured JSON completions returning a validated Pydantic model."""

    def complete_structured(
        self,
        system_prompt: str,
        user_content: str,
        response_model: type[T],
    ) -> tuple[T, LlmUsage]: ...


def _extract_safe_error_detail(response: httpx.Response, api_key: str) -> str:
    """Extract a short, secret-free error detail from a failed HTTP response."""
    detail = ""
    try:
        body = response.json()
        if isinstance(body, dict):
            err = body.get("error")
            if isinstance(err, dict) and isinstance(err.get("message"), str):
                detail = err["message"]
            elif isinstance(err, str):
                detail = err
        elif isinstance(body, list) and body and isinstance(body[0], dict):
            err = body[0].get("error")
            if isinstance(err, dict) and isinstance(err.get("message"), str):
                detail = err["message"]
    except ValueError:
        detail = response.text.strip()

    detail = " ".join(detail.split())[:200]
    if api_key and api_key in detail:
        detail = detail.replace(api_key, "[REDACTED]")
    return detail


def _strip_markdown_fences(raw_text: str) -> str:
    cleaned = raw_text.strip()
    match = _CODE_FENCE_RE.match(cleaned)
    if match:
        return match.group(1).strip()
    return cleaned


class OpenAICompatibleLlmClient:
    """Synchronous OpenAI-compatible Chat Completions client with budget & repair retry."""

    def __init__(
        self,
        config: ResolvedLlmConfig,
        daily_budget_chf: Decimal = Decimal("2.00"),
        spent_today_chf: Decimal = Decimal(0),
        timeout: float = 60.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.config = config
        self.daily_budget_chf = daily_budget_chf
        self.spent_today_chf = spent_today_chf
        self._endpoint = f"{config.base_url.rstrip('/')}/chat/completions"
        self._client = httpx.Client(timeout=timeout, transport=transport)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying HTTPX client."""
        self._client.close()

    def _check_budget(self) -> None:
        if self.spent_today_chf >= self.daily_budget_chf:
            raise BudgetExceededError(
                f"Daily LLM budget reached ({self.spent_today_chf} / {self.daily_budget_chf} CHF)"
            )

    def _compute_cost_chf(self, input_tokens: int, output_tokens: int) -> Decimal:
        raw_cost = (
            Decimal(input_tokens) * self.config.price_input_per_1m_chf
            + Decimal(output_tokens) * self.config.price_output_per_1m_chf
        ) / _ONE_MILLION
        return raw_cost.quantize(_COST_QUANTUM, rounding=ROUND_HALF_UP)

    def _post_completion(
        self,
        messages: list[dict[str, str]],
    ) -> tuple[str, LlmUsage]:
        # Budget zwingend vor jedem einzelnen HTTP-Aufruf prüfen.
        self._check_budget()

        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "response_format": {"type": "json_object"},
        }
        if self.config.temperature is not None:
            payload["temperature"] = self.config.temperature
        if self.config.extra_body:
            payload.update(self.config.extra_body)

        try:
            response = self._client.post(
                self._endpoint,
                headers=headers,
                json=payload,
            )
        except httpx.HTTPError as exc:
            raise LlmResponseError(
                f"LLM HTTP request failed for provider '{self.config.provider}': {type(exc).__name__}"
            ) from exc

        if response.status_code < 200 or response.status_code >= 300:
            detail = _extract_safe_error_detail(response, self.config.api_key)
            suffix = f" ({detail})" if detail else ""
            raise LlmResponseError(
                f"LLM endpoint returned HTTP {response.status_code} for provider "
                f"'{self.config.provider}'{suffix}"
            )

        try:
            body = response.json()
        except ValueError as exc:
            raise LlmResponseError("LLM endpoint returned non-JSON HTTP body") from exc

        if not isinstance(body, dict):
            raise LlmResponseError("LLM endpoint returned unexpected JSON root type")

        choices = body.get("choices")
        if not isinstance(choices, list) or not choices:
            raise LlmResponseError("LLM response missing choices")

        first_choice = choices[0]
        if not isinstance(first_choice, dict):
            raise LlmResponseError("LLM response choice is malformed")

        message = first_choice.get("message")
        if not isinstance(message, dict) or not isinstance(message.get("content"), str):
            raise LlmResponseError("LLM response missing text message content")

        raw_usage = body.get("usage")
        if isinstance(raw_usage, dict):
            input_tokens = int(raw_usage.get("prompt_tokens") or 0)
            output_tokens = int(raw_usage.get("completion_tokens") or 0)
        else:
            input_tokens = 0
            output_tokens = 0

        cost_chf = self._compute_cost_chf(input_tokens, output_tokens)
        self.spent_today_chf += cost_chf

        usage = LlmUsage(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost_chf=cost_chf,
        )
        return message["content"], usage

    def complete_structured(
        self,
        system_prompt: str,
        user_content: str,
        response_model: type[T],
    ) -> tuple[T, LlmUsage]:
        """Request a structured JSON completion with at most one automatic repair retry."""
        schema_json = json.dumps(
            response_model.model_json_schema(),
            ensure_ascii=False,
            separators=(",", ":"),
        )
        effective_system_prompt = (
            f"{system_prompt}\n\n"
            f"JSON-Schema für `{response_model.__name__}` (Feldnamen und Datentypen strikt einhalten):\n"
            f"{schema_json}"
        )
        messages = [
            {"role": "system", "content": effective_system_prompt},
            {"role": "user", "content": user_content},
        ]

        raw_content, total_usage = self._post_completion(messages)
        try:
            parsed = response_model.model_validate_json(
                _strip_markdown_fences(raw_content)
            )
            return parsed, total_usage
        except (ValidationError, ValueError) as first_error:
            repair_messages = [
                *messages,
                {"role": "assistant", "content": raw_content},
                {
                    "role": "user",
                    "content": (
                        f"Deine vorherige Antwort entsprach nicht dem JSON-Schema "
                        f"`{response_model.__name__}`.\n"
                        f"Validierungsfehler:\n{first_error}\n\n"
                        "Bitte korrigiere die Ausgabe und liefere ausschliesslich "
                        "gültiges JSON ohne zusätzlichen Text."
                    ),
                },
            ]

        repaired_content, repair_usage = self._post_completion(repair_messages)
        total_usage = total_usage + repair_usage
        try:
            parsed = response_model.model_validate_json(
                _strip_markdown_fences(repaired_content)
            )
            return parsed, total_usage
        except (ValidationError, ValueError) as second_error:
            raise LlmResponseError(
                f"LLM response remained invalid for {response_model.__name__} "
                f"after repair retry: {second_error}"
            ) from second_error
