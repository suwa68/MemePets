"""Offline tools for Codex Desktop pets."""

import argparse
import base64
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from atlas import assemble, read_manifest, validate_package, validate_sheet
from collection import (
    ART_LICENSE, LICENSE_URL, collection_pages, preview_asset, viewer_entry, with_viewer_data,
)
from contract import timing_updates
from gallery import write_gallery
from installation import install, uninstall

ROOT = Path(__file__).resolve().parents[1]
OFFLINE_CSP = (
    '<meta http-equiv="Content-Security-Policy" content="'
    "default-src 'none'; img-src data: blob:; style-src 'unsafe-inline'; "
    "script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'\">"
)


def write_archive(package: Path) -> Path:
    """Package the two runtime files and keep artwork credit in the ZIP comment."""
    if package.resolve() != ROOT / "pets" / package.name:
        raise ValueError("Export a repository pet to use its published attribution")
    entry = viewer_entry(ROOT, package)
    output = ROOT / "output" / f"{package.name}.zip"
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


def write_preview(package: Path) -> Path:
    """Embed an already validated atlas so the HTML file can travel alone."""
    sheet = package / read_manifest(package)["spritesheetPath"]
    data = base64.b64encode(sheet.read_bytes()).decode("ascii")
    uri = f"data:image/{sheet.suffix[1:]};base64,{data}"
    html = preview_asset(ROOT / "previews/index.html")
    html, policies = re.subn(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">',
                             OFFLINE_CSP, html)
    html, menus = re.subn(r'<nav id="tools-nav">.*?</nav>', "", html, flags=re.DOTALL)
    if policies != 1 or menus != 1:
        raise ValueError("Expected one security policy and one navigation menu in the preview template")
    for hook, name, tag in (
        ('<link rel="stylesheet" href="tools.css">', "tools.css", "style"),
        ('<script src="tools.js"></script>', "tools.js", "script"),
    ):
        source = preview_asset(ROOT / "previews" / name)
        if html.count(hook) != 1 or f"</{tag}" in source.lower():
            raise ValueError(f"Cannot safely inline {name} in the preview template")
        html = html.replace(hook, f"<{tag}>\n{source}\n</{tag}>")
    slot = 'const embedded = "";'
    if html.count(slot) != 1:
        raise ValueError("Expected one atlas slot in the preview template")
    html = html.replace(slot, f'const embedded = "{uri}";')
    html = with_viewer_data(html, [viewer_entry(ROOT, package)])
    output = ROOT / "build" / f"{package.name}.html"
    if output.parent.is_symlink() or output.is_symlink():
        raise ValueError(f"Refusing linked preview destination: {output}")
    output.parent.mkdir(exist_ok=True)
    output.write_text(html, encoding="utf-8")
    return output


def write_pages(pages: dict[Path, str]) -> None:
    """Replace each generated page only after writing its complete contents."""
    for path, text in pages.items():
        with TemporaryDirectory(dir=path.parent) as temp:
            candidate = Path(temp) / path.name
            candidate.write_bytes(text.encode("utf-8"))
            candidate.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [
        ("manifest", "check only pet.json, even before art is available"),
        ("validate", "check a complete v1 or v2 package"),
        ("preview", "embed a validated package in a single offline HTML file"),
        ("gallery", "rebuild WebP previews, offline pet lists and timing documentation"),
        ("package", "make a two-file runtime ZIP with artist credit"),
        ("install", "install a validated package without replacing anything"),
        ("uninstall", "remove an exact installed copy of this package"),
    ]:
        commands.add_parser(name, help=help_text).add_argument("package", type=Path)
    commands.add_parser("timing-docs", help="refresh timing tables and marked numbers in design notes")
    commands.add_parser("check", help="check public packages, galleries, credits and timing documentation")
    sheet = commands.add_parser("sheet", help="inspect a standalone atlas")
    sheet.add_argument("path", type=Path)
    sheet.add_argument("--standard", action="store_true", help="expect a 9-row sheet (default: 11 rows)")
    build = commands.add_parser("assemble", help="pack registered 192x208 PNG frames (default: v2)")
    build.add_argument("--standard", action="store_true", help="build a nine-row v1 sheet instead")
    build.add_argument("frames", type=Path)
    build.add_argument("output", type=Path)
    args = parser.parse_args()

    if args.command == "check":
        collection_pages(ROOT, check=True)
        stale = timing_updates(ROOT)
        if stale:
            names = ", ".join(str(path.relative_to(ROOT)) for path in stale)
            raise ValueError(f"Stale timing data in {names}. Run python scripts/pet.py timing-docs")
        return
    if args.command == "timing-docs":
        updates = timing_updates(ROOT)
        write_pages(updates)
        print(f"Timing documents updated: {len(updates)}")
        return
    if args.command == "manifest":
        print(json.dumps(read_manifest(args.package), ensure_ascii=False, indent=2))
        return
    if args.command == "assemble":
        warnings = assemble(args.frames, args.output, standard=args.standard)
        print(f"Wrote {args.output}")
    elif args.command == "sheet":
        warnings = validate_sheet(args.path, standard=args.standard)
    else:
        warnings = validate_package(args.package)
    for warning in warnings:
        print(f"Warning: {warning}", file=sys.stderr)
    print("Structural checks passed. Review the animations and any gaze directions visually.")
    if args.command == "preview":
        print(f"Preview: {write_preview(args.package)}")
    elif args.command == "gallery":
        if args.package.resolve() != ROOT / "pets" / args.package.name:
            raise ValueError("Choose a package under this repository's pets directory")
        pages = collection_pages(ROOT)
        updates = timing_updates(ROOT)
        directory = write_gallery(args.package, ROOT / "previews" / args.package.name)
        write_pages(pages | updates)
        print(f"Updated {directory} and both offline pet lists")
        if updates:
            print(f"Timing documents updated: {len(updates)}")
    elif args.command == "package":
        print(f"Exported: {write_archive(args.package)}")
    elif args.command == "install":
        print(f"Installed: {install(args.package)}")
    elif args.command == "uninstall":
        print(f"Removed: {uninstall(args.package)}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(f"Error: {exc}")
