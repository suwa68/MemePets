"""Public metadata and two-file archives for Codex Desktop."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from scripts.core.collection import ART_LICENSE, LICENSE_URL, read_credit

from .atlas import read_manifest


def viewer_entry(root: Path, package: Path) -> dict:
    """Keep unrelated local files free of other artists' credits."""
    manifest = read_manifest(package)
    entry = {"id": package.name, "name": manifest["displayName"]}
    if package.resolve() == root / "pets" / package.name:
        if manifest["spritesheetPath"] != "spritesheet.webp":
            raise ValueError(f"{package}: published pets require spritesheet.webp")
        data = read_credit(root, package.name)
        entry["author"] = data["artist"]
        if data.get("changes"):
            entry["changes"] = data["changes"]
    return entry


def write_archive(root: Path, package: Path) -> Path:
    """Package the two runtime files and keep artwork credit in the ZIP comment."""
    if package.resolve() != root / "pets" / package.name:
        raise ValueError("Export a repository pet to use its published attribution")
    entry = viewer_entry(root, package)
    output = root / "output" / f"{package.name}.zip"
    output.parent.mkdir(exist_ok=True)
    credit = f"{entry['name']} · {entry['author']} · {ART_LICENSE} · {LICENSE_URL}"
    if entry.get("changes"):
        credit += f" · {entry['changes']}"
    with TemporaryDirectory(dir=output.parent) as temp:
        candidate = Path(temp) / output.name
        with ZipFile(candidate, "w") as archive:
            archive.comment = credit.encode("utf-8")
            for name in ("spritesheet.webp", "pet.json"):
                archive.write(package / name, f"{package.name}/{name}")
        candidate.replace(output)
    return output
