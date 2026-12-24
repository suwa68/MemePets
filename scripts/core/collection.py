"""Shared identifiers, design notes and artwork credits for MemePets."""

import json
import re
from pathlib import Path

PET_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
ART_LICENSE = "CC BY-NC 4.0"
LICENSE_URL = "https://creativecommons.org/licenses/by-nc/4.0/"
DESIGN_FILES = ("README.md", "README.zh-TW.md", "README.ja.md", "README.en.md")


def unique_keys(pairs):
    """Reject ambiguous fields when decoding JSON objects."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def design_files(root: Path, pet_id: str) -> list[Path]:
    """Return existing design notes in preference order, without following links."""
    if not PET_ID.fullmatch(pet_id):
        raise ValueError(f"Invalid pet ID: {pet_id}")
    directory = root / "docs/designs" / pet_id
    candidates = [directory / name for name in DESIGN_FILES]
    for path in (directory.parent.parent, directory.parent, directory, *candidates):
        if path.is_symlink():
            raise ValueError(f"Refusing linked design notes: {path}")
    return [path for path in candidates if path.is_file()]


def design_record(root: Path, pet_id: str) -> Path:
    """Find the primary design note or one nonempty localized version."""
    for path in design_files(root, pet_id):
        if path.read_text(encoding="utf-8-sig").strip():
            return path
    directory = root / "docs/designs" / pet_id
    raise ValueError(f"{directory}: add one non-empty design file ({', '.join(DESIGN_FILES)})")


def read_credit(root: Path, pet_id: str) -> dict:
    """Read the public artwork credit shared by the viewer and runtime ZIP."""
    if not PET_ID.fullmatch(pet_id):
        raise ValueError(f"Invalid pet ID: {pet_id}")
    path = root / "credits" / f"{pet_id}.json"
    if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or linked artwork credit: {path}")
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    if not isinstance(data, dict) or set(data) - {"changes"} != {"artist", "source", "license"}:
        raise ValueError(f"{path}: expected artist, source, license and optional changes")
    for key, value in data.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{path}: {key} must be non-empty text")
    if data["license"] != ART_LICENSE:
        raise ValueError(f"{path}: artwork must use {ART_LICENSE}")
    return data
