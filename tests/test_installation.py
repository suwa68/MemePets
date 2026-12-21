"""Filesystem-only tests. No operation targets the user's actual pets."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.installation import install, uninstall


class InstallationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.home = root / "codex"
        env = patch.dict(
            os.environ, CODEX_HOME=str(self.home), HOME=str(root), USERPROFILE=str(root)
        )
        env.start()
        self.addCleanup(env.stop)
        self.source = root / "source" / "pets" / "test-pet"
        self.source.mkdir(parents=True)
        (self.source / "pet.json").write_bytes(b"{}")
        (self.source / "spritesheet.webp").write_bytes(b"test bytes")
        self.target = self.home / "pets" / self.source.name
        self.sibling = self.target.parent / "other-pet" / "pet.json"
        self.sibling.parent.mkdir(parents=True)
        self.sibling.write_bytes(b"keep")

    def tearDown(self):
        self.assertEqual(self.sibling.read_bytes(), b"keep")
        self.assertEqual((self.source / "pet.json").read_bytes(), b"{}")

    def test_round_trip_and_no_replacement(self):
        self.assertEqual(install(self.source), self.target)
        for path in self.source.iterdir():
            self.assertEqual((self.target / path.name).read_bytes(), path.read_bytes())
        with self.assertRaises(FileExistsError):
            install(self.source)
        self.assertEqual(uninstall(self.source), self.target)
        self.assertFalse(self.target.exists())

    def test_fallback_home_and_png(self):
        del os.environ["CODEX_HOME"]
        (self.source / "spritesheet.webp").rename(self.source / "spritesheet.png")
        expected = self.home.parent / ".codex" / "pets" / self.source.name
        self.assertEqual(install(self.source), expected)
        self.assertEqual(uninstall(self.source), expected)

    def test_existing_file_and_dangling_link(self):
        self.target.write_bytes(b"existing")
        with self.assertRaises(FileExistsError):
            install(self.source)
        self.assertEqual(self.target.read_bytes(), b"existing")
        self.target.unlink()
        self.target.symlink_to(self.home / "missing")
        with self.assertRaises(ValueError):
            install(self.source)
        self.assertTrue(self.target.is_symlink())

    def test_symlinked_pets_folder(self):
        other = self.home.parent / "other"
        other.mkdir()
        (other / "pets").symlink_to(self.target.parent, target_is_directory=True)
        os.environ["CODEX_HOME"] = str(other)
        with self.assertRaises(ValueError):
            install(self.source)
        self.assertFalse(self.target.exists())

    def test_uninstall_preserves_unexpected_or_changed_files(self):
        install(self.source)
        extra = self.target / "notes"
        extra.write_bytes(b"extra")
        with self.assertRaises(ValueError):
            uninstall(self.source)
        self.assertEqual(extra.read_bytes(), b"extra")
        extra.unlink()
        sheet = self.target / "spritesheet.webp"
        sheet.write_bytes(b"other data")
        with self.assertRaises(ValueError):
            uninstall(self.source)
        self.assertEqual(sheet.read_bytes(), b"other data")
        sheet.unlink()
        sheet.symlink_to(self.source / sheet.name)
        with self.assertRaises(ValueError):
            uninstall(self.source)
        self.assertTrue(sheet.is_symlink())
        self.assertTrue((self.target / "pet.json").is_file())

    def test_never_remove_source(self):
        os.environ["CODEX_HOME"] = str(self.source.parent.parent)
        with self.assertRaisesRegex(ValueError, "source package"):
            uninstall(self.source)

    def test_failed_copy_does_not_leave_a_partial_package(self):
        with patch("scripts.installation.shutil.copyfileobj", side_effect=[None, OSError()]):
            with self.assertRaises(OSError):
                install(self.source)
        self.assertFalse(self.target.exists())
