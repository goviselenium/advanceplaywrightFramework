"""Checkout step 2 — order overview with totals."""

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage
from utils.element_locator import parse_money


class CheckoutStepTwoPage(BasePage):
  PATH = "/playwright/ttacart/checkout-step-two.html"

  def __init__(self, page: Page) -> None:
    super().__init__(page, "CheckoutStepTwoPage")
    self._title: Locator = page.locator('[data-test="title"]')
    self._subtotal_label: Locator = page.locator('[data-test="subtotal-label"]')
    self._tax_label: Locator = page.locator('[data-test="tax-label"]')
    self._total_label: Locator = page.locator('[data-test="total-label"]')
    self._finish_button: Locator = page.locator('[data-test="finish"]')
    self._cancel_link: Locator = page.locator('[data-test="cancel"]')

  def assert_loaded(self) -> None:
    expect(self._title).to_contain_text("Overview")
    expect(self._subtotal_label).to_be_visible()

  def _parse_money(self, loc: Locator) -> float:
    raw = loc.text_content() or ""
    return parse_money(raw)

  def subtotal(self) -> float:
    return self._parse_money(self._subtotal_label)

  def tax(self) -> float:
    return self._parse_money(self._tax_label)

  def total(self) -> float:
    return self._parse_money(self._total_label)

  def finish(self) -> None:
    self.el.click(self._finish_button)
    self.page.wait_for_load_state("domcontentloaded")

  def cancel(self) -> None:
    self.el.click(self._cancel_link)
    self.page.wait_for_load_state("domcontentloaded")
