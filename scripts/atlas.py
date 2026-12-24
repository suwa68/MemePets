"""Compatibility imports for callers of the original Codex atlas tools."""

if not __package__:
    import _bootstrap  # Support direct use from the scripts directory.

from scripts.adapters.codex.atlas import (
    COLUMNS, FORMATS, HEIGHT, IDLE_MULTIPLIER, LOOK_PREVIEW_MS, NEUTRAL,
    SHEET_ROWS, STATES, TIMING, V2_STATES, WIDTH, animation_spec, assemble,
    read_manifest, validate_package, validate_sheet,
)
from scripts.core.collection import PET_ID
