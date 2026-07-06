"""TTACart login screen."""

import re

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class LoginPage(BasePage):
  PATH = "/playwright/ttacart/index.html"

  def __init__(self, page: Page) -> None:
    super().__init__(page, "LoginPage")
    self._username_input: Locator = page.locator('[data-test="username"]')
    self._password_input: Locator = page.locator('[data-test="password"]')
    self._login_button: Locator = page.locator('[data-test="login-button"]')
    self._error_box: Locator = page.locator('[data-test="error"]')
    self._login_credentials_hint: Locator = page.locator('[data-test="login-credentials"]')

  def open(self) -> None:
    self.goto(LoginPage.PATH)

  def login_as(self, username: str, password: str) -> None:
    self.log.info(f"loginAs {username}")
    self.el.fill(self._username_input, username)
    self.el.fill(self._password_input, password)
    self.el.click(self._login_button)
    self.page.wait_for_url(re.compile(r"/inventory(?:\.html)?/?$"), timeout=30_000)
    self.page.wait_for_load_state("domcontentloaded")
