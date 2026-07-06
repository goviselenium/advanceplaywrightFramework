"""TTACart inventory / products page."""

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class InventoryPage(BasePage):
  PATH = "/playwright/ttacart/inventory.html"

  def __init__(self, page: Page) -> None:
    super().__init__(page, "InventoryPage")
    self._title: Locator = page.locator('[data-test="title"]')
    self._sort_dropdown: Locator = page.locator('[data-test="product-sort-container"]')
    self._items: Locator = page.locator('[data-test="inventory-item"]')
    self._item_names: Locator = page.locator('[data-test="inventory-item-name"]')
    self._item_prices: Locator = page.locator('[data-test="inventory-item-price"]')
    self._cart_link: Locator = page.locator('[data-test="shopping-cart-link"]')
    self._cart_badge: Locator = page.locator('[data-test="shopping-cart-badge"]')

  def open(self) -> None:
    self.goto(InventoryPage.PATH)
    self.assert_loaded()

  def assert_loaded(self) -> None:
    expect(self._title).to_have_text("Products")
    for _ in range(40):
      if self._items.count() > 3:
        return
      self.page.wait_for_timeout(250)
    assert self._items.count() > 3

  def product_names(self) -> list[str]:
    return self.el.get_all_texts(self._item_names)

  def _add_btn(self, item_id: str) -> Locator:
    return self.page.locator(f'[data-test="add-to-cart-{item_id}"]')

  def _remove_btn(self, item_id: str) -> Locator:
    return self.page.locator(f'[data-test="remove-{item_id}"]')

  def add_to_cart(self, item_id: str) -> None:
    self.el.click(self._add_btn(item_id))

  def remove_from_cart(self, item_id: str) -> None:
    self.el.click(self._remove_btn(item_id))

  def open_cart(self) -> None:
    self.el.click(self._cart_link)
    self.page.wait_for_load_state("domcontentloaded")

  def open_item(self, item_id: str) -> None:
    self.el.click(self.page.locator(f'[data-test="item-{item_id}-title-link"]'))
    self.page.wait_for_load_state("domcontentloaded")
