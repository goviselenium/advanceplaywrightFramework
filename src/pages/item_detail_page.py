"""TTACart product detail page."""

import re

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class ItemDetailPage(BasePage):
  PATH = "/playwright/ttacart/inventory-item"

  def __init__(self, page: Page) -> None:
    super().__init__(page, "ItemDetailPage")
    self._item_name: Locator = page.locator('[data-test="inventory-item-name"]')
    self._item_price: Locator = page.locator('[data-test="inventory-item-price"]')
    self._add_button: Locator = page.locator('[data-test="add-to-cart"]')
    self._remove_button: Locator = page.locator('[data-test="remove"]')
    self._back_button: Locator = page.locator('[data-test="back-to-products"]')

  def back(self) -> None:
    self.el.click(self._back_button)
    self.page.wait_for_load_state("domcontentloaded")

  def add_to_cart(self) -> None:
    self.el.click(self._add_button)

  def remove_from_cart(self) -> None:
    self.el.click(self._remove_button)

  def price(self) -> str:
    return self.el.get_text(self._item_price)

  def name(self) -> str:
    return self.el.get_text(self._item_name)

  def assert_loaded(self, item_id: str) -> None:
    expect(self.page).to_have_url(re.compile(rf"inventory-item(?:\.html)?\?id={item_id}"))
    expect(self._item_name).to_be_visible()

  def open_by_id(self, item_id: str) -> None:
    self.goto(f"{ItemDetailPage.PATH}?id={item_id}")
    self.assert_loaded(item_id)
