"""JSON Schema validation against POST /booking response."""

import json
from pathlib import Path

import allure
import pytest

from testdata.booking_data import build_booking
from utils.logger import create_logger
from utils.schema_validator import validate_schema

log = create_logger("schema-validation")

SCHEMA_PATH = (
  Path(__file__).resolve().parents[3] / "testdata" / "schemas" / "create-booking.schema.json"
)
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


@pytest.mark.api
@pytest.mark.p0
@pytest.mark.regression
def test_validates_create_booking_contract(booking_api) -> None:
  with allure.step("Static sample matches the schema"):
    sample = {
      "bookingid": 3177,
      "booking": {
        "firstname": "Jim",
        "lastname": "Brown",
        "totalprice": 111,
        "depositpaid": True,
        "bookingdates": {"checkin": "2018-01-01", "checkout": "2019-01-01"},
        "additionalneeds": "Breakfast",
      },
    }
    result = validate_schema(SCHEMA, sample)
    log.info(f"Step 1: static sample valid={result.valid}")
    assert result.valid, result.error_text

  with allure.step("Live POST /booking response matches the schema"):
    body = booking_api.create_booking(build_booking({"firstname": "Schema"}))
    result = validate_schema(SCHEMA, body)
    log.info(f"Step 2: live booking {body['bookingid']} valid={result.valid}")
    allure.attach(
      json.dumps(body, indent=2),
      name="validated-response",
      attachment_type=allure.attachment_type.JSON,
    )
    assert result.valid, result.error_text

  with allure.step("Invalid object is rejected by the schema"):
    broken = {
      "bookingid": "not-a-number",
      "booking": {
        "firstname": "Jim",
        "totalprice": 111,
        "depositpaid": True,
        "bookingdates": {"checkin": "nope", "checkout": "2019-01-01"},
      },
    }
    result = validate_schema(SCHEMA, broken)
    log.info(f"Step 3: broken object valid={result.valid}, {len(result.errors)} errors")
    assert not result.valid
    assert len(result.errors) > 0
