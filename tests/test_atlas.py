"""Exercise the runtime format using temporary, non-character test patterns."""

import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from scripts.atlas import TIMING, V2_STATES, assemble, read_manifest, validate_package, validate_sheet


# Independent of the production table so a row order or count regression is visible.
ROWS = {
    "idle": 6, "running-right": 8, "running-left": 8, "waving": 4,
    "jumping": 5, "failed": 8, "waiting": 6, "running": 6, "review": 6,
    "look": 16,
}
CELL = (192, 208)
HIDDEN = (240, 70, 60, 0)


def pattern(row, index):
    frame = Image.new("RGBA", CELL)
    frame.paste("#064461", (42, 40, 150, 180))
    x = 55 + index * 5
    frame.paste("#ffe486", (x, 58 + row * 4, x + 12, 136))
    return frame


class AtlasTests(unittest.TestCase):
    def test_animation_contract_keeps_row_order_and_valid_durations(self):
        self.assertEqual(list(V2_STATES.items()), list(ROWS.items()))
        for name, durations in TIMING.items():
            with self.subTest(state=name):
                self.assertTrue(all(type(ms) is int and 0 < ms < 2**24 for ms in durations))

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.package = self.root / "sample"
        self.package.mkdir()
        self.path = self.package / "spritesheet.png"
        self.manifest = {
            "id": "sample",
            "displayName": "Test pattern",
            "description": "Temporary test geometry",
            "spritesheetPath": self.path.name,
            "spriteVersionNumber": 2,
        }
        self.write_manifest(self.manifest)

    def write_manifest(self, data):
        (self.package / "pet.json").write_text(json.dumps(data), encoding="utf-8")

    def sheet(self, *, version=2):
        sheet = Image.new("RGBA", (1536, 2288 if version == 2 else 1872))
        for row, (state, count) in enumerate(ROWS.items()):
            if version == 1 and state == "look":
                continue
            for index in range(count):
                sheet.paste(pattern(row, index), (192 * (index % 8), 208 * (row + index // 8)))
        if version == 2:
            sheet.paste(pattern(0, 0), (6 * 192, 0))
        return sheet

    def test_manifest_without_art(self):
        self.assertEqual(read_manifest(self.package), self.manifest)
        with self.assertRaises((OSError, ValueError)):
            validate_package(self.package)
        for key in self.manifest.keys() - {"spriteVersionNumber"}:
            with self.subTest(missing=key), self.assertRaises(ValueError):
                self.write_manifest({k: v for k, v in self.manifest.items() if k != key})
                read_manifest(self.package)
        for version in (0, 3, True, False, 1.0, 2.0, "1", None):
            with self.subTest(version=version), self.assertRaises(ValueError):
                self.write_manifest(self.manifest | {"spriteVersionNumber": version})
                read_manifest(self.package)
        for change in ({"id": "another"}, {"id": "../sample"},
                       {"spritesheetPath": "../spritesheet.png"}, {"unknown": True}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.write_manifest(self.manifest | change)
                read_manifest(self.package)
        for field in ('"id":"sample"', '"spriteVersionNumber":1'):
            with self.subTest(duplicate=field), self.assertRaisesRegex(ValueError, "duplicate"):
                duplicate = "{" + field + "," + json.dumps(self.manifest)[1:]
                (self.package / "pet.json").write_text(duplicate, encoding="utf-8")
                read_manifest(self.package)

    def test_package_id_allows_only_single_hyphens_between_words(self):
        for name in ("my-pet-2", "pet--", "--pet", "a--b", "a---b",
                     "a_b", "a.b", "Bad-ID", "-bad", "bad-"):
            with self.subTest(name=name):
                folder = self.root / name
                folder.mkdir()
                data = self.manifest | {"id": name}
                (folder / "pet.json").write_text(json.dumps(data), encoding="utf-8")
                if name == "my-pet-2":
                    self.assertEqual(read_manifest(folder), data)
                else:
                    with self.assertRaises(ValueError):
                        read_manifest(folder)

    def test_manifest_version_controls_grid_and_neutral_cell(self):
        v1 = self.sheet(version=1)
        implicit = self.manifest.copy()
        del implicit["spriteVersionNumber"]
        v1.save(self.path)
        with self.assertRaisesRegex(ValueError, "1536x2288"):
            validate_package(self.package)
        for data in (implicit, self.manifest | {"spriteVersionNumber": 1}):
            self.write_manifest(data)
            self.assertEqual(read_manifest(self.package), data)
            validate_package(self.package)
        v1.paste(pattern(0, 0), (6 * 192, 0))
        v1.save(self.path)
        with self.assertRaisesRegex(ValueError, "unused cell"):
            validate_package(self.package)
        self.sheet().save(self.path)
        for data in (implicit, self.manifest | {"spriteVersionNumber": 1}):
            self.write_manifest(data)
            with self.assertRaisesRegex(ValueError, "1536x1872"):
                validate_package(self.package)

    def test_requires_exact_package(self):
        self.sheet().save(self.path)
        validate_package(self.package)
        (self.package / "credit.json").touch()
        with self.assertRaises(ValueError):
            validate_package(self.package)

    def test_cli_rejects_unfinished_pet_and_embeds_only_validated_sheet(self):
        repo = Path(__file__).resolve().parents[1]
        for folder in ("scripts", "previews"):
            shutil.copytree(repo / folder, self.root / folder, ignore=shutil.ignore_patterns("__pycache__"))
        home = self.root / "isolated"

        def run(command):
            return subprocess.run(
                [sys.executable, "-B", "scripts/pet.py", command, "sample"], cwd=self.root,
                env={**os.environ, "CODEX_HOME": str(home)}, capture_output=True, text=True,
            )

        result = run("manifest")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotEqual(run("install").returncode, 0)
        self.assertFalse(home.exists())
        self.assertNotEqual(run("preview").returncode, 0)
        self.assertFalse((self.root / "build").exists())
        target = home / "pets/sample"
        for version in (1, 2):
            with self.subTest(version=version):
                self.write_manifest(self.manifest | {"spriteVersionNumber": version})
                self.sheet(version=version).save(self.path)
                result = run("preview")
                self.assertEqual(result.returncode, 0, result.stderr)
                html = (self.root / "build/sample.html").read_text(encoding="utf-8")
                expected = "data:image/png;base64," + base64.b64encode(self.path.read_bytes()).decode()
                self.assertIn(expected, html)
                self.assertNotIn(str(self.root), html)
                result = run("install")
                self.assertEqual(result.returncode, 0, result.stderr)
                validate_package(target)
                result = run("uninstall")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(target.exists())

    def test_dimensions_and_alpha(self):
        sheet = self.sheet()
        sheet.crop((0, 0, 1535, 2288)).save(self.path)
        with self.assertRaises(ValueError):
            validate_sheet(self.path)
        sheet.convert("RGB").save(self.path)
        with self.assertRaisesRegex(ValueError, "alpha"):
            validate_sheet(self.path)
        self.sheet(version=1).save(self.path)
        validate_sheet(self.path, standard=True)
        with self.assertRaises(ValueError):
            validate_sheet(self.path)

    def test_cell_occupancy_and_edges(self):
        sheet = self.sheet()
        for label, xy, replacement in [
            ("unused", (7 * 192 + 40, 100), Image.new("RGBA", (1, 1), (0, 0, 0, 1))),
            ("hidden RGB", (7 * 192 + 40, 100), Image.new("RGBA", (1, 1), HIDDEN)),
            ("idle", (192, 0), Image.new("RGBA", CELL)),
            ("neutral", (6 * 192, 0), Image.new("RGBA", CELL)),
            ("last look", (7 * 192, 10 * 208), Image.new("RGBA", CELL)),
            ("repeated look", (7 * 192, 10 * 208), pattern(9, 0)),
            ("neutral look", (0, 9 * 208), pattern(0, 0)),
            ("touches border", (192, 86), Image.new("RGBA", (1, 30), "white")),
        ]:
            with self.subTest(label=label), self.assertRaises(ValueError):
                broken = sheet.copy()
                broken.paste(replacement, xy)
                broken.save(self.path)
                validate_sheet(self.path)

    def test_loop_boundary_drift_warns(self):
        sheet = self.sheet()
        for i in range(4):
            frame = Image.new("RGBA", CELL)
            frame.paste(pattern(3, i), (8 * i, 0))
            sheet.paste(frame, (192 * i, 3 * 208))
        sheet.save(self.path)
        warnings = validate_sheet(self.path)
        self.assertTrue(any("waving 3 -> 0" in warning for warning in warnings))

    def test_motion_requires_more_than_translation(self):
        for step in (0, 2):
            with self.subTest(step=step), self.assertRaises(ValueError):
                sheet = self.sheet()
                for i in range(4):
                    frame = Image.new("RGBA", CELL)
                    frame.paste(pattern(3, 0), (i * step, 0))
                    sheet.paste(frame, (192 * i, 3 * 208))
                sheet.save(self.path)
                validate_sheet(self.path)

    def write_frames(self, version):
        frames = self.root / f"frames-v{version}"
        for row, (name, count) in enumerate(ROWS.items()):
            if version == 1 and name == "look":
                continue
            (frames / name).mkdir(parents=True)
            for i in range(count):
                pattern(row, i).save(frames / name / f"{i:02}.png")
        return frames

    def test_lossless_assembly_and_order(self):
        for version in (1, 2):
            frames = self.write_frames(version)
            expected = self.sheet(version=version)
            for suffix in (".png", ".webp"):
                with self.subTest(version=version, suffix=suffix):
                    output = self.path.with_suffix(suffix)
                    self.write_manifest(self.manifest | {
                        "spritesheetPath": output.name, "spriteVersionNumber": version,
                    })
                    assemble(frames, output, standard=version == 1)
                    validate_package(self.package)
                    with Image.open(output) as saved:
                        self.assertEqual(saved.size, expected.size)
                        diff = ImageChops.difference(saved.convert("RGBA"), expected)
                        self.assertIsNone(diff.getbbox(alpha_only=False))
                    output.unlink()

    def test_assembly_never_drops_look_frames_or_publishes_incomplete_rows(self):
        frames = self.write_frames(2)
        assemble(frames, self.path)
        original = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "look"):
            assemble(frames, self.path, standard=True)
        (frames / "look" / "15.png").unlink()
        with self.assertRaisesRegex(ValueError, "look"):
            assemble(frames, self.path)
        frames = self.write_frames(1)
        (frames / "review" / "05.png").unlink()
        with self.assertRaisesRegex(ValueError, "review"):
            assemble(frames, self.path, standard=True)
        self.assertEqual(self.path.read_bytes(), original)
