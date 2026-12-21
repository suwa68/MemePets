"""Exercise preview export in isolation with temporary geometric sprites."""

import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.atlas import STATES, validate_package
from scripts.gallery import check_gallery, write_gallery


class GalleryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.package = self.root / "sample"
        self.package.mkdir()
        self.destination = self.root / "previews/sample"

    def make_package(self, version=1):
        sheet = Image.new("RGBA", (1536, 1872 if version == 1 else 2288))
        for row, count in enumerate(list(STATES.values()) + ([8, 8] if version == 2 else [])):
            for col in range(count):
                x, y = col * 192, row * 208
                pose = 2 if (row, col) == (8, 3) else col
                color = (20 * row, 16 * pose, 255, 160)
                sheet.paste(color, (x + 60, y + 40, x + 130, y + 180))
        if version == 2:
            sheet.paste(sheet.crop((0, 0, 192, 208)), (6 * 192, 0))
        path = self.package / ("spritesheet.png" if version == 1 else "spritesheet.webp")
        sheet.save(path, lossless=True, exact=True)
        manifest = {"id": "sample", "displayName": "Sample", "description": "Test",
                    "spritesheetPath": path.name}
        if version == 2:
            manifest["spriteVersionNumber"] = 2
        (self.package / "pet.json").write_text(json.dumps(manifest), encoding="utf-8")
        validate_package(self.package)
        return path

    def test_both_grids_preserve_timing_and_duplicate_frames(self):
        for version in (1, 2):
            with self.subTest(version=version):
                sheet = self.make_package(version)
                dest = write_gallery(self.package, self.destination)
                self.assertEqual({f.name for f in dest.iterdir()}, {f"{s}.webp" for s in STATES})
                check_gallery(self.package, dest)
                with Image.open(dest / "review.webp") as preview:
                    self.assertEqual(preview.n_frames, 6)
                    for i, pose in enumerate((0, 1, 2, 2, 4, 5)):
                        preview.seek(i)
                        self.assertEqual(preview.getpixel((72, 48)), (160, 16 * pose, 255, 160))
                        self.assertEqual(preview.info["duration"], 280 if i == 5 else 150)
                sheet.unlink()

    def test_checks_hidden_rgb_and_missing_files(self):
        path = self.make_package()
        dest = write_gallery(self.package, self.destination)
        with Image.open(path) as image:
            sheet = image.convert("RGBA")
        sheet.putpixel((0, 0), (100, 20, 30, 0))
        sheet.save(path)
        with self.assertRaisesRegex(ValueError, "RGBA mismatch"):
            check_gallery(self.package, dest)
        write_gallery(self.package, dest)
        check_gallery(self.package, dest)
        (dest / "idle.webp").unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            check_gallery(self.package, dest)

    def test_rebuild_repairs_stale_timing_after_checking_all_destinations(self):
        self.make_package()
        dest = write_gallery(self.package, self.destination)
        idle = dest / "idle.webp"
        data = bytearray(idle.read_bytes())
        data[data.index(b"ANMF") + 8 + 12] += 1  # first duration, in milliseconds
        idle.write_bytes(data)
        with self.assertRaisesRegex(ValueError, "duration"):
            check_gallery(self.package, dest)

        # A valid WebP with the wrong frame count in the final slot is a collision.
        last = dest / "review.webp"
        collision = (dest / "waving.webp").read_bytes()
        last.write_bytes(collision)
        with self.assertRaisesRegex(ValueError, "review.webp"):
            write_gallery(self.package, dest)
        self.assertEqual(last.read_bytes(), collision)
        self.assertEqual(idle.read_bytes(), data)

        last.unlink()
        write_gallery(self.package, dest)
        check_gallery(self.package, dest)

    def test_refuses_links_collisions_and_writes_inside_runtime(self):
        self.make_package()
        target = self.root / "unrelated"
        target.mkdir()
        self.destination.parent.symlink_to(target, target_is_directory=True)
        for action in (check_gallery, write_gallery):
            with self.assertRaisesRegex(ValueError, "linked"):
                action(self.package, self.destination)
        self.assertEqual(list(target.iterdir()), [])
        self.destination.parent.unlink()
        with self.assertRaisesRegex(ValueError, "outside"):
            write_gallery(self.package, self.package / "gallery")
        self.destination.mkdir(parents=True)
        collision = self.destination / "review.webp"
        other = target / "original"
        other.write_bytes(b"keep")
        collision.symlink_to(other)
        with self.assertRaises(ValueError):
            write_gallery(self.package, self.destination)
        self.assertEqual(other.read_bytes(), b"keep")
        collision.unlink()
        collision.write_bytes(b"keep")
        with self.assertRaises(ValueError):
            write_gallery(self.package, self.destination)
        self.assertEqual(collision.read_bytes(), b"keep")
        self.assertEqual(list(self.destination.iterdir()), [collision])
