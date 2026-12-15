from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx
from pydantic import BaseModel

from register.http_client import RateLimitedHttpClient
from register.models import Source, SourceStatus, TosStatus


class LegalCheckResult(BaseModel):
    """Outcome of a pre-fetch legal and robots.txt compliance check."""

    allowed: bool
    reason: str
    ai_crawler_blocked: bool = False
    robots_txt_status: str = "allowed"


@dataclass(frozen=True)
class _CachedRobotsOutcome:
    """Per-origin cached robots.txt result (parsed rules or static outcome)."""

    static_result: LegalCheckResult | None = None
    parser: RobotFileParser | None = None
    explicit_agents: frozenset[str] = frozenset()


def _extract_explicit_user_agents(lines: Sequence[str]) -> frozenset[str]:
    """Return lowercase non-wildcard User-agent tokens declared in robots.txt."""
    agents: set[str] = set()
    for raw_line in lines:
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        if key.strip().lower() == "user-agent":
            token = value.strip().lower()
            if token and token != "*":
                agents.add(token)
    return frozenset(agents)


def _has_explicit_rule(agent: str, explicit_agents: frozenset[str]) -> bool:
    """Check whether robots.txt declares a non-wildcard rule matching agent."""
    product_token = agent.split("/", 1)[0].strip().lower()
    if not product_token:
        return False
    return any(declared in product_token for declared in explicit_agents)


class LegalGuard:
    """Enforces source blocklists, AI-crawler robots.txt blocks, and RFC 9309."""

    def __init__(
        self,
        http_client: RateLimitedHttpClient,
        user_agent: str,
        ai_crawler_user_agents: Sequence[str],
    ) -> None:
        self.http_client = http_client
        self.user_agent = user_agent
        self.ai_crawler_user_agents = tuple(ai_crawler_user_agents)
        self._cache: dict[str, _CachedRobotsOutcome] = {}

    def check_source(self, source: Source) -> LegalCheckResult:
        """Check source metadata first (0 HTTP calls), then check its URL."""
        if (
            source.tos_status == TosStatus.BLOCKED
            or source.ai_crawler_blocked
            or source.status in (SourceStatus.BLOCKED, SourceStatus.EXCLUDED)
        ):
            return LegalCheckResult(
                allowed=False,
                reason="source_blocked",
                ai_crawler_blocked=bool(source.ai_crawler_blocked),
                robots_txt_status="source_blocked",
            )
        return self.check_url(source.url)

    def _fetch_robots_for_origin(self, origin: str) -> _CachedRobotsOutcome:
        cached = self._cache.get(origin)
        if cached is not None:
            return cached

        robots_url = f"{origin}/robots.txt"
        try:
            response = self.http_client.get(robots_url)
        except httpx.HTTPError:
            outcome = _CachedRobotsOutcome(
                static_result=LegalCheckResult(
                    allowed=False,
                    reason="robots_fetch_error",
                    ai_crawler_blocked=False,
                    robots_txt_status="fetch_error",
                )
            )
            self._cache[origin] = outcome
            return outcome

        status = response.status_code
        if status == 429 or status >= 500 or status < 200 or (300 <= status < 400):
            outcome = _CachedRobotsOutcome(
                static_result=LegalCheckResult(
                    allowed=False,
                    reason="robots_fetch_error",
                    ai_crawler_blocked=False,
                    robots_txt_status="fetch_error",
                )
            )
            self._cache[origin] = outcome
            return outcome

        if 400 <= status < 500:
            # RFC 9309: 4xx (ausser 429) bedeutet, dass keine robots.txt-Einschränkungen gelten.
            outcome = _CachedRobotsOutcome(
                static_result=LegalCheckResult(
                    allowed=True,
                    reason="robots_unavailable_4xx",
                    ai_crawler_blocked=False,
                    robots_txt_status="robots_unavailable_4xx",
                )
            )
            self._cache[origin] = outcome
            return outcome

        lines = response.text.lstrip("\ufeff").splitlines()
        parser = RobotFileParser()
        parser.set_url(robots_url)
        parser.parse(lines)

        outcome = _CachedRobotsOutcome(
            parser=parser,
            explicit_agents=_extract_explicit_user_agents(lines),
        )
        self._cache[origin] = outcome
        return outcome

    def check_url(self, url: str) -> LegalCheckResult:
        """Check robots.txt rules for a target URL with per-origin caching."""
        parsed = urlsplit(url)
        scheme = parsed.scheme.lower()
        netloc = parsed.netloc.lower()
        if scheme not in {"http", "https"} or not netloc:
            return LegalCheckResult(
                allowed=False,
                reason="robots_fetch_error",
                ai_crawler_blocked=False,
                robots_txt_status="fetch_error",
            )

        origin = f"{scheme}://{netloc}"
        outcome = self._fetch_robots_for_origin(origin)
        if outcome.static_result is not None:
            return outcome.static_result

        parser = outcome.parser
        if parser is None:
            return LegalCheckResult(
                allowed=False,
                reason="robots_fetch_error",
                ai_crawler_blocked=False,
                robots_txt_status="fetch_error",
            )

        # KI-Crawler-Sperren nur dann als AI-Block werten, wenn sie explizit adressiert sind,
        # damit allgemeine Wildcard-Disallows weiterhin sauber als robots_path_disallowed gelten.
        for ai_agent in self.ai_crawler_user_agents:
            if _has_explicit_rule(ai_agent, outcome.explicit_agents) and not parser.can_fetch(
                ai_agent, url
            ):
                return LegalCheckResult(
                    allowed=False,
                    reason="robots_ai_crawler_blocked",
                    ai_crawler_blocked=True,
                    robots_txt_status="ai_crawler_blocked",
                )

        if not parser.can_fetch(self.user_agent, url):
            return LegalCheckResult(
                allowed=False,
                reason="robots_path_disallowed",
                ai_crawler_blocked=False,
                robots_txt_status="partial_block",
            )

        return LegalCheckResult(
            allowed=True,
            reason="allowed",
            ai_crawler_blocked=False,
            robots_txt_status="allowed",
        )
