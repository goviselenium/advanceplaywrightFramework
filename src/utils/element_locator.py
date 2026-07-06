"""Reusable element interaction wrapper for Playwright locators."""

from __future__ import annotations

import re
from typing import Union

from playwright.sync_api import Locator, Page, expect

from utils.logger import create_logger

DEFAULT_ACTION_TIMEOUT_MS = 15_000

Flex = Union[str, Locator]


class UtilElementLocator:
  def __init__(self, page: Page, scope: str = "UtilElementLocator") -> None:
    self.page = page
    self.log = create_logger(scope)

  def _to_locator(self, target: Flex) -> Locator:
    return self.page.locator(target) if isinstance(target, str) else target

  def _describe(self, target: Flex) -> str:
    return target if isinstance(target, str) else str(target)

  def click(self, target: Flex, timeout: int = DEFAULT_ACTION_TIMEOUT_MS) -> None:
    loc = self._to_locator(target)
    self.log.debug(f"click {self._describe(target)}")
    loc.click(timeout=timeout)

  def double_click(self, target: Flex, timeout: int = DEFAULT_ACTION_TIMEOUT_MS) -> None:
    self._to_locator(target).dblclick(timeout=timeout)

  def right_click(self, target: Flex, timeout: int = DEFAULT_ACTION_TIMEOUT_MS) -> None:
    self._to_locator(target).click(button="right", timeout=timeout)

  def hover(self, target: Flex, timeout: int = DEFAULT_ACTION_TIMEOUT_MS) -> None:
    self._to_locator(target).hover(timeout=timeout)

  def fill(self, target: Flex, value: str, timeout: int = DEFAULT_ACTION_TIMEOUT_MS) -> None:
    loc = self._to_locator(target)
    self.log.debug(f"fill {self._describe(target)}")
    loc.fill(value, timeout=timeout)

  def type(self, target: Flex, value: str, timeout: int = DEFAULT_ACTION_TIMEOUT_MS) -> None:
    self._to_locator(target).press_sequentially(value, timeout=timeout)

  def clear(self, target: Flex, timeout: int = DEFAULT_ACTION_TIMEOUT_MS) -> None:
    self._to_locator(target).clear(timeout=timeout)

  def press_sequentially(
    self, target: Flex, value: str, timeout: int = DEFAULT_ACTION_TIMEOUT_MS
  ) -> None:
    self._to_locator(target).press_sequentially(value, timeout=timeout)

  def get_text(self, target: Flex) -> str:
    return (self._to_locator(target).text_content() or "").strip()

  def get_inner_text(self, target: Flex) -> str:
    return self._to_locator(target).inner_text().strip()

  def get_all_texts(self, target: Flex) -> list[str]:
    return [t.strip() for t in self._to_locator(target).all_text_contents()]

  def get_attr(self, target: Flex, name: str) -> str | None:
    return self._to_locator(target).get_attribute(name)

  def get_value(self, target: Flex) -> str:
    return self._to_locator(target).input_value()

  def count(self, target: Flex) -> int:
    return self._to_locator(target).count()

  def is_visible(self, target: Flex) -> bool:
    return self._to_locator(target).is_visible()

  def is_enabled(self, target: Flex) -> bool:
    return self._to_locator(target).is_enabled()

  def is_checked(self, target: Flex) -> bool:
    return self._to_locator(target).is_checked()

  def wait_for_visible(self, target: Flex, timeout: int = DEFAULT_ACTION_TIMEOUT_MS) -> None:
    expect(self._to_locator(target)).to_be_visible(timeout=timeout)

  def wait_for_hidden(self, target: Flex, timeout: int = DEFAULT_ACTION_TIMEOUT_MS) -> None:
    expect(self._to_locator(target)).to_be_hidden(timeout=timeout)

  def wait_for_page_load(self) -> None:
    self.log.debug("waitForPageLoad")
    self.page.wait_for_load_state("domcontentloaded")
    try:
      self.page.wait_for_load_state("networkidle", timeout=5_000)
    except Exception:
      pass

  def select_by_text(self, target: Flex, text: str) -> None:
    self._to_locator(target).select_option(label=text)

  def select_by_value(self, target: Flex, value: str) -> None:
    self._to_locator(target).select_option(value=value)

  def select_by_index(self, target: Flex, index: int) -> None:
    self._to_locator(target).select_option(index=index)


def parse_money(text: str) -> float:
  match = re.search(r"\$([0-9]+\.[0-9]{2})", text)
  if not match:
    raise ValueError(f'Could not parse money from "{text}"')
  return float(match.group(1))
