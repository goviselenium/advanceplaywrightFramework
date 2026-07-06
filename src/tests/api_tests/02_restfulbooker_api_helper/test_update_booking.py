"""Level 2 (ApiHelper) — PUT update booking."""

import pytest

from config.env import api_base_url
from utils.api_helper import ApiHelper

BASE = api_base_url()


@pytest.mark.api
@pytest.mark.p0
@pytest.mark.regression
def test_put_booking_replaces_with_cookie_token(api_request) -> None:
  api = ApiHelper(api_request)

  auth_res = api.post(f"{BASE}/auth", {"username": "admin", "password": "password123"})
  token = api.parse_json_response(auth_res)["token"]
  assert token

  created = api.post(
    f"{BASE}/booking",
    {
      "firstname": "Before",
      "lastname": "Helper",
      "totalprice": 100,
      "depositpaid": False,
      "bookingdates": {"checkin": "2026-05-01", "checkout": "2026-05-05"},
    },
  )
  booking_id = api.parse_json_response(created)["bookingid"]

  response = api.put(
    f"{BASE}/booking/{booking_id}",
    {
      "firstname": "After",
      "lastname": "Helper",
      "totalprice": 880,
      "depositpaid": True,
      "bookingdates": {"checkin": "2026-05-02", "checkout": "2026-05-09"},
      "additionalneeds": "Extra bed",
    },
    headers={"Cookie": f"token={token}"},
  )

  assert api.is_success(response)
  updated = api.parse_json_response(response)
  assert updated["firstname"] == "After"
  assert updated["totalprice"] == 880
