"""Root pytest configuration — env, Playwright settings, and shared fixtures."""

from __future__ import annotations

import os

import pytest
from playwright.sync_api import APIRequestContext, Page

from api.booking_api import BookingApi
from config.env import api_base_url, resolve_base_url
from pages.cart_page import CartPage
from pages.checkout_complete_page import CheckoutCompletePage
from pages.checkout_step_one_page import CheckoutStepOnePage
from pages.checkout_step_two_page import CheckoutStepTwoPage
from pages.inventory_page import InventoryPage
from pages.item_detail_page import ItemDetailPage
from pages.login_page import LoginPage


@pytest.fixture(scope="session")
def browser_type_launch_args() -> dict:
  return {"headless": os.getenv("HEADED") != "1"}


@pytest.fixture(scope="session")
def browser_context_args(base_url: str) -> dict:
  return {
    "base_url": base_url,
    "extra_http_headers": {
      "Accept": "application/json",
      "Content-Type": "application/json",
    },
  }


@pytest.fixture(scope="session")
def base_url() -> str:
  return resolve_base_url()


@pytest.fixture(scope="session")
def api_request_context(playwright, base_url) -> APIRequestContext:
  """API-only request context for Restful Booker tests."""
  ctx = playwright.request.new_context(
    base_url=api_base_url(),
    extra_http_headers={
      "Accept": "application/json",
      "Content-Type": "application/json",
    },
  )
  yield ctx
  ctx.dispose()


# ---------- UI page object fixtures (test-base equivalent) ----------


@pytest.fixture
def login_page(page: Page) -> LoginPage:
  return LoginPage(page)


@pytest.fixture
def inventory_page(page: Page) -> InventoryPage:
  return InventoryPage(page)


@pytest.fixture
def item_detail_page(page: Page) -> ItemDetailPage:
  return ItemDetailPage(page)


@pytest.fixture
def cart_page(page: Page) -> CartPage:
  return CartPage(page)


@pytest.fixture
def checkout_step_one_page(page: Page) -> CheckoutStepOnePage:
  return CheckoutStepOnePage(page)


@pytest.fixture
def checkout_step_two_page(page: Page) -> CheckoutStepTwoPage:
  return CheckoutStepTwoPage(page)


@pytest.fixture
def checkout_complete_page(page: Page) -> CheckoutCompletePage:
  return CheckoutCompletePage(page)


# ---------- API fixtures (booker.fixture equivalent) ----------


@pytest.fixture
def api_request(api_request_context: APIRequestContext) -> APIRequestContext:
  """Restful Booker API request context (alias to avoid pytest's reserved `request`)."""
  return api_request_context


@pytest.fixture
def booking_api(api_request: APIRequestContext) -> BookingApi:
  return BookingApi(api_request)


@pytest.fixture
def booker_token(booking_api: BookingApi) -> str:
  return booking_api.auth()
