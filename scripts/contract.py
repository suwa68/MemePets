"""Generate timing tables and selected numbers in localized design notes."""

import re
from itertools import groupby
from pathlib import Path

if __package__:
    from .atlas import PET_ID, TIMING
    from .collection import design_files
else:
    from atlas import PET_ID, TIMING
    from collection import design_files

BEGIN = "<!-- BEGIN GENERATED TIMING -->"
END = "<!-- END GENERATED TIMING -->"
DESIGN_NUMBER = re.compile(r"<!--timing:([a-z0-9.:-]+)-->[0-9,]*<!--/timing-->")


def timing_rows(timing: dict) -> list[str]:
    """Keep short runs explicit and abbreviate three or more equal durations."""
    rows = []
    for index, (state, durations) in enumerate(timing.items()):
        parts = []
        for ms, run in groupby(durations):
            count = len(list(run))
            if count >= 3:
                parts.append(f"{count} × {ms}")
            else:
                parts.extend([str(ms)] * count)
        rows.append(f"| {index} | `{state}` | {len(durations)} | {', '.join(parts)} | {sum(durations):,} |")
    return rows


def _update_table(path: Path, text: str, rows: list[str]) -> str:
    before, _, rest = text.partition(BEGIN)
    block, end, after = rest.partition(END)
    if not end or text.count(BEGIN) != 1 or text.count(END) != 1:
        raise ValueError(f"{path}: expected one pair of generated timing markers")

    # The translated header and alignment row must stay next to the data in Markdown.
    table = block.strip("\r\n").splitlines()
    if (len(table) < 2 or not re.fullmatch(r"\|(?:[^|]+\|){5}", table[0])
            or not re.fullmatch(r"\|(?: *:?-+:? *\|){5}", table[1])
            or any(not re.fullmatch(r"\| *[0-9]+ *\|(?:[^|]*\|){4}", line) for line in table[2:])):
        raise ValueError(f"{path}: expected only a five-column timing table between markers")
    newline = "\r\n" if block.startswith("\r\n") else "\n"
    updated = newline.join(["", "", *table[:2], *rows, "", ""])
    return before + BEGIN + updated + END + after


def contract_updates(root: Path) -> dict[Path, str]:
    """Validate all existing translations before returning any changes to write."""
    directory = root / "docs/creation"
    if directory.parent.is_symlink() or directory.is_symlink():
        raise ValueError(f"Refusing linked contract directory: {directory}")
    rows = timing_rows(TIMING)
    updates = {}
    for name in ("contract.md", "contract.zh-TW.md", "contract.ja.md"):
        path = directory / name
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f"Refusing linked or non-regular contract: {path}")
        if not path.exists():
            continue
        original = path.read_bytes().decode("utf-8")
        updated = _update_table(path, original, rows)
        if updated != original:
            updates[path] = updated
    return updates


def design_timing(path: Path, text: str, timing: dict) -> str:
    """Fill only marked numbers. Units, language and action order belong to the author."""

    def value(key: str) -> int:
        if key == "loops":
            return len(timing)
        if key == "frames":
            return sum(map(len, timing.values()))
        state, _, field = key.partition(".")
        if state not in timing:
            raise ValueError(f"{path}: unknown animation in timing marker {key}")
        durations = timing[state]
        if field == "frames":
            return len(durations)
        if field == "ms":
            return sum(durations)
        # Design notes use the viewer's one-based, inclusive frame numbers.
        span = re.fullmatch(r"ms:(\d+)-(\d+)", field)
        if span:
            first, last = map(int, span.groups())
            if 1 <= first <= last <= len(durations):
                return sum(durations[first - 1:last])
        raise ValueError(f"{path}: invalid timing marker {key}")

    def replace(match):
        key = match[1]
        return f"<!--timing:{key}-->{value(key):,}<!--/timing-->"

    updated, count = DESIGN_NUMBER.subn(replace, text)
    if text.count("<!--timing:") != count or text.count("<!--/timing-->") != count:
        raise ValueError(f"{path}: timing markers must surround only a number")
    return updated


def timing_updates(root: Path) -> dict[Path, str]:
    """Prepare both kinds of document before any changes are written."""
    updates = contract_updates(root)
    designs = root / "docs/designs"
    if designs.is_symlink():
        raise ValueError(f"Refusing linked design notes: {designs}")
    if not designs.is_dir():
        return updates
    for folder in sorted(designs.iterdir()):
        if not PET_ID.fullmatch(folder.name):
            continue
        for path in design_files(root, folder.name):
            original = path.read_bytes().decode("utf-8")
            updated = design_timing(path, original, TIMING)
            if updated != original:
                updates[path] = updated
    return updates
