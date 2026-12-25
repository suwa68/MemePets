"""Public metadata and two-file archives for Codex Desktop."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from scripts.core.collection import read_credit

from .atlas import read_manifest


def viewer_entry(root: Path, package: Path) -> dict:
    """Keep unrelated local files free of other artists' credits."""
    manifest = read_manifest(package)
    entry = {"id": package.name, "name": manifest["displayName"]}
    if package.resolve() == root / "pets" / package.name:
        if manifest["spritesheetPath"] != "spritesheet.webp":
            raise ValueError(f"{package}: published pets require spritesheet.webp")
        credit = read_credit(root, package.name)
        entry.update(author=credit["artist"], source=credit["source"],
                     license=credit["license"], licenseUrl=credit["licenseUrl"])
        if "changes" in credit:
            entry["changes"] = credit["changes"]
    return entry


def archive_comment(entry: dict) -> bytes:
    """Keep attribution intact even when a credit uses multibyte characters."""
    fields = [entry[key] for key in ("name", "author", "license", "licenseUrl", "source")]
    if "changes" in entry:
        fields.append(entry["changes"])
    comment = " · ".join(fields).encode("utf-8")
    if len(comment) > 65535:
        raise ValueError(f"{entry['id']}: artwork credit exceeds the 65,535-byte ZIP comment limit")
    return comment


def write_archive(root: Path, package: Path) -> Path:
    """Package the two runtime files and keep artwork credit in the ZIP comment."""
    if package.resolve() != root / "pets" / package.name:
        raise ValueError("Export a repository pet to use its published attribution")
    comment = archive_comment(viewer_entry(root, package))
    output = root / "output" / f"{package.name}.zip"
    output.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        candidate = Path(temp) / output.name
        with ZipFile(candidate, "w") as archive:
            archive.comment = comment
            for name in ("spritesheet.webp", "pet.json"):
                archive.write(package / name, f"{package.name}/{name}")
        candidate.replace(output)
    return output
