"""Build the offline pickers and check the published Codex collection."""

import json
from pathlib import Path

if not __package__:
    import _bootstrap  # Support direct use from the scripts directory.

from scripts.adapters.codex.atlas import STATES, animation_spec, validate_package
from scripts.adapters.codex.package import archive_comment, viewer_entry
from scripts.core.collection import (
    ART_LICENSE, DESIGN_FILES, LICENSE_URL, design_files, design_record, read_credit,
)
from scripts.gallery import check_gallery

INDEX_TAG = '<script type="application/json" id="pet-list">'
SPEC_TAG = '<script type="application/json" id="animation-spec">'


def preview_asset(path: Path) -> str:
    if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or linked preview asset: {path}")
    source = path.read_text(encoding="utf-8")
    if not source.strip():
        raise ValueError(f"Empty preview asset: {path}")
    return source


def _embed_json(html: str, tag: str, encoded: str) -> str:
    before, found, rest = html.partition(tag)
    previous, end, after = rest.partition("</script>")
    if not found or not end or tag in rest or "<script" in previous:
        raise ValueError(f"Expected one complete {tag} block in the preview template")
    return before + tag + "\n" + encoded.replace("<", r"\u003c") + "\n" + end + after


def with_viewer_data(html: str, entries: list) -> str:
    """Embed both data sets so file:// and single-file exports need no server."""
    rows = [json.dumps(entry, ensure_ascii=False) for entry in entries]
    html = _embed_json(html, INDEX_TAG, "[\n  " + ",\n  ".join(rows) + "\n]")
    return _embed_json(html, SPEC_TAG, json.dumps(animation_spec()))


def collection_pages(root: Path, *, check=False) -> dict[Path, str]:
    """Generate both offline pickers with one pass over the collection."""
    for folder in ("pets", "credits", "previews"):
        if (root / folder).is_symlink():
            raise ValueError(f"Refusing linked {folder} directory")
    for asset in ("tools.css", "tools.js"):
        preview_asset(root / "previews" / asset)
    packages = sorted(p for p in (root / "pets").iterdir() if p.name != ".DS_Store")
    if not packages:
        raise ValueError("No pet packages found")
    entries = []
    for package in packages:
        entry = viewer_entry(root, package)
        entries.append(entry)
        if not check:
            continue
        archive_comment(entry)
        for warning in validate_package(package):
            print(f"{package.name}: {warning}")
        directory = root / "previews" / package.name
        check_gallery(package, directory)
        if {p.name for p in directory.iterdir() if p.name != ".DS_Store"} != {
            f"{s}.webp" for s in STATES
        }:
            raise ValueError(f"{directory}: keep only the nine public animations")
        design_record(root, package.name)
        print(f"Checked {package.name} by {entry['author']}")
    if check:
        ids = {p.name for p in packages}
        credits = {p.name for p in (root / "credits").iterdir() if p.name != ".DS_Store"}
        expected = {f"{pet_id}.json" for pet_id in ids}
        if credits != expected:
            raise ValueError(f"Unmatched artwork credits: {sorted(credits ^ expected)}")
        previews = {p.name for p in (root / "previews").iterdir() if not p.is_symlink() and p.is_dir()}
        if previews != ids:
            raise ValueError(f"Unmatched preview folders: {sorted(previews ^ ids)}")
    pages = {}
    for name in ("index.html", "compare.html"):
        path = root / "previews" / name
        template = preview_asset(path)
        pages[path] = with_viewer_data(template, entries)
        if check and pages[path] != template:
            raise ValueError(f"Stale viewer data in {name}. Run the gallery command for the changed pet.")
    return pages
