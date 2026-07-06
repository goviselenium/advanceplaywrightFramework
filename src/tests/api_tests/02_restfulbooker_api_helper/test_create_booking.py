"""Level 2 (ApiHelper) — POST create booking."""

import json

import allure
import pytest

from utils.api_helper import ApiHelper
from utils.logger import create_logger

log = create_logger("create-booking")

PAYLOAD = {
  "firstname": "Helper",
  "lastname": "Creator",
  "totalprice": 640,
  "depositpaid": False,
  "bookingdates": {"checkin": "2026-04-01", "checkout": "2026-04-10"},
  "additionalneeds": "Breakfast",
}


@pytest.mark.api
@pytest.mark.p0
@pytest.mark.regression
def test_post_booking_creates_and_echoes_back(api_request) -> None:
  api = ApiHelper(api_request)
  body: dict = {}

  with allure.step("POST /booking with a new booking payload"):
    log.info(
      f"Step 1: POST /booking for {PAYLOAD['firstname']} {PAYLOAD['lastname']} "
      f"(price {PAYLOAD['totalprice']})"
    )
    from config.env import api_base_url

    response = api.post(f"{api_base_url()}/booking", PAYLOAD)
    log.info(f"Step 1: server responded with status {response.status}")
    assert api.is_success(response)
    body = api.parse_json_response(response)
    allure.attach(
      json.dumps(body, indent=2),
      name="create-booking-response",
      attachment_type=allure.attachment_type.JSON,
    )

  with allure.step("Verify the created booking is echoed back"):
    log.info(f"Step 2: verifying booking id {body['bookingid']} echoes the payload")
    assert body["bookingid"] > 0
    assert body["booking"]["firstname"] == PAYLOAD["firstname"]
    assert body["booking"]["totalprice"] == PAYLOAD["totalprice"]
    log.info(f"Step 2: booking {body['bookingid']} verified OK")
