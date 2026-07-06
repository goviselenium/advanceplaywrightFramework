"""Raw Playwright API — POST create booking."""

import pytest

from config.env import api_base_url
from utils.logger import logger

PAYLOAD = {
  "firstname": "Jim",
  "lastname": "Brown",
  "totalprice": 111,
  "depositpaid": True,
  "bookingdates": {"checkin": "2018-01-01", "checkout": "2019-01-01"},
  "additionalneeds": "Breakfast",
}

HEADERS = {"Accept": "application/json", "Content-Type": "application/json"}


@pytest.mark.api
@pytest.mark.p0
def test_tc1_post_create_booking(api_request) -> None:
  base_url = api_base_url()
  response = api_request.post(f"{base_url}/booking", headers=HEADERS, data=PAYLOAD)
  assert response.status == 200
  data = response.json()
  assert data["bookingid"]
  assert data["booking"]["firstname"] == PAYLOAD["firstname"]
  assert data["booking"]["lastname"] == PAYLOAD["lastname"]
  logger.info(f"Created booking id: {data['bookingid']}")


@pytest.mark.api
@pytest.mark.p0
def test_tc1_post_create_booking_duplicate(api_request) -> None:
  base_url = api_base_url()
  response = api_request.post(f"{base_url}/booking", headers=HEADERS, data=PAYLOAD)
  assert response.status == 200
  data = response.json()
  assert data["bookingid"]
  assert data["booking"]["firstname"] == PAYLOAD["firstname"]
  assert data["booking"]["lastname"] == PAYLOAD["lastname"]
  logger.info(f"Created booking id: {data['bookingid']}")
