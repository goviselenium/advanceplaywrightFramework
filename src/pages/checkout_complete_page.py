"""TTACart checkout complete / order confirmation page."""

import re

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class CheckoutCompletePage(BasePage):
  PATH = "/playwright/ttacart/checkout-complete.html"

  def __init__(self, page: Page) -> None:
    super().__init__(page, "CheckoutCompletePage")
    self._title: Locator = page.locator('[data-test="title"]')
    self._complete_header: Locator = page.locator('[data-test="complete-header"]')
    self._complete_text: Locator = page.locator('[data-test="complete-text"]')
    self._back_home_button: Locator = page.locator('[data-test="back-to-products"]')

  def assert_loaded(self) -> None:
    expect(self.page).to_have_url(re.compile(r"checkout-complete(\.html)?$"))
    expect(self._title).to_contain_text("Checkout: Complete!")

  def assert_order_complete(self) -> None:
    self.assert_loaded()
    expect(self._complete_header).to_contain_text("Thank you for your order!")

  def confirmation_text(self) -> str:
    return self.el.get_text(self._complete_text)

  def back_home(self) -> None:
    self.el.click(self._back_home_button)
    self.page.wait_for_load_state("domcontentloaded")
