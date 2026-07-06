"""Checkout step 1 — guest details form."""

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage
from utils.data_generator import CheckoutCustomer


class CheckoutStepOnePage(BasePage):
  PATH = "/playwright/ttacart/checkout-step-one.html"

  def __init__(self, page: Page) -> None:
    super().__init__(page, "CheckoutStepOnePage")
    self._title: Locator = page.locator('[data-test="title"]')
    self._first_name_input: Locator = page.locator('[data-test="firstName"]')
    self._last_name_input: Locator = page.locator('[data-test="lastName"]')
    self._postal_code_input: Locator = page.locator('[data-test="postalCode"]')
    self._continue_button: Locator = page.locator('[data-test="continue"]')
    self._cancel_button: Locator = page.locator('[data-test="cancel"]')
    self._error_box: Locator = page.locator('[data-test="error"]')

  def assert_loaded(self) -> None:
    expect(self._title).to_contain_text("Checkout")
    expect(self._first_name_input).to_be_visible()

  def fill_guest(self, guest: CheckoutCustomer) -> None:
    self.el.fill(self._first_name_input, guest.firstName)
    self.el.fill(self._last_name_input, guest.lastName)
    self.el.fill(self._postal_code_input, guest.postalCode)

  def continue_checkout(self) -> None:
    self.el.click(self._continue_button)

  def cancel(self) -> None:
    self.el.click(self._cancel_button)
    self.page.wait_for_load_state("domcontentloaded")

  def expect_error_contains(self, text: str) -> None:
    expect(self._error_box).to_be_visible()
    expect(self._error_box).to_contain_text(text)

  def first_name_value(self) -> str:
    return self.el.get_value(self._first_name_input)
