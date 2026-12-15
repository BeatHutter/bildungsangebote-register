import httpx
import pytest

from register.http_client import RateLimitedHttpClient
from register.legal_guard import LegalGuard
from register.models import Source, SourceStatus, TosStatus

AI_CRAWLER_USER_AGENTS = ("GPTBot", "ClaudeBot", "Google-Extended", "CCBot")


def _make_source(
    *,
    url: str = "https://example.org/angebote",
    status: SourceStatus = SourceStatus.ACTIVE,
    tos_status: TosStatus = TosStatus.UNCHECKED,
    ai_crawler_blocked: bool = False,
) -> Source:
    return Source(
        url=url,
        status=status,
        tos_status=tos_status,
        ai_crawler_blocked=ai_crawler_blocked,
    )


def test_legal_guard_rfc9309_and_ai_crawler_rules():
    requested_urls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        requested_urls.append(url)
        host = request.url.host
        if host == "ai-blocked.example":
            return httpx.Response(
                200,
                text="User-agent: GPTBot\nDisallow: /\n\nUser-agent: *\nAllow: /\n",
            )
        if host == "partial.example":
            return httpx.Response(
                200,
                text="User-agent: *\nDisallow: /detail/\n",
            )
        if host == "forbid-robots.example":
            return httpx.Response(403, text="Forbidden")
        if host == "missing-robots.example":
            return httpx.Response(404, text="Not Found")
        if host == "gone-robots.example":
            return httpx.Response(410, text="Gone")
        if host == "rate-limited.example":
            return httpx.Response(429, text="Too Many Requests")
        if host == "server-error.example":
            return httpx.Response(500, text="Internal Server Error")
        if host == "timeout.example":
            raise httpx.ReadTimeout("timed out", request=request)
        if host == "bom-ai.example":
            return httpx.Response(
                200,
                text="\ufeffUser-agent: ClaudeBot\nDisallow: /\n",
            )
        return httpx.Response(200, text="User-agent: *\nAllow: /\n")

    sleeps: list[float] = []
    clock = [0.0]

    def fake_sleep(seconds: float) -> None:
        sleeps.append(seconds)
        clock[0] += seconds

    with RateLimitedHttpClient(
        user_agent="BildungsangeboteRegisterBot/0.1",
        min_delay_seconds=0.0,
        max_retries=0,
        transport=httpx.MockTransport(handler),
        sleep_fn=fake_sleep,
        clock_fn=lambda: clock[0],
    ) as client:
        guard = LegalGuard(
            http_client=client,
            user_agent="BildungsangeboteRegisterBot/0.1",
            ai_crawler_user_agents=AI_CRAWLER_USER_AGENTS,
        )

        # Rule 1: blocked sources short-circuit with 0 HTTP calls.
        for blocked_source, expected_ai in [
            (_make_source(tos_status=TosStatus.BLOCKED), False),
            (_make_source(ai_crawler_blocked=True), True),
            (_make_source(status=SourceStatus.EXCLUDED), False),
            (_make_source(status=SourceStatus.BLOCKED), False),
        ]:
            result = guard.check_source(blocked_source)
            assert result.allowed is False
            assert result.reason == "source_blocked"
            assert result.robots_txt_status == "source_blocked"
            assert result.ai_crawler_blocked is expected_ai
        assert requested_urls == []

        # AI crawler explicitly disallowed (GPTBot).
        ai_result = guard.check_url("https://ai-blocked.example/kurse")
        assert ai_result.allowed is False
        assert ai_result.reason == "robots_ai_crawler_blocked"
        assert ai_result.ai_crawler_blocked is True
        assert ai_result.robots_txt_status == "ai_crawler_blocked"

        # UTF-8 BOM before User-agent: ClaudeBot is still parsed and blocked.
        bom_result = guard.check_url("https://bom-ai.example/kurse")
        assert bom_result.allowed is False
        assert bom_result.reason == "robots_ai_crawler_blocked"
        assert bom_result.ai_crawler_blocked is True
        assert bom_result.robots_txt_status == "ai_crawler_blocked"

        # Wildcard disallow on /detail/: root allowed, /detail/123 disallowed (not AI-specific).
        root_result = guard.check_url("https://partial.example/")
        assert root_result.allowed is True
        assert root_result.reason == "allowed"
        assert root_result.ai_crawler_blocked is False
        assert root_result.robots_txt_status == "allowed"

        detail_result = guard.check_url("https://partial.example/detail/123")
        assert detail_result.allowed is False
        assert detail_result.reason == "robots_path_disallowed"
        assert detail_result.ai_crawler_blocked is False
        assert detail_result.robots_txt_status == "partial_block"

        # Per-host cache: checking two URLs on partial.example (even mixed case) fetched robots.txt once.
        root_again = guard.check_url("https://PARTIAL.EXAMPLE/angebote")
        assert root_again.allowed is True
        assert requested_urls.count("https://partial.example/robots.txt") == 1

        # RFC 9309: HTTP 403, 404, 410 -> allowed with robots_unavailable_4xx.
        for host in (
            "forbid-robots.example",
            "missing-robots.example",
            "gone-robots.example",
        ):
            res = guard.check_url(f"https://{host}/start")
            assert res.allowed is True
            assert res.reason == "robots_unavailable_4xx"
            assert res.ai_crawler_blocked is False
            assert res.robots_txt_status == "robots_unavailable_4xx"
            # Cached on second call to same host.
            res2 = guard.check_url(f"https://{host}/other")
            assert res2.allowed is True
            assert requested_urls.count(f"https://{host}/robots.txt") == 1

        # Conservative abort: HTTP 429, 500, and timeout -> allowed=False, robots_fetch_error.
        for host in (
            "rate-limited.example",
            "server-error.example",
            "timeout.example",
        ):
            res = guard.check_url(f"https://{host}/start")
            assert res.allowed is False
            assert res.reason == "robots_fetch_error"
            assert res.ai_crawler_blocked is False
            assert res.robots_txt_status == "fetch_error"
            # Cached error outcome avoids re-fetching robots.txt.
            res2 = guard.check_url(f"https://{host}/second")
            assert res2.allowed is False
            assert requested_urls.count(f"https://{host}/robots.txt") == 1

        # Source delegation works when source is active and unblocked.
        ok_source = _make_source(url="https://allowed.example/angebote")
        ok_res = guard.check_source(ok_source)
        assert ok_res.allowed is True
        assert ok_res.reason == "allowed"
        assert ok_res.robots_txt_status == "allowed"


def test_rate_limited_http_client_retries_429_and_enforces_host_delay():
    attempts: dict[str, int] = {}
    captured_user_agents: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured_user_agents.append(request.headers.get("User-Agent", ""))
        path = request.url.path
        attempts[path] = attempts.get(path, 0) + 1

        if path == "/retry-429":
            if attempts[path] == 1:
                return httpx.Response(429, headers={"Retry-After": "3"}, text="slow down")
            if attempts[path] == 2:
                return httpx.Response(429, text="still busy")
            return httpx.Response(200, text="recovered")

        if path == "/always-503":
            return httpx.Response(503, text="service unavailable")

        if path == "/retry-non-numeric":
            if attempts[path] == 1:
                return httpx.Response(
                    503,
                    headers={"Retry-After": "Wed, 21 Oct 2026 07:28:00 GMT"},
                    text="maintenance",
                )
            return httpx.Response(200, text="ok-after-date-header")

        if path == "/retry-huge-after":
            if attempts[path] == 1:
                return httpx.Response(
                    429,
                    headers={"Retry-After": "86400"},
                    text="come back tomorrow",
                )
            return httpx.Response(200, text="ok-after-capped-retry")

        return httpx.Response(200, text=f"ok:{request.url.host}{path}")

    now = [100.0]
    sleeps: list[float] = []

    def fake_sleep(seconds: float) -> None:
        sleeps.append(seconds)
        now[0] += seconds

    with RateLimitedHttpClient(
        user_agent="BildungsangeboteRegisterBot/0.1",
        min_delay_seconds=1.5,
        max_retries=2,
        transport=httpx.MockTransport(handler),
        sleep_fn=fake_sleep,
        clock_fn=lambda: now[0],
    ) as client:
        # First request to host A -> no sleep.
        resp1 = client.get("https://host-a.example/page-1")
        assert resp1.status_code == 200
        assert sleeps == []

        # Request to host B immediately after -> different host, no sleep.
        resp_b = client.get("https://host-b.example/page-1")
        assert resp_b.status_code == 200
        assert sleeps == []

        # Second request to host A (uppercase netloc) after 0.5s -> sleeps remaining 1.0s.
        now[0] += 0.5
        resp2 = client.get("https://HOST-A.EXAMPLE/page-2")
        assert resp2.status_code == 200
        assert sleeps == [pytest.approx(1.0)]

        # Retry on 429: first retry honors Retry-After=3, second uses exponential backoff (1.5 * 2**1 = 3.0).
        sleeps.clear()
        now[0] += 10.0  # past min_delay_seconds so attempt 0 needs no host sleep
        resp_retry = client.get("https://host-a.example/retry-429")
        assert resp_retry.status_code == 200
        assert resp_retry.text == "recovered"
        assert attempts["/retry-429"] == 3
        assert sleeps == [pytest.approx(3.0), pytest.approx(3.0)]

        # 503 retries up to max_retries (2 retries = 3 total attempts) and returns final 503.
        sleeps.clear()
        now[0] += 10.0
        resp_503 = client.get("https://host-c.example/always-503")
        assert resp_503.status_code == 503
        assert attempts["/always-503"] == 3
        assert sleeps == [pytest.approx(1.5), pytest.approx(3.0)]

        # Non-numeric Retry-After falls back to exponential backoff.
        sleeps.clear()
        now[0] += 10.0
        resp_date = client.get("https://host-d.example/retry-non-numeric")
        assert resp_date.status_code == 200
        assert resp_date.text == "ok-after-date-header"
        assert sleeps == [pytest.approx(1.5)]

        # Excessive numeric Retry-After (e.g. 86400s) is capped at 30.0s.
        sleeps.clear()
        now[0] += 10.0
        resp_huge = client.get("https://host-e.example/retry-huge-after")
        assert resp_huge.status_code == 200
        assert resp_huge.text == "ok-after-capped-retry"
        assert sleeps == [pytest.approx(30.0)]

    assert all(ua == "BildungsangeboteRegisterBot/0.1" for ua in captured_user_agents)
