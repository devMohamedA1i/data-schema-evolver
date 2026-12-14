"""Schema evolution diffing."""

from .core import diff_schemas, normalize_schema

__version__ = "0.1.0"
__all__ = ["diff_schemas", "normalize_schema"]
