"""Compatibility imports for the Codex timing documentation tools."""

if not __package__:
    import _bootstrap  # Support direct use from the scripts directory.

from scripts.adapters.codex.contract import (
    BEGIN, DESIGN_NUMBER, END, contract_updates, design_timing, timing_rows, timing_updates,
)
