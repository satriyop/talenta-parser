"""JSON output formatter."""

from __future__ import annotations

import json
from typing import Any

from talenta_parser.core.models import ExtractionResult


def format_json(
    result: ExtractionResult,
    *,
    pretty: bool = True,
    include_metadata: bool = True,
    exclude_nulls: bool = True,
) -> str:
    """Format extraction result as JSON.

    Args:
        result: The extraction result to format.
        pretty: Pretty-print with indentation.
        include_metadata: Include extraction metadata.
        exclude_nulls: Remove null/empty fields for cleaner output.
    """
    data = result.model_dump(mode="json")

    if not include_metadata:
        data.pop("metadata", None)
        data.pop("raw_text", None)

    if exclude_nulls:
        data = _remove_nulls(data)

    indent = 2 if pretty else None
    return json.dumps(data, indent=indent, ensure_ascii=False)


def _remove_nulls(obj: Any) -> Any:
    """Recursively remove null values and empty lists/dicts."""
    if isinstance(obj, dict):
        return {
            k: _remove_nulls(v)
            for k, v in obj.items()
            if v is not None and v != [] and v != {}
        }
    if isinstance(obj, list):
        return [_remove_nulls(item) for item in obj if item is not None]
    return obj
