"""Raw Playwright API — PUT update booking."""

import allure
import pytest

from config.env import api_base_url
from utils.logger import logger

PAYLOAD = {
  "firstname": "Pramod",
  "lastname": "Dutta",
  "totalprice": 111,
  "depositpaid": True,
  "bookingdates": {"checkin": "2018-01-01", "checkout": "2019-01-01"},
  "additionalneeds": "Breakfast",
}

HEADERS = {"Accept": "application/json", "Content-Type": "application/json"}


@pytest.mark.api
@pytest.mark.p0
def test_tc2_put_update_booking(api_request) -> None:
  base_url = api_base_url()
  token = ""
  booking_id = 0

  with allure.step("Create auth token"):
    response = api_request.post(
      f"{base_url}/auth",
      headers=HEADERS,
      data={"username": "admin", "password": "password123"},
    )
    assert response.status == 200
    token = response.json()["token"]
    assert token
    logger.info("Created auth token for PUT booking flow")

  with allure.step("Create booking to update"):
    response = api_request.post(f"{base_url}/booking", headers=HEADERS, data=PAYLOAD)
    assert response.status == 200
    booking_id = response.json()["bookingid"]
    assert booking_id
    logger.info(f"Created booking id for update: {booking_id}")

  with allure.step("Update booking"):
    response = api_request.put(
      f"{base_url}/booking/{booking_id}",
      headers={**HEADERS, "Cookie": f"token={token}"},
      data=PAYLOAD,
    )
    assert response.status == 200
    data = response.json()
    assert data["firstname"] == PAYLOAD["firstname"]
    assert data["lastname"] == PAYLOAD["lastname"]
    logger.info(f"Updated booking id {booking_id}: {data['firstname']} {data['lastname']}")
