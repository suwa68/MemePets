"""Read public pet credits, build the offline picker and check the collection."""

import json
from pathlib import Path

if __package__:
    from .atlas import PET_ID, STATES, _unique_keys, animation_spec, read_manifest, validate_package
    from .gallery import check_gallery
else:
    from atlas import PET_ID, STATES, _unique_keys, animation_spec, read_manifest, validate_package
    from gallery import check_gallery

ART_LICENSE = "CC BY-NC 4.0"
LICENSE_URL = "https://creativecommons.org/licenses/by-nc/4.0/"
INDEX_TAG = '<script type="application/json" id="pet-list">'
SPEC_TAG = '<script type="application/json" id="animation-spec">'
DESIGN_FILES = ("README.md", "README.zh-TW.md", "README.ja.md", "README.en.md")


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
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
    if not isinstance(data, dict) or set(data) - {"changes"} != {"artist", "source", "license"}:
        raise ValueError(f"{path}: expected artist, source, license and optional changes")
    for key, value in data.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{path}: {key} must be non-empty text")
    if data["license"] != ART_LICENSE:
        raise ValueError(f"{path}: artwork must use {ART_LICENSE}")
    return data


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
