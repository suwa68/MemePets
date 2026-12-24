"""Encode and verify lossless WebP previews for named MemePets clips."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Mapping

from PIL import Image

from .animation import Animation
from .collection import PET_ID


def _chunk(tag, data):
    return tag + len(data).to_bytes(4, "little") + data + bytes(len(data) % 2)


def _u24(number):
    return number.to_bytes(3, "little")


def _encode(clip: Animation) -> bytes:
    # Pillow's animation optimizer can merge identical consecutive poses.
    # Use independent, full-canvas lossless frames with blending disabled.
    width, height = clip.frames[0].size
    size = _u24(width - 1) + _u24(height - 1)
    header = _chunk(b"VP8X", bytes([0x12, 0, 0, 0]) + size)  # alpha and animation
    parts = [b"WEBP", header, _chunk(b"ANIM", bytes(6))]  # transparent, loop forever
    for frame, duration in zip(clip.frames, clip.durations_ms):
        if duration >= 2**24:
            raise ValueError("WebP frame durations must fit in 24 bits")
        still = BytesIO()
        frame.save(still, format="WEBP", lossless=True, exact=True, method=6)
        payload = still.getvalue()[12:]  # omit the outer RIFF and WEBP headers
        if not payload.startswith(b"VP8L"):
            raise ValueError("Expected a lossless WebP frame")
        parts.append(_chunk(b"ANMF", bytes(6) + size + _u24(duration) + b"\x02" + payload))
    return _chunk(b"RIFF", b"".join(parts))


def _check_preview(path: Path, clip: Animation, *, existing=False):
    """Fully decode existing outputs. Check timing and pixels when comparing to a sheet."""
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or unsafe preview: {path}")
    try:
        with Image.open(path) as preview:
            if (preview.format != "WEBP" or preview.size != clip.frames[0].size
                    or preview.n_frames != len(clip.frames) or preview.info.get("loop") != 0):
                raise ValueError(f"Unexpected animation format, grid or loop: {path}")
            for index, duration in enumerate(clip.durations_ms):
                preview.seek(index)
                preview.load()
                if existing:
                    # A previous export can have outdated pixels and frame durations.
                    continue
                if preview.info.get("duration") != duration:
                    raise ValueError(f"{path}: incorrect duration at frame {index}")
                if preview.convert("RGBA").tobytes() != clip.frames[index].tobytes():
                    raise ValueError(f"{path}: RGBA mismatch at frame {index}")
    except (OSError, EOFError, SyntaxError) as error:
        raise ValueError(f"Unreadable preview: {path}") from error


def _check_destination(source: Path, destination: Path, clips: Mapping[str, Animation]):
    if not clips or any(not PET_ID.fullmatch(name) for name in clips):
        raise ValueError("Expected one or more safe animation names")
    destination = destination.absolute()
    for path in (destination, *destination.parents):
        if not path.is_symlink():
            continue
        # macOS aliases /var and /tmp to their counterparts under /private.
        if path != destination and path in (Path("/var"), Path("/tmp")):
            if path.resolve() == Path("/private") / path.name:
                continue
        raise ValueError(f"Refusing linked gallery path: {path}")
    if destination.resolve().is_relative_to(source.resolve()):
        raise ValueError("Gallery must be outside the runtime package")
    if destination.exists() and not destination.is_dir():
        raise ValueError(f"Expected a gallery directory: {destination}")


def check_gallery(source: Path, destination: Path, clips: Mapping[str, Animation]) -> None:
    """Compare every decoded frame, including transparent RGB, and its timing."""
    _check_destination(source, destination, clips)
    for name, clip in clips.items():
        _check_preview(destination / f"{name}.webp", clip)


def write_gallery(source: Path, destination: Path, clips: Mapping[str, Animation]) -> Path:
    """Stage and check every animation before replacing any existing previews."""
    _check_destination(source, destination, clips)
    for name, clip in clips.items():
        path = destination / f"{name}.webp"
        if path.exists() or path.is_symlink():
            _check_preview(path, clip, existing=True)
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination) as staging:
        for name, clip in clips.items():
            path = Path(staging) / f"{name}.webp"
            path.write_bytes(_encode(clip))
            _check_preview(path, clip)
        for name in clips:
            path = Path(staging) / f"{name}.webp"
            path.replace(destination / path.name)
    return destination
