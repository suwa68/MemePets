"""Compatibility imports for the original local installer."""

if not __package__:
    import _bootstrap  # Support direct use from the scripts directory.

from scripts.adapters.codex.installation import install, shutil, uninstall

__all__ = ["install", "uninstall"]
