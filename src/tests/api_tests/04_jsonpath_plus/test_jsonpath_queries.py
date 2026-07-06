"""JSONPath queries on booking API responses."""

import pytest
from jsonpath_ng.ext import parse

from testdata.booking_data import build_booking

booking_id: int = 0


@pytest.mark.api
@pytest.mark.e2e
@pytest.mark.p0
@pytest.mark.serial
@pytest.mark.order(20)
def test_create_booking_and_read_fields_with_jsonpath(booking_api) -> None:
  global booking_id
  payload = build_booking(
    {"firstname": "Json", "lastname": "Path", "totalprice": 777, "additionalneeds": "Breakfast"}
  )
  body = booking_api.create_booking(payload)
  booking_id = body["bookingid"]

  firstname = parse("$.booking.firstname").find(body)[0].value
  assert firstname == "Json"

  checkin = parse("$.booking.bookingdates.checkin").find(body)[0].value
  assert checkin == "2026-02-01"

  booking_id_val = parse("$.bookingid").find(body)[0].value
  assert booking_id_val > 0


@pytest.mark.api
@pytest.mark.e2e
@pytest.mark.p0
@pytest.mark.serial
@pytest.mark.order(21)
def test_wildcard_and_recursive_descent_queries(booking_api) -> None:
  body = booking_api.create_booking(
    build_booking({"firstname": "Wild", "lastname": "Card", "totalprice": 540})
  )

  all_booking_values = [m.value for m in parse("$.booking.*").find(body)]
  assert "Wild" in all_booking_values
  assert 540 in all_booking_values

  prices = [m.value for m in parse("$..totalprice").find(body)]
  assert prices == [540]

  dates = parse("$..bookingdates").find(body)[0].value
  assert "checkin" in dates
  assert "checkout" in dates


@pytest.mark.api
@pytest.mark.e2e
@pytest.mark.p0
@pytest.mark.serial
@pytest.mark.order(22)
def test_array_queries_on_get_booking(booking_api) -> None:
  booking_list = booking_api.get_all_bookings()
  assert isinstance(booking_list, list)

  first_id = parse("$[0].bookingid").find(booking_list)[0].value
  assert isinstance(first_id, int)

  last_id = parse("$[-1:].bookingid").find(booking_list)[0].value
  assert isinstance(last_id, int)

  all_ids = [m.value for m in parse("$[*].bookingid").find(booking_list)]
  assert len(all_ids) == len(booking_list)
  assert all(isinstance(n, int) for n in all_ids)

  positives = [m.value for m in parse("$[?(@.bookingid > 0)]").find(booking_list)]
  assert len(positives) == len(booking_list)
  assert all(o["bookingid"] > 0 for o in positives)


@pytest.mark.api
@pytest.mark.e2e
@pytest.mark.p0
@pytest.mark.serial
@pytest.mark.order(23)
def test_cleanup_booking(booking_api, booker_token) -> None:
  status = booking_api.delete_booking(booking_id, booker_token)
  assert status == 201
