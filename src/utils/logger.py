"""Winston-style scoped logging for the TTACart framework."""

import logging
import os
from collections.abc import MutableMapping
from pathlib import Path
from typing import Any

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

_FORMAT = "%(asctime)s [%(levelname)s]%(scope_tag)s %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


class _ScopeAdapter(logging.LoggerAdapter):
  def process(
    self, msg: str, kwargs: MutableMapping[str, Any]
  ) -> tuple[str, MutableMapping[str, Any]]:
    extra_map = self.extra or {}
    scope = extra_map.get("scope", "")
    scope_tag = f" [{scope}]" if scope else ""
    extra = dict(kwargs.get("extra") or {})
    extra["scope_tag"] = scope_tag
    kwargs["extra"] = extra
    return msg, kwargs


def _configure_root() -> logging.Logger:
  root = logging.getLogger("tta")
  if root.handlers:
    return root

  root.setLevel(LOG_LEVEL)

  formatter = logging.Formatter(_FORMAT, datefmt=_DATE_FORMAT)
  formatter.converter = lambda *args: __import__("time").localtime(args[0])  # noqa: ARG005

  class _ScopeFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
      record.scope_tag = getattr(record, "scope_tag", "")
      return super().format(record)

  fmt = _ScopeFormatter(_FORMAT, datefmt=_DATE_FORMAT)

  console = logging.StreamHandler()
  console.setFormatter(fmt)
  root.addHandler(console)

  file_handler = logging.FileHandler(LOG_DIR / "combined.log")
  file_handler.setFormatter(fmt)
  root.addHandler(file_handler)

  return root


_root = _configure_root()


def create_logger(scope: str) -> logging.LoggerAdapter:
  """Build a scoped child logger tagged with the given scope label."""
  return _ScopeAdapter(_root, {"scope": scope})


logger = _root
