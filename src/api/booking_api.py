"""Typed Restful Booker API client."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from playwright.sync_api import APIResponse

from config.env import api_base_url
from utils.api_helper import ApiContext, ApiHelper

JSON_HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}


@dataclass
class BookingDates:
  checkin: str
  checkout: str


@dataclass
class Booking:
  firstname: str
  lastname: str
  totalprice: int
  depositpaid: bool
  bookingdates: BookingDates | dict[str, str]
  additionalneeds: str | None = None


@dataclass
class CreateBookingResponse:
  bookingid: int
  booking: dict[str, Any]


@dataclass
class BookingId:
  bookingid: int


class BookingApi:
  def __init__(self, context: ApiContext, base_url: str | None = None) -> None:
    self._api = ApiHelper(context)
    self._base_url = base_url or api_base_url()

  def _auth_headers(self, token: str) -> dict[str, str]:
    return {**JSON_HEADERS, "Cookie": f"token={token}"}

  def get_all_bookings(self, filters: dict[str, str] | None = None) -> list[dict[str, Any]]:
    response = self._api.get(f"{self._base_url}/booking", params=filters)
    if not self._api.is_success(response):
      raise RuntimeError(f"[BookingApi] GET /booking failed: {response.status}")
    return self._api.parse_json_response(response)

  def get_booking(self, booking_id: int) -> dict[str, Any]:
    response = self.get_booking_response(booking_id)
    if not self._api.is_success(response):
      raise RuntimeError(f"[BookingApi] GET /booking/{booking_id} failed: {response.status}")
    return self._api.parse_json_response(response)

  def get_booking_response(self, booking_id: int) -> APIResponse:
    return self._api.get(f"{self._base_url}/booking/{booking_id}")

  def auth(self, username: str = "admin", password: str = "password123") -> str:
    response = self._api.post(
      f"{self._base_url}/auth", {"username": username, "password": password}, headers=JSON_HEADERS
    )
    if not self._api.is_success(response):
      raise RuntimeError(f"[BookingApi] POST /auth failed: {response.status}")
    body = self._api.parse_json_response(response)
    token = body.get("token")
    if not token:
      reason = body.get("reason", "unknown")
      raise RuntimeError(f"[BookingApi] /auth returned no token. Reason: {reason}")
    return token

  def create_booking(self, payload: dict[str, Any] | Booking) -> dict[str, Any]:
    data = payload.__dict__ if isinstance(payload, Booking) else payload
    if isinstance(data.get("bookingdates"), BookingDates):
      data = {**data, "bookingdates": data["bookingdates"].__dict__}
    response = self._api.post(f"{self._base_url}/booking", data, headers=JSON_HEADERS)
    if not self._api.is_success(response):
      raise RuntimeError(f"[BookingApi] POST /booking failed: {response.status}")
    return self._api.parse_json_response(response)

  def update_booking(
    self, booking_id: int, payload: dict[str, Any] | Booking, token: str
  ) -> dict[str, Any]:
    data = payload.__dict__ if isinstance(payload, Booking) else payload
    if isinstance(data.get("bookingdates"), BookingDates):
      data = {**data, "bookingdates": data["bookingdates"].__dict__}
    response = self._api.put(
      f"{self._base_url}/booking/{booking_id}", data, headers=self._auth_headers(token)
    )
    if not self._api.is_success(response):
      raise RuntimeError(f"[BookingApi] PUT /booking/{booking_id} failed: {response.status}")
    return self._api.parse_json_response(response)

  def patch_booking(
    self, booking_id: int, partial: dict[str, Any], token: str
  ) -> dict[str, Any]:
    response = self._api.patch(
      f"{self._base_url}/booking/{booking_id}", partial, headers=self._auth_headers(token)
    )
    if not self._api.is_success(response):
      raise RuntimeError(f"[BookingApi] PATCH /booking/{booking_id} failed: {response.status}")
    return self._api.parse_json_response(response)

  def delete_booking(self, booking_id: int, token: str) -> int:
    response = self._api.delete(
      f"{self._base_url}/booking/{booking_id}", headers=self._auth_headers(token)
    )
    return response.status
