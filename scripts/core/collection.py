"""Shared identifiers, design notes and artwork credits for MemePets."""

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

PET_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# Existing credits may omit the URL for this license only.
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


def _valid_terms_url(url: str) -> bool:
    """Check link syntax offline. Maintainers review the actual terms."""
    if not url.startswith("https://") or not url.isprintable() or re.search(r"[\s\\]", url):
        return False
    try:
        parts = urlsplit(url)
        host = parts.hostname
        port = parts.port  # Raises for malformed and out-of-range ports.
    except ValueError:
        return False
    if not host or parts.username is not None or port == 0 or parts.netloc.endswith(":"):
        return False
    labels = host.split(".")
    if len(labels) < 2 or labels[-1].isdigit():
        return False
    return all(label and not label.startswith("-") and not label.endswith("-")
               and label.replace("-", "").isalnum() for label in labels)


def read_credit(root: Path, pet_id: str) -> dict:
    """Validate a public credit and resolve its license link for all exports."""
    if not PET_ID.fullmatch(pet_id):
        raise ValueError(f"Invalid pet ID: {pet_id}")
    path = root / "credits" / f"{pet_id}.json"
    if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or linked artwork credit: {path}")
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    required = {"artist", "source", "license"}
    if not isinstance(data, dict) or set(data) - {"changes", "licenseUrl"} != required:
        raise ValueError(f"{path}: expected artist, source, license and optional licenseUrl and changes")
    for key, value in data.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{path}: {key} must be non-empty text")
    name = data["license"]
    if name != name.strip() or not name.isprintable():
        raise ValueError(f"{path}: license must be a single, trimmed line of text")
    if name == ART_LICENSE:
        data.setdefault("licenseUrl", LICENSE_URL)
        if data["licenseUrl"] != LICENSE_URL:
            raise ValueError(f"{path}: {ART_LICENSE} requires {LICENSE_URL}")
    elif "licenseUrl" not in data or not _valid_terms_url(data["licenseUrl"]):
        raise ValueError(f"{path}: licenses other than {ART_LICENSE} need a public HTTPS licenseUrl "
                         "with a domain name and no credentials")
    elif data["licenseUrl"] == LICENSE_URL:
        raise ValueError(f"{path}: {LICENSE_URL} is reserved for {ART_LICENSE}")
    return data
