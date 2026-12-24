"""Keep the original Codex preview names while rendering shared animation clips."""

from pathlib import Path

if not __package__:
    import _bootstrap  # Support direct use from the scripts directory.

from scripts.adapters.codex.animation import ACTIONS, read_animations
from scripts.core import gallery
from scripts.core.animation import Animation


def _preview_clips(package: Path) -> dict[str, Animation]:
    clips = read_animations(package).clips
    return {state: clips[action] for state, action in ACTIONS.items()}


def animation_rows(package: Path):
    """Yield Codex state names and frames in playback order for existing callers."""
    for state, clip in _preview_clips(package).items():
        yield state, list(clip.frames)


def check_gallery(package: Path, destination: Path) -> None:
    gallery.check_gallery(package, destination, _preview_clips(package))


def write_gallery(package: Path, destination: Path) -> Path:
    return gallery.write_gallery(package, destination, _preview_clips(package))
