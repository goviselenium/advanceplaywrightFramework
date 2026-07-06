"""TTACart cart page."""

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class CartPage(BasePage):
  PATH = "/playwright/ttacart/cart.html"

  def __init__(self, page: Page) -> None:
    super().__init__(page, "CartPage")
    self._title: Locator = page.locator('[data-test="title"]')
    self._item_rows: Locator = page.locator('[data-test="inventory-item"]')
    self._item_names: Locator = page.locator('[data-test="inventory-item-name"]')
    self._continue_shopping_link: Locator = page.locator('[data-test="continue-shopping"]')
    self._checkout_button: Locator = page.locator('[data-test="checkout"]')

  def open(self) -> None:
    self.goto(CartPage.PATH)
    self.assert_loaded()

  def assert_loaded(self) -> None:
    expect(self._title).to_contain_text("Your Cart")

  def item_names_list(self) -> list[str]:
    return self.el.get_all_texts(self._item_names)

  def row_count(self) -> int:
    return self._item_rows.count()

  def remove(self, item_id: str) -> None:
    self.el.click(self.page.locator(f'[data-test="remove-{item_id}"]'))

  def continue_shopping(self) -> None:
    self.el.click(self._continue_shopping_link)
    self.page.wait_for_load_state("domcontentloaded")

  def checkout(self) -> None:
    self.el.click(self._checkout_button)
    self.page.wait_for_load_state("domcontentloaded")
