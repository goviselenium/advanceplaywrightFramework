"""Shared scaffolding for every TTACart Page Object."""

from playwright.sync_api import Page

from utils.element_locator import UtilElementLocator
from utils.logger import create_logger


class BasePage:
  def __init__(self, page: Page, scope: str) -> None:
    self.page = page
    self.el = UtilElementLocator(page, scope)
    self.log = create_logger(scope)

  def goto(self, relative_path: str) -> None:
    self.page.goto(relative_path)
    self.page.wait_for_load_state("domcontentloaded")
