"""Install validated local packages without replacing existing pets."""

import os
import shutil
from pathlib import Path


def _destination(package: Path) -> Path:
    home = Path(os.environ.get("CODEX_HOME") or "~/.codex").expanduser()
    pets = home / "pets"
    target = pets / package.name
    if any(path.is_symlink() for path in (home, pets, target)):
        raise ValueError(f"Refusing to follow a symbolic link under {home}")
    return target


def _files(directory: Path) -> tuple[Path, Path]:
    """Return the sheet first so the manifest becomes visible last."""
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError(f"Expected a pet directory at {directory}")
    files = set(directory.iterdir())
    manifest = directory / "pet.json"
    for name in ("spritesheet.webp", "spritesheet.png"):
        sheet = directory / name
        if files == {sheet, manifest} and all(
            not path.is_symlink() and path.is_file() for path in files
        ):
            return sheet, manifest
    raise ValueError(f"Expected only pet.json and a regular spritesheet in {directory}")


def install(package: Path) -> Path:
    """Exclusively create a pet folder. Never merge into an existing one."""
    files = _files(package)
    target = _destination(package)
    target.mkdir(parents=True, exist_ok=False)
    created = []
    try:
        for source in files:
            path = target / source.name
            with source.open("rb") as reader, path.open("xb") as writer:
                created.append(path)
                shutil.copyfileobj(reader, writer)
    except OSError:
        for path in created:
            path.unlink(missing_ok=True)
        target.rmdir()
        raise
    return target


def uninstall(package: Path) -> Path:
    """Remove only an unchanged copy of this local package."""
    target = _destination(package)
    originals = _files(package)
    installed = _files(target)
    if target.samefile(package):
        raise ValueError(f"Refusing to remove the source package at {target}")
    for source, copy in zip(originals, installed):
        if source.name != copy.name or source.read_bytes() != copy.read_bytes():
            raise ValueError(f"Installed files differ from {package}. Inspect {target} manually.")
    for path in reversed(installed):
        path.unlink()
    target.rmdir()
    return target
