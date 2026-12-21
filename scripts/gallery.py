"""Build and verify lossless animated WebP previews from a validated pet."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

if __package__:
    from .atlas import COLUMNS, HEIGHT, SHEET_ROWS, STATES, TIMING, WIDTH, _load, read_manifest
else:
    from atlas import COLUMNS, HEIGHT, SHEET_ROWS, STATES, TIMING, WIDTH, _load, read_manifest


def _chunk(tag, data):
    return tag + len(data).to_bytes(4, "little") + data + bytes(len(data) % 2)


def _u24(number):
    return number.to_bytes(3, "little")


def _encode(frames, durations):
    # Pillow's animation optimizer can merge identical consecutive poses.
    # Use independent, full-canvas lossless frames with blending disabled.
    size = _u24(WIDTH - 1) + _u24(HEIGHT - 1)
    header = _chunk(b"VP8X", bytes([0x12, 0, 0, 0]) + size)  # alpha and animation
    parts = [b"WEBP", header, _chunk(b"ANIM", bytes(6))]  # transparent, loop forever
    for frame, duration in zip(frames, durations):
        still = BytesIO()
        frame.save(still, format="WEBP", lossless=True, exact=True, method=6)
        payload = still.getvalue()[12:]  # omit the outer RIFF and WEBP headers
        if not payload.startswith(b"VP8L"):
            raise ValueError("Expected a lossless WebP frame")
        parts.append(_chunk(b"ANMF", bytes(6) + size + _u24(duration) + b"\x02" + payload))
    return _chunk(b"RIFF", b"".join(parts))


def animation_rows(package: Path):
    """Yield each named animation's cells in playback order, excluding v2 gaze poses."""
    data = read_manifest(package)
    rows = SHEET_ROWS[data.get("spriteVersionNumber", 1)]
    sheet = _load(package / data["spritesheetPath"], (COLUMNS * WIDTH, rows * HEIGHT))
    for row, (state, count) in enumerate(STATES.items()):
        y = row * HEIGHT
        yield state, [sheet.crop((x, y, x + WIDTH, y + HEIGHT))
                      for x in range(0, count * WIDTH, WIDTH)]


def _check_preview(path, state, frames=None):
    """Fully decode existing outputs. Check timing and pixels when comparing to a sheet."""
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or unsafe preview: {path}")
    try:
        with Image.open(path) as preview:
            if (preview.format != "WEBP" or preview.size != (WIDTH, HEIGHT)
                    or preview.n_frames != STATES[state] or preview.info.get("loop") != 0):
                raise ValueError(f"Unexpected animation format, grid or loop: {path}")
            for index, duration in enumerate(TIMING[state]):
                preview.seek(index)
                preview.load()
                if frames is None:
                    # A previous export can have outdated pixels and frame durations.
                    continue
                if preview.info.get("duration") != duration:
                    raise ValueError(f"{path}: incorrect duration at frame {index}")
                if preview.convert("RGBA").tobytes() != frames[index].tobytes():
                    raise ValueError(f"{path}: RGBA mismatch at frame {index}")
    except (OSError, EOFError, SyntaxError) as error:
        raise ValueError(f"Unreadable preview: {path}") from error


def _check_destination(package, destination):
    destination = destination.absolute()
    for path in (destination, *destination.parents):
        if not path.is_symlink():
            continue
        # macOS aliases /var and /tmp to their counterparts under /private.
        if path != destination and path in (Path("/var"), Path("/tmp")):
            if path.resolve() == Path("/private") / path.name:
                continue
        raise ValueError(f"Refusing linked gallery path: {path}")
    if destination.resolve().is_relative_to(package.resolve()):
        raise ValueError("Gallery must be outside the runtime package")
    if destination.exists() and not destination.is_dir():
        raise ValueError(f"Expected a gallery directory: {destination}")


def check_gallery(package: Path, destination: Path) -> None:
    """Compare every decoded frame, including transparent RGB, and its timing."""
    _check_destination(package, destination)
    for state, frames in animation_rows(package):
        _check_preview(destination / f"{state}.webp", state, frames)


def write_gallery(package: Path, destination: Path) -> Path:
    """Stage and check all nine animations before replacing existing previews."""
    _check_destination(package, destination)
    for state in STATES:
        path = destination / f"{state}.webp"
        if path.exists() or path.is_symlink():
            _check_preview(path, state)
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination) as staging:
        for state, frames in animation_rows(package):
            path = Path(staging) / f"{state}.webp"
            path.write_bytes(_encode(frames, TIMING[state]))
            _check_preview(path, state, frames)
        for state in STATES:
            path = Path(staging) / f"{state}.webp"
            path.replace(destination / path.name)
    return destination
