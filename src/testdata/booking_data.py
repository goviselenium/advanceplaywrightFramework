"""Faker-based Restful Booker payload factory."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from faker import Faker

fake = Faker()


def _iso_date(days_from_now: int) -> str:
  base = datetime(2026, 1, 1)
  return (base + timedelta(days=days_from_now)).strftime("%Y-%m-%d")


def build_booking(overrides: dict[str, Any] | None = None) -> dict[str, Any]:
  booking = {
    "firstname": fake.first_name(),
    "lastname": fake.last_name(),
    "totalprice": fake.random_int(min=100, max=1000),
    "depositpaid": fake.boolean(),
    "bookingdates": {
      "checkin": "2026-02-01",
      "checkout": _iso_date(30),
    },
    "additionalneeds": fake.random_element(["Breakfast", "Late checkout", "Extra bed"]),
  }
  if overrides:
    booking.update(overrides)
  return booking
