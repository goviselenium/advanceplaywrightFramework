"""Raw Playwright API — serial CRUD flow."""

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

booking_flow_state: dict[str, int | str] = {}


@pytest.mark.api
@pytest.mark.p0
@pytest.mark.serial
@pytest.mark.order(1)
def test_tc1_create_token(api_request) -> None:
  base_url = api_base_url()
  with allure.step("Create token"):
    response = api_request.post(
      f"{base_url}/auth",
      headers=HEADERS,
      data={"username": "admin", "password": "password123"},
    )
    assert response.status == 200
    token = response.json()["token"]
    assert token
    booking_flow_state["token"] = token
    logger.info("Created auth token for CRUD flow")


@pytest.mark.api
@pytest.mark.p0
@pytest.mark.serial
@pytest.mark.order(2)
def test_tc2_create_booking(api_request) -> None:
  base_url = api_base_url()
  with allure.step("Create booking"):
    response = api_request.post(f"{base_url}/booking", headers=HEADERS, data=PAYLOAD)
    assert response.status == 200
    data = response.json()
    assert data["bookingid"]
    assert data["booking"]["firstname"] == PAYLOAD["firstname"]
    assert data["booking"]["lastname"] == PAYLOAD["lastname"]
    booking_flow_state["booking_id"] = data["bookingid"]
    logger.info(f"Created booking id for CRUD flow: {booking_flow_state['booking_id']}")


@pytest.mark.api
@pytest.mark.p0
@pytest.mark.serial
@pytest.mark.order(3)
def test_tc3_update_booking(api_request) -> None:
  base_url = api_base_url()
  token = booking_flow_state.get("token")
  booking_id = booking_flow_state.get("booking_id")
  if not token or not booking_id:
    pytest.fail("Create token and create booking tests must pass before update booking.")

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
