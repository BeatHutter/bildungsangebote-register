from __future__ import annotations

import math
import time
from collections.abc import Callable
from typing import Self
from urllib.parse import urlsplit

import httpx

RETRYABLE_STATUS_CODES: frozenset[int] = frozenset({429, 503})
MAX_RETRY_AFTER_SECONDS: float = 30.0


class RateLimitedHttpClient:
    """Polite synchronous HTTP client with per-host rate limiting and backoff retries."""

    def __init__(
        self,
        user_agent: str,
        min_delay_seconds: float = 1.0,
        max_retries: int = 2,
        connect_timeout: float = 10.0,
        read_timeout: float = 20.0,
        transport: httpx.BaseTransport | None = None,
        sleep_fn: Callable[[float], None] | None = None,
        clock_fn: Callable[[], float] | None = None,
    ) -> None:
        if min_delay_seconds < 0:
            raise ValueError("min_delay_seconds must be >= 0")
        if max_retries < 0:
            raise ValueError("max_retries must be >= 0")

        self.user_agent = user_agent
        self.min_delay_seconds = min_delay_seconds
        self.max_retries = max_retries
        self._sleep_fn = sleep_fn or time.sleep
        self._clock_fn = clock_fn or time.monotonic
        self._last_request_at: dict[str, float] = {}

        timeout = httpx.Timeout(
            timeout=read_timeout,
            connect=connect_timeout,
            read=read_timeout,
        )
        self._client = httpx.Client(
            headers={"User-Agent": user_agent},
            follow_redirects=True,
            timeout=timeout,
            transport=transport,
        )

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying HTTPX client and release connections."""
        self._client.close()

    def _wait_for_host_slot(self, host: str) -> None:
        if self.min_delay_seconds <= 0:
            return
        last_seen = self._last_request_at.get(host)
        if last_seen is None:
            return
        elapsed = self._clock_fn() - last_seen
        remaining = self.min_delay_seconds - elapsed
        if remaining > 0:
            self._sleep_fn(remaining)

    def _compute_retry_delay(self, response: httpx.Response, attempt: int) -> float:
        retry_after_raw = response.headers.get("Retry-After")
        if retry_after_raw is not None:
            try:
                parsed = float(retry_after_raw.strip())
            except ValueError:
                parsed = -1.0
            if math.isfinite(parsed) and parsed >= 0:
                return min(parsed, MAX_RETRY_AFTER_SECONDS)

        base = self.min_delay_seconds if self.min_delay_seconds > 0 else 1.0
        return base * (2**attempt)

    def _request(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """Send an HTTP request with per-host politeness delay and retries on 429/503."""
        host = urlsplit(url).netloc.lower()
        self._wait_for_host_slot(host)

        for attempt in range(self.max_retries + 1):
            try:
                response = self._client.request(method, url, headers=headers)
            finally:
                # Zeitstempel auch bei Netzwerkfehlern aktualisieren, damit der Host nicht überlastet wird.
                self._last_request_at[host] = self._clock_fn()

            if (
                response.status_code not in RETRYABLE_STATUS_CODES
                or attempt >= self.max_retries
            ):
                return response

            delay = self._compute_retry_delay(response, attempt)
            if delay > 0:
                self._sleep_fn(delay)

        raise RuntimeError("Unreachable retry loop exit")  # pragma: no cover

    def get(
        self,
        url: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """Fetch a URL with per-host politeness delay and retries on 429/503."""
        return self._request("GET", url, headers=headers)

    def head(
        self,
        url: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """Send a HEAD request with per-host politeness delay and retries on 429/503."""
        return self._request("HEAD", url, headers=headers)
