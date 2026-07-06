"""Raw Playwright API — ping request."""

import pytest

from config.env import api_base_url


@pytest.mark.api
def test_ping_request(api_request) -> None:
  response = api_request.get(f"{api_base_url()}/ping")
  assert response.status == 201
