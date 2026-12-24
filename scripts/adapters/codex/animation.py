"""Read Codex Desktop sheets as named MemePets animations."""

from pathlib import Path

from scripts.core.animation import Animation, AnimationSet

from .atlas import (
    COLUMNS, HEIGHT, NEUTRAL, SHEET_ROWS, TIMING, V2_STATES, WIDTH,
    cell_origin, load_image, read_manifest,
)

# The sheet uses "running" for task activity. Only the two directional runs move.
ACTIONS = {
    "idle": "idle",
    "running-right": "walk-right",
    "running-left": "walk-left",
    "waving": "greet",
    "jumping": "celebrate",
    "failed": "error",
    "waiting": "waiting",
    "running": "working",
    "review": "inspect",
}


def read_animations(package: Path) -> AnimationSet:
    """Decode a package at base timing. Use validate_package for full artwork QA."""
    manifest = read_manifest(package)
    version = manifest.get("spriteVersionNumber", 1)
    size = COLUMNS * WIDTH, SHEET_ROWS[version] * HEIGHT
    sheet = load_image(package / manifest["spritesheetPath"], size)

    def cell(row, index):
        left, top = cell_origin(row, index)
        return sheet.crop((left, top, left + WIDTH, top + HEIGHT))

    clips = {}
    for row, (state, times) in enumerate(TIMING.items()):
        frames = tuple(cell(row, index) for index in range(len(times)))
        clips[ACTIONS[state]] = Animation(frames, tuple(times))
    if version == 1:
        return AnimationSet(clips)
    gaze = tuple(cell(len(TIMING), index) for index in range(V2_STATES["look"]))
    return AnimationSet(clips, gaze, cell(*NEUTRAL))
