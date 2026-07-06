"""Level 3 — Booking lifecycle with fixtures."""

import json

import allure
import pytest

from testdata.booking_data import build_booking
from utils.logger import create_logger

log = create_logger("booking-crud")

booking_id: int = 0


@pytest.mark.api
@pytest.mark.e2e
@pytest.mark.p0
@pytest.mark.serial
@pytest.mark.order(10)
def test_create_a_booking(booking_api) -> None:
  global booking_id
  payload = build_booking({"firstname": "E2E", "lastname": "Journey"})

  with allure.step("POST /booking with a generated payload"):
    log.info(f"Step 1: creating booking for {payload['firstname']} {payload['lastname']}")
    result = booking_api.create_booking(payload)
    booking_id = result["bookingid"]
    log.info(f"Step 1: created booking id {booking_id}")
    assert booking_id > 0
    assert result["booking"]["firstname"] == "E2E"
    allure.attach(
      json.dumps(result, indent=2),
      name="created-booking",
      attachment_type=allure.attachment_type.JSON,
    )


@pytest.mark.api
@pytest.mark.e2e
@pytest.mark.p0
@pytest.mark.serial
@pytest.mark.order(11)
def test_update_the_booking(booking_api, booker_token) -> None:
  with allure.step("PUT /booking/{id} with the fixture token"):
    log.info(f"Step 1: updating booking {booking_id} using fixture token")
    updated = booking_api.update_booking(
      booking_id,
      build_booking({"firstname": "E2E", "lastname": "Updated", "totalprice": 950}),
      booker_token,
    )
    assert updated["lastname"] == "Updated"
    assert updated["totalprice"] == 950
    allure.attach(
      json.dumps(updated, indent=2),
      name="updated-booking",
      attachment_type=allure.attachment_type.JSON,
    )

  with allure.step("GET /booking/{id} to confirm the change persisted"):
    log.info(f"Step 2: reading booking {booking_id} back to verify persistence")
    fetched = booking_api.get_booking(booking_id)
    assert fetched["lastname"] == "Updated"
    log.info(f"Step 2: booking {booking_id} confirmed as Updated")


@pytest.mark.api
@pytest.mark.e2e
@pytest.mark.p0
@pytest.mark.serial
@pytest.mark.order(12)
def test_delete_the_booking(booking_api, booker_token) -> None:
  with allure.step("DELETE /booking/{id} with the fixture token"):
    log.info(f"Step 1: deleting booking {booking_id}")
    status = booking_api.delete_booking(booking_id, booker_token)
    log.info(f"Step 1: DELETE responded with status {status}")
    assert status == 201

  with allure.step("GET /booking/{id} should now 404"):
    log.info(f"Step 2: confirming booking {booking_id} is gone (expect 404)")
    ghost = booking_api.get_booking_response(booking_id)
    assert ghost.status == 404
    log.info(f"Step 2: booking {booking_id} returns 404 as expected")
