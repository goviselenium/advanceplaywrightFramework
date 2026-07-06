"""test.step equivalent with screenshot attachment for reporting."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import TYPE_CHECKING

import allure
from playwright.sync_api import Page

if TYPE_CHECKING:
  pass

_step_counters: dict[str, int] = {}


def _slugify(title: str) -> str:
  slug = re.sub(r"[^a-z0-9]+", "-", title.lower())
  return slug.strip("-")


def visual_step(page: Page, title: str, body: Callable[[], None], test_id: str = "default") -> None:
  """Run a named step, capture a screenshot, and attach it for Allure/TTA reporting."""
  with allure.step(title):
    body()
    index = _step_counters.get(test_id, 0)
    _step_counters[test_id] = index + 1
    screenshot = page.screenshot()
    allure.attach(
      screenshot,
      name=f"step-{index}-{_slugify(title)}",
      attachment_type=allure.attachment_type.PNG,
    )


def reset_step_counter(test_id: str) -> None:
  _step_counters[test_id] = 0
