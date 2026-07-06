"""JSON Schema (Draft-07) validation wrapper."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from jsonschema import Draft7Validator
from jsonschema.exceptions import ValidationError
from jsonschema.validators import extend


@dataclass
class SchemaResult:
  valid: bool
  errors: list[ValidationError]
  error_text: str


def validate_schema(schema: dict[str, Any], data: Any) -> SchemaResult:
  validator_cls = extend(Draft7Validator)
  validator = validator_cls(schema)
  errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
  error_text = "\n".join(
    f"  • /{'/'.join(str(p) for p in e.path) or '(root)'} {e.message}" for e in errors
  )
  return SchemaResult(valid=len(errors) == 0, errors=errors, error_text=error_text)
