"""Check Codex Desktop v1 and v2 packages and assemble registered frames."""

import json
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from scripts.core.collection import PET_ID, unique_keys

WIDTH, HEIGHT, COLUMNS = 192, 208, 8

# Sheet row order, with one base duration (ms) per slot, including held poses.
# Rebuild each pet with "gallery" after changing the shared playback contract.
TIMING = {
    "idle": [280, 110, 110, 140, 140, 320],
    "running-right": [120] * 7 + [220],
    "running-left": [120] * 7 + [220],
    "waving": [140] * 3 + [280],
    "jumping": [140] * 4 + [280],
    "failed": [140] * 7 + [240],
    "waiting": [150] * 5 + [260],
    "running": [120] * 5 + [220],
    "review": [150] * 5 + [280],
}
STATES = {name: len(durations) for name, durations in TIMING.items()}
V2_STATES = {**STATES, "look": 16}
NEUTRAL = (0, 6)  # Fixed v2 cell outside the idle loop.
SHEET_ROWS = {1: len(STATES), 2: len(STATES) + ceil(V2_STATES["look"] / COLUMNS)}
IDLE_MULTIPLIER = 6  # Desktop playback only. WebP previews keep the base timing.
LOOK_PREVIEW_MS = 250  # The viewer cycles through v2 gaze directions for inspection.

FORMATS = {".webp": "WEBP", ".png": "PNG"}


def animation_spec() -> dict:
    """Send ordered rows and playback settings to both offline tools."""
    return {
        "width": WIDTH, "height": HEIGHT, "columns": COLUMNS, "rows": SHEET_ROWS,
        "timing": list(TIMING.items()), "idleMultiplier": IDLE_MULTIPLIER,
        "lookCount": V2_STATES["look"], "lookPreviewMs": LOOK_PREVIEW_MS, "neutral": NEUTRAL,
    }


def read_manifest(package: Path) -> dict:
    """Check metadata independently so artists can start without a sheet."""
    path = package / "pet.json"
    if package.is_symlink() or path.is_symlink() or not path.is_file():
        raise ValueError(f"expected a regular {path} inside a real package directory")
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    fields = {"id", "displayName", "description", "spritesheetPath"}
    if not isinstance(data, dict) or set(data) - {"spriteVersionNumber"} != fields:
        raise ValueError(f"{path} requires {', '.join(sorted(fields))} and allows only "
                         "spriteVersionNumber as an optional field")
    for key in fields:
        if not isinstance(data[key], str) or not data[key].strip():
            raise ValueError(f"{key} must be a nonempty string")
    if data["id"] != package.name or not PET_ID.fullmatch(data["id"]):
        raise ValueError("id must match the directory and use lowercase letters, digits and single hyphens")
    version = data.get("spriteVersionNumber", 1)
    if type(version) is not int or version not in (1, 2):
        raise ValueError("spriteVersionNumber must be the integer 1 or 2")
    if data["spritesheetPath"] not in ("spritesheet.webp", "spritesheet.png"):
        raise ValueError("spritesheetPath must be spritesheet.webp or spritesheet.png")
    return data


def load_image(path: Path, size: tuple[int, int]) -> Image.Image:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"missing or linked image: {path}")
    with Image.open(path) as image:
        if image.format not in FORMATS.values() or image.format != FORMATS.get(path.suffix):
            raise ValueError(f"{path}: expected a PNG or WebP with matching extension")
        if image.size != size or getattr(image, "is_animated", False):
            raise ValueError(f"{path}: expected a single {size[0]}x{size[1]} image")
        if "A" not in image.getbands() and "transparency" not in image.info:
            raise ValueError(f"{path}: missing encoded alpha")
        return image.convert("RGBA")


def cell_origin(row: int, index: int) -> tuple[int, int]:
    """Return the pixel offset of a slot, including rows that wrap across the sheet."""
    return index % COLUMNS * WIDTH, (row + index // COLUMNS) * HEIGHT


def _motion_warnings(state, boxes):
    """Flag large changes, including the wraparound. Poses still need human review."""
    warnings = []
    for i, (before, after) in enumerate(zip(boxes, boxes[1:] + boxes[:1])):
        x, y, r, bottom = before
        x2, y2, r2, bottom2 = after
        drift = abs((x + r) - (x2 + r2)) / 2
        baseline = abs(bottom - bottom2)
        scale = abs((bottom - y) - (bottom2 - y2))
        if drift > 18 or (state != "jumping" and (baseline > 10 or scale > 26)):
            warnings.append(f"inspect {state} {i} -> {(i + 1) % len(boxes)} "
                            f"(center Δ{drift:g}, baseline Δ{baseline}, height Δ{scale} px)")
    return warnings


def validate_sheet(path: Path, *, standard=False) -> list:
    """Return motion warnings or raise on invalid structure. Coordinates are zero-based."""
    rows = SHEET_ROWS[1 if standard else 2]
    atlas = load_image(path, (COLUMNS * WIDTH, rows * HEIGHT))
    hidden = atlas.getchannel("A").point([255] + [0] * 255)
    residue = Image.composite(atlas, Image.new("RGBA", atlas.size), hidden)
    if residue.convert("RGB").getbbox():
        raise ValueError("fully transparent pixels must have zero RGB")
    warnings = []
    neutral_pose = None
    states = STATES if standard else V2_STATES
    for row, (state, count) in enumerate(states.items()):
        boxes, poses = [], set()
        for index in range(max(count, COLUMNS)):
            y, x = row + index // COLUMNS, index % COLUMNS
            left, top = cell_origin(row, index)
            cell = atlas.crop((left, top, left + WIDTH, top + HEIGHT))
            alpha = cell.getchannel("A")
            box = alpha.getbbox()
            label = f"{state} ({y}, {x})"
            neutral = not standard and (y, x) == NEUTRAL
            if index >= count and not neutral:
                if box:
                    raise ValueError(f"{label}: unused cell must be fully transparent")
                continue
            pixels = sum(alpha.histogram()[1:])
            if not box or pixels < 50:
                raise ValueError(f"{label}: empty or too sparse")
            if pixels > WIDTH * HEIGHT * 0.95:
                raise ValueError(f"{label}: background appears opaque")
            if 0 in box[:2] or box[2] == WIDTH or box[3] == HEIGHT:
                raise ValueError(f"{label}: pixels touch the cell edge, check for clipping")
            # Compare tight crops to catch a still image shifted around its slot.
            pose = cell.crop(box)
            signature = (pose.size, pose.tobytes())
            if neutral:
                neutral_pose = signature
                continue
            if state == "look" and signature == neutral_pose:
                raise ValueError(f"{label}: gaze duplicates the neutral pose")
            boxes.append(box)
            poses.add(signature)
        if len(poses) == 1:
            raise ValueError(f"{state}: no pose variation after removing translation")
        if state == "look" and len(poses) != count:
            raise ValueError("look: expected 16 distinct directional poses")
        warnings.extend(_motion_warnings(state, boxes))
    return warnings


def validate_package(package: Path) -> list:
    data = read_manifest(package)
    sheet = package / data["spritesheetPath"]
    if not sheet.is_file():
        raise ValueError(f"{sheet} is missing. This pet is not ready to install.")
    if {p.name for p in package.iterdir()} != {"pet.json", sheet.name}:
        raise ValueError(f"{package}: keep only pet.json and {sheet.name}")
    return validate_sheet(sheet, standard=data.get("spriteVersionNumber", 1) == 1)


def assemble(frames: Path, output: Path, *, standard=False) -> list:
    """Pack aligned cells into a v2 atlas or a standard nine-row v1 atlas."""
    if output.suffix not in FORMATS or output.is_symlink():
        raise ValueError("output must be a regular .webp or .png path")
    look = frames / "look"
    if standard and (look.exists() or look.is_symlink()):
        raise ValueError(f"{look}: v1 cannot include look directions, use v2 or a separate frames folder")
    states = STATES if standard else V2_STATES
    rows = SHEET_ROWS[1 if standard else 2]
    atlas = Image.new("RGBA", (COLUMNS * WIDTH, rows * HEIGHT))
    for row, (state, count) in enumerate(states.items()):
        directory = frames / state
        expected = [directory / f"{i:02}.png" for i in range(count)]
        if set(directory.glob("*.png")) != set(expected):
            raise ValueError(f"{directory}: expected 00.png through {count - 1:02}.png")
        for i, path in enumerate(expected):
            frame = load_image(path, (WIDTH, HEIGHT))
            atlas.alpha_composite(frame, cell_origin(row, i))
    if not standard:
        atlas.paste(atlas.crop((0, 0, WIDTH, HEIGHT)), cell_origin(*NEUTRAL))
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temporary:
        candidate = Path(temporary) / output.name
        atlas.save(candidate, lossless=True, exact=True)
        warnings = validate_sheet(candidate, standard=standard)
        candidate.replace(output)
    return warnings
