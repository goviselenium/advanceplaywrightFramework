"""Isolated APIRequestContext with custom headers."""

import pytest


@pytest.mark.api
def test_new_context_for_isolated_headers(playwright) -> None:
  ctx = playwright.request.new_context(
    base_url="https://gorest.in",
    extra_http_headers={"X-Trace-Id": "demo-123"},
    timeout=15_000,
  )
  try:
    ping = ctx.get("/public/v2/users/1001?page=1&per_page=10")
    assert ping.status == 200
  finally:
    ctx.dispose()
