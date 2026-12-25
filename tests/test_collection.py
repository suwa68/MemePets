"""Exercise the public contribution workflow in a disposable checkout."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

from scripts.adapters.codex.package import viewer_entry
from scripts.atlas import TIMING, V2_STATES
from scripts.collection import INDEX_TAG, SPEC_TAG, collection_pages, design_record, read_credit
from scripts.contract import BEGIN, END, contract_updates, timing_rows

ROOT = Path(__file__).resolve().parents[1]
CC_URL = "https://creativecommons.org/licenses/by-nc/4.0/"


class PublicListingsTests(unittest.TestCase):
    def test_every_pet_is_credited_and_listed_in_at_least_one_readme(self):
        credits = (ROOT / "CONTRIBUTORS.md").read_text(encoding="utf-8")
        readmes = [
            path.read_text(encoding="utf-8")
            for path in (ROOT / "README.md", ROOT / "README.zh-TW.md", ROOT / "README.ja.md")
            if path.is_file()
        ]
        for pet in (ROOT / "pets").iterdir():
            if not pet.is_dir():
                continue
            with self.subTest(pet=pet.name):
                self.assertIn(f"(credits/{pet.name}.json)", credits)
                self.assertTrue(
                    any(f"(pets/{pet.name}/)" in text for text in readmes),
                    f"Link to pets/{pet.name}/ from at least one README (English, 繁體中文 or 日本語).",
                )


class CollectionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.pet_id = "test-fox"
        self.credit = {"artist": "Test Artist", "source": "Original test art", "license": "CC BY-NC 4.0"}
        self.credit_path = self.root / "credits" / f"{self.pet_id}.json"
        self.credit_path.parent.mkdir()
        (self.root / "docs/designs").mkdir(parents=True)

    def copy_checkout(self):
        """Copy the published pet and tools only for tests that invoke the CLI."""
        for name in ("scripts", "pets/yajuu-senpai", "previews/yajuu-senpai"):
            shutil.copytree(ROOT / name, self.root / name,
                            ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        self.design = self.root / "docs/designs/yajuu-senpai/README.md"
        self.design.parent.mkdir()
        self.design.write_bytes(b"# Test design\r\n\r\nLeave 42 unmarked.\r\n")
        for name in ("previews/index.html", "previews/compare.html", "previews/tools.css", "previews/tools.js",
                     "credits/yajuu-senpai.json"):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, self.root / name)
        # Only Yajuu Senpai is copied, even when the published pickers list more pets.
        for page, html in collection_pages(self.root).items():
            page.write_text(html, encoding="utf-8")
        self.home = self.root / "isolated-home"

    def cli(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, "-B", "scripts/pet.py", *args], cwd=self.root,
            env={**os.environ, "CODEX_HOME": str(self.home)}, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result

    def write_credit(self, **changes):
        self.credit_path.write_text(json.dumps(self.credit | changes), encoding="utf-8")

    def test_design_needs_one_nonempty_file_in_any_supported_language(self):
        directory = self.root / "docs/designs" / self.pet_id
        with self.assertRaisesRegex(ValueError, "non-empty design"):
            design_record(self.root, self.pet_id)
        directory.mkdir()
        for name in ("README.md", "README.en.md", "README.zh-TW.md", "README.ja.md"):
            with self.subTest(name=name):
                path = directory / name
                path.write_text("\ufeff \t\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "non-empty design"):
                    design_record(self.root, self.pet_id)
                path.write_text("# Design", encoding="utf-8")
                self.assertEqual(design_record(self.root, self.pet_id), path)
                path.unlink()

    def test_design_rejects_linked_notes_and_directories(self):
        directory = self.root / "docs/designs" / self.pet_id
        target = self.root / "elsewhere"
        target.mkdir()
        (target / "README.md").write_text("Private notes", encoding="utf-8")
        directory.symlink_to(target, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "linked design"):
            design_record(self.root, self.pet_id)
        directory.unlink()
        directory.mkdir()
        (directory / "README.md").write_text("Public notes", encoding="utf-8")
        (directory / "README.ja.md").symlink_to(target / "README.md")
        with self.assertRaisesRegex(ValueError, "linked design"):
            design_record(self.root, self.pet_id)

    def test_required_credit_fields_and_invalid_values(self):
        self.write_credit()
        self.assertEqual(read_credit(self.root, self.pet_id), self.credit | {"licenseUrl": CC_URL})
        for field in ("artist", "source", "license"):
            with self.subTest(missing=field), self.assertRaises(ValueError):
                partial = {k: v for k, v in self.credit.items() if k != field}
                self.credit_path.write_text(json.dumps(partial), encoding="utf-8")
                read_credit(self.root, self.pet_id)
        for field, value in [
            ("artist", "  "), ("artist", False), ("source", ""), ("source", ["source"]),
            ("license", "MIT"), ("license", "CC BY-NC 4.0 "), ("license", None),
            ("licenseUrl", ""), ("licenseUrl", False), ("licenseUrl", "https://example.org/terms"),
            ("changes", 1), ("changes", "\t"), ("unexpected", "extra"),
        ]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.write_credit(**{field: value})
                read_credit(self.root, self.pet_id)

    def test_custom_license_requires_a_name_and_https_terms(self):
        terms = {"license": "Artist terms · 個別授權", "licenseUrl": "https://example.org/terms#art"}
        self.write_credit(**terms)
        self.assertEqual(read_credit(self.root, self.pet_id), self.credit | terms)
        for name in ("", " ", " Artist terms", "Terms\nOther", "CC BY-NC 4.0 "):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "license"):
                self.write_credit(**(terms | {"license": name}))
                read_credit(self.root, self.pet_id)
        for url in ("", 42, None, CC_URL, "terms.md", "//example.org", "https://",
                    "http://example.org/terms", "javascript:alert(1)", "file:///terms",
                    "https://name@example.org", "https://example.org:99999", "https://[bad",
                    "https://localhost", "https://127.0.0.1/terms", "https://example..org/terms",
                    "https://example.org/a b", "https://example.org/\nterms", "https://example.org\\path"):
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "licenseUrl|reserved"):
                self.write_credit(license=terms["license"], licenseUrl=url)
                read_credit(self.root, self.pet_id)

    def test_legacy_credit_resolves_without_rewriting_or_leaking_to_local_files(self):
        self.copy_checkout()
        package = self.root / "pets/yajuu-senpai"
        path = self.root / "credits/yajuu-senpai.json"
        legacy = json.loads(path.read_text(encoding="utf-8"))
        legacy.pop("licenseUrl", None)
        original = json.dumps(legacy).encode("utf-8")
        path.write_bytes(original)
        self.cli("check")
        self.assertEqual(viewer_entry(self.root, package)["licenseUrl"], CC_URL)
        self.cli("package", package)
        with ZipFile(self.root / "output/yajuu-senpai.zip") as archive:
            self.assertIn(CC_URL, archive.comment.decode("utf-8"))
        self.assertEqual(path.read_bytes(), original)
        local = self.root / "local" / package.name
        shutil.copytree(package, local)
        self.assertEqual(set(viewer_entry(self.root, local)), {"id", "name"})

    def test_credit_requires_a_regular_file_and_unambiguous_fields(self):
        with self.assertRaises(ValueError):
            read_credit(self.root, self.pet_id)
        target = self.root / "other-credit.json"
        target.write_text(json.dumps(self.credit), encoding="utf-8")
        self.credit_path.symlink_to(target)
        with self.assertRaises(ValueError):
            read_credit(self.root, self.pet_id)
        self.credit_path.unlink()
        duplicate = '{"artist":"Another artist",' + json.dumps(self.credit)[1:]
        self.credit_path.write_text(duplicate, encoding="utf-8")
        with self.assertRaises(ValueError):
            read_credit(self.root, self.pet_id)

    def test_runtime_archive_keeps_credits_outside_the_install_directory(self):
        self.copy_checkout()
        package = self.root / "pets/yajuu-senpai"
        credit = read_credit(self.root, package.name)
        self.assertEqual(credit["artist"], "suwa68")
        self.assertEqual(credit["license"], "CC BY-NC 4.0")
        self.cli("package", package)
        path = self.root / "output" / f"{package.name}.zip"
        with ZipFile(path) as archive:
            files = ("pet.json", "spritesheet.webp")
            self.assertCountEqual(archive.namelist(), [f"{package.name}/{name}" for name in files])
            for name in files:
                original = (ROOT / "pets" / package.name / name).read_bytes()
                self.assertEqual(archive.read(f"{package.name}/{name}"), original)
                self.assertEqual((package / name).read_bytes(), original)
            comment = archive.comment.decode("utf-8")
            for value in ("野獣先輩", "suwa68", credit["source"], "CC BY-NC 4.0", CC_URL):
                self.assertIn(value, comment)
        self.assertFalse(self.home.exists())
        original = path.read_bytes()
        credit["changes"] = "改" * 22000
        (self.root / "credits/yajuu-senpai.json").write_text(json.dumps(credit), encoding="utf-8")
        for args in (("check",), ("package", package)):
            self.assertIn("ZIP comment limit", self.cli(*args, success=False).stderr)
        self.assertEqual(path.read_bytes(), original)
        (self.root / "credits/yajuu-senpai.json").unlink()
        self.cli("package", package, success=False)
        self.assertEqual(path.read_bytes(), original)

    def test_preview_rejects_missing_linked_or_incomplete_assets(self):
        self.copy_checkout()
        package = self.root / "pets/yajuu-senpai"
        previews = self.root / "previews"
        script = previews / "tools.js"
        original = script.rename(self.root / "original.js")
        self.assertIn("tools.js", self.cli("check", success=False).stderr)
        self.cli("preview", package, success=False)
        script.symlink_to(original)
        self.assertIn("linked", self.cli("check", success=False).stderr)
        self.cli("preview", package, success=False)
        script.unlink()
        original.rename(script)
        index = previews / "index.html"
        template = index.read_text(encoding="utf-8")
        for hook in ('<nav id="tools-nav">', 'href="tools.css"', 'const embedded = "";', INDEX_TAG, SPEC_TAG):
            with self.subTest(hook=hook):
                index.write_text(template.replace(hook, ""), encoding="utf-8")
                self.cli("preview", package, success=False)
        self.assertFalse((self.root / "build").exists())

    def test_stale_animation_data_is_rejected_and_refreshed_offline(self):
        self.copy_checkout()

        def spec(html):
            self.assertEqual(html.count(SPEC_TAG), 1)
            return json.loads(html.split(SPEC_TAG)[1].split("</script>")[0])

        for name in ("index.html", "compare.html"):
            page = self.root / "previews" / name
            original = page.read_text(encoding="utf-8")
            expected = spec(original)
            self.assertEqual(expected["timing"], [[key, times] for key, times in TIMING.items()])
            before, rest = original.split(SPEC_TAG)
            _, after = rest.split("</script>", 1)
            page.write_text(before + SPEC_TAG + "{}</script>" + after, encoding="utf-8")
            self.assertIn(name, self.cli("check", success=False).stderr)
            if name == "index.html":
                self.cli("preview", self.root / "pets/yajuu-senpai")
                exported = (self.root / "build/yajuu-senpai.html").read_text(encoding="utf-8")
                self.assertEqual(spec(exported), expected)
            rebuilt = collection_pages(self.root)[page]
            self.assertEqual(rebuilt, original)
            page.write_text(rebuilt, encoding="utf-8")

    def write_stale_contract(self, name, header, newline="\n"):
        path = self.root / "docs/creation" / name
        path.parent.mkdir(exist_ok=True)
        text = newline.join([
            f"# Notes for {name}", "", BEGIN, "",
            header, "| --- | --- | ---: | --- | ---: |", "| 0 | `old` | 1 | 99 | 99 |",
            "", END, "", "Keep this paragraph.", "",
        ])
        path.write_bytes(text.encode("utf-8"))
        return path

    def test_timing_rows_keep_order_and_count_every_slot(self):
        timing = {"turn": [200, 100, 100], "hold": [350, 350, 350, 50]}
        self.assertEqual(timing_rows(timing), [
            "| 0 | `turn` | 3 | 200, 100, 100 | 400 |",
            "| 1 | `hold` | 4 | 3 × 350, 50 | 1,100 |",
        ])

    def test_check_reports_stale_contract_and_gallery_preserves_localized_text(self):
        self.copy_checkout()
        zh = self.write_stale_contract("contract.zh-TW.md", "| 列 | 動作 | 格數 | 時間 | 合計 |", "\r\n")
        stale = zh.read_bytes()
        self.assertIn(zh.name, self.cli("check", success=False).stderr)
        self.assertEqual(zh.read_bytes(), stale)
        en = self.write_stale_contract("contract.md", "| Row | Action | Frames | Timing | Total |")
        ja = self.write_stale_contract("contract.ja.md", "| 行 | 動作 | コマ数 | 時間 | 合計 |")
        originals = {path: path.read_bytes() for path in (en, ja, zh)}
        self.cli("gallery", self.root / "pets/yajuu-senpai")
        for path, original in originals.items():
            with self.subTest(name=path.name):
                before, after = original.split(b"| 0 | `old` | 1 | 99 | 99 |")
                updated = path.read_bytes()
                self.assertTrue(updated.startswith(before) and updated.endswith(after))
                rows = updated[len(before):-len(after)].decode("utf-8")
                self.assertEqual(re.findall(r"`([^`]+)`", rows), list(TIMING))
                if path == zh:
                    self.assertNotIn("\n", rows.replace("\r\n", ""))
        self.cli("check")

    def test_check_and_gallery_sync_only_marked_design_values(self):
        self.copy_checkout()
        unmarked = self.design.read_bytes()
        translation = self.design.with_name("README.ja.md")
        note = ("\ufeff# 待機中\r\n\r\n全 <!--timing:idle.frames-->{}<!--/timing--> コマ、"
                "合計 <!--timing:idle.ms-->{:,}<!--/timing--> ミリ秒。\r\n")
        stale = note.format(999, 999).encode("utf-8")
        translation.write_bytes(stale)
        self.assertIn(translation.name, self.cli("check", success=False).stderr)
        self.assertEqual(translation.read_bytes(), stale)
        self.cli("gallery", self.root / "pets/yajuu-senpai")
        expected = note.format(len(TIMING["idle"]), sum(TIMING["idle"]))
        self.assertEqual(translation.read_bytes(), expected.encode("utf-8"))
        self.assertEqual(self.design.read_bytes(), unmarked)
        self.cli("check")

    def test_timing_docs_updates_only_existing_language_without_pets(self):
        self.copy_checkout()
        (self.root / "pets").rename(self.root / "unused")
        page = self.write_stale_contract("contract.ja.md", "| 行 | 動作 | コマ数 | 時間 | 合計 |")
        self.cli("timing-docs")
        self.assertEqual(list(page.parent.iterdir()), [page])
        self.assertEqual(re.findall(r"`([^`]+)`", page.read_text(encoding="utf-8")), list(TIMING))
        self.assertEqual(contract_updates(self.root), {})

        page.unlink()
        design = self.design.rename(self.design.with_name("README.zh-TW.md"))
        note = ("共 <!--timing:frames-->{}<!--/timing--> 格，"
                "眼神停留 <!--timing:review.ms:3-4-->{:,}<!--/timing--> 毫秒。")
        design.write_text(note.format(999, 999), encoding="utf-8")
        self.cli("timing-docs")
        self.assertEqual(list(design.parent.iterdir()), [design])
        expected = note.format(sum(map(len, TIMING.values())), sum(TIMING["review"][2:4]))
        self.assertEqual(design.read_text(encoding="utf-8"), expected)

    def test_invalid_timing_block_cannot_overwrite_prose_or_other_translations(self):
        self.copy_checkout()
        en = self.write_stale_contract("contract.md", "| Row | Action | Frames | Timing | Total |")
        original = en.read_bytes()
        ja = en.with_name("contract.ja.md")
        source = original.decode("utf-8")
        for broken in (source.replace(BEGIN, ""), source + END,
                       source.replace(END, "Keep these notes.\n" + END)):
            with self.subTest(broken=broken):
                ja.write_text(broken, encoding="utf-8")
                self.assertIn(ja.name, self.cli("timing-docs", success=False).stderr)
                self.assertEqual(ja.read_text(encoding="utf-8"), broken)
                self.assertEqual(en.read_bytes(), original)

    def test_timing_documents_refuse_linked_files_and_directories(self):
        page = self.write_stale_contract("contract.md", "| Row | Action | Frames | Timing | Total |")
        for path in (page, page.parent, page.parent.parent):
            with self.subTest(path=path):
                target = path.rename(self.root / f"other-{path.name}")
                path.symlink_to(target, target_is_directory=target.is_dir())
                with self.assertRaisesRegex(ValueError, "linked"):
                    contract_updates(self.root)
                path.unlink()
                target.rename(path)

    def test_gallery_and_check_refuse_linked_viewers(self):
        self.copy_checkout()
        package = self.root / "pets/yajuu-senpai"
        for name in ("index.html", "compare.html"):
            with self.subTest(name=name):
                page = self.root / "previews" / name
                target = page.rename(self.root / name)
                original = target.read_bytes()
                page.symlink_to(target)
                for args in (("check",), ("gallery", package)):
                    self.assertIn("linked", self.cli(*args, success=False).stderr)
                self.assertTrue(page.is_symlink())
                self.assertEqual(target.read_bytes(), original)
                page.unlink()
                target.rename(page)

    def test_new_v2_pet_with_one_localized_design(self):
        self.copy_checkout()
        # Temporary geometry only. No test artwork goes into the real pets tree.
        frames = self.root / "private" / self.pet_id / "frames"
        for row, (state, count) in enumerate(V2_STATES.items()):
            (frames / state).mkdir(parents=True)
            for col in range(count):
                cell = Image.new("RGBA", (192, 208))
                cell.paste((20 * row, 12 * col, 170, 255), (48, 60, 135, 180))
                cell.save(frames / state / f"{col:02}.png")
        manifest = {
            "id": self.pet_id, "displayName": "Test Fox", "description": "Temporary test pet",
            "spriteVersionNumber": 2, "spritesheetPath": "spritesheet.webp",
        }
        package = self.root / "pets" / self.pet_id
        package.mkdir()
        (package / "pet.json").write_text(json.dumps(manifest), encoding="utf-8")
        design = self.root / "docs/designs" / self.pet_id
        design.mkdir()
        (design / "README.zh-TW.md").write_text("# 測試狐", encoding="utf-8")
        artist = "Artist </script> & Artist B"
        terms = {"license": "Artist terms", "licenseUrl": "https://example.org/fox#terms"}
        self.write_credit(artist=artist, changes="Revised wave", **terms)
        self.cli("assemble", frames, package / "spritesheet.webp")
        self.cli("check", success=False)  # Missing gallery
        self.cli("gallery", package)
        check = self.cli("check")
        self.assertIn(self.pet_id, check.stdout)
        self.assertIn("yajuu-senpai", check.stdout)
        viewer = (self.root / "previews/index.html").read_text(encoding="utf-8")
        entries = json.loads(viewer.split(INDEX_TAG)[1].split("</script>")[0])
        by_id = {entry["id"]: entry for entry in entries}
        self.assertEqual(set(by_id), {"yajuu-senpai", self.pet_id})
        self.assertEqual(by_id["yajuu-senpai"]["author"], "suwa68")
        self.assertEqual(by_id["yajuu-senpai"]["licenseUrl"], CC_URL)
        self.assertEqual(by_id[self.pet_id], {
            "id": self.pet_id, "name": manifest["displayName"],
            "author": artist, "source": self.credit["source"], "changes": "Revised wave", **terms,
        })
        for name in ("index.html", "compare.html"):
            with self.subTest(name=name):
                page = self.root / "previews" / name
                original = page.read_text(encoding="utf-8")
                self.assertEqual(json.loads(original.split(INDEX_TAG)[1].split("</script>")[0]), entries)
                page.write_text(original.replace(terms["licenseUrl"], CC_URL), encoding="utf-8")
                self.assertIn(name, self.cli("check", success=False).stderr)
                page.write_text(original, encoding="utf-8")
        tools = self.root / "previews/tools.js"
        with tools.open("a", encoding="utf-8") as script:
            script.write(r"// Preserve $1 and \1 in inline source.")
        self.cli("preview", package)
        html = (self.root / "build" / f"{self.pet_id}.html").read_text(encoding="utf-8")
        for name in ("tools.css", "tools.js"):
            self.assertIn((self.root / "previews" / name).read_text(encoding="utf-8"), html)
        for hook in ('href="tools.css"', 'src="tools.js"', '<nav id="tools-nav">',
                     'href="compare.html"', 'href="index.html"'):
            self.assertNotIn(hook, html)
        policy = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', html).group(1)
        self.assertIn("default-src 'none'", policy)
        self.assertIn("img-src data: blob:", policy)
        self.assertNotIn("'self'", policy)
        self.assertNotIn("suwa68", html)
        self.assertNotIn(CC_URL, html)
        self.assertNotIn(artist, html)
        self.assertEqual(json.loads(html.split(INDEX_TAG)[1].split("</script>")[0]), [by_id[self.pet_id]])
        self.assertIn("Revised wave", html)
        self.assertEqual(html.count('const embedded = "data:image/webp;base64,'), 1)
        self.cli("package", package)
        with ZipFile(self.root / "output" / f"{self.pet_id}.zip") as archive:
            names = [f"{self.pet_id}/{name}" for name in ("pet.json", "spritesheet.webp")]
            self.assertCountEqual(archive.namelist(), names)
            self.assertEqual(json.loads(archive.read(names[0])), manifest)
            comment = archive.comment.decode("utf-8")
            for value in (manifest["displayName"], artist, self.credit["source"], *terms.values(), "Revised wave"):
                self.assertIn(value, comment)
            self.assertNotIn("CC BY-NC", comment)
            self.assertNotIn(CC_URL, comment)
            self.assertNotIn("suwa68", comment)
        self.assertFalse(self.home.exists())
        self.cli("install", package)
        self.cli("validate", self.home / "pets" / self.pet_id)
        self.cli("uninstall", package)
        self.assertFalse((self.home / "pets" / self.pet_id).exists())
        unmatched = self.root / "credits/unmatched.json"
        unmatched.write_text(json.dumps(self.credit), encoding="utf-8")
        self.assertIn(unmatched.name, self.cli("check", success=False).stderr)
        unmatched.unlink()
        self.write_credit(artist="Updated")
        self.assertIn("Stale viewer", self.cli("check", success=False).stderr)
        self.write_credit(license="MIT")
        self.assertIn("CC BY-NC", self.cli("check", success=False).stderr)
