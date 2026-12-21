"""Exercise timing markers independently of the published design copy."""

import tempfile
import unittest
from pathlib import Path

from scripts.contract import design_timing, timing_updates


class DesignTimingTests(unittest.TestCase):
    def test_summary_loop_and_inclusive_span_use_the_named_animation(self):
        timing = {"step": [150], "look-up": [100, 250, 350, 400]}
        template = (
            "<!--timing:loops-->{}<!--/timing--> loops, <!--timing:frames-->{}<!--/timing--> frames\n"
            "| Look up | <!--timing:look-up.frames-->{}<!--/timing--> frames | "
            "<!--timing:look-up.ms-->{}<!--/timing--> ms per loop |\n"
            "Hold frames 02 and 03 for <!--timing:look-up.ms:2-3-->{}<!--/timing--> ms."
        )
        path = Path("README.en.md")
        expected = template.format(2, 5, 4, "1,100", 600)
        self.assertEqual(design_timing(path, template.format(0, 0, 0, 0, 0), timing), expected)
        self.assertEqual(design_timing(path, expected, timing), expected)

    def test_invalid_fields_ranges_and_unpaired_markers_fail_with_the_filename(self):
        for text in (
            "<!--timing:missing.frames-->0<!--/timing-->",
            "<!--timing:step.fps-->0<!--/timing-->",
            "<!--timing:step.ms:0-1-->0<!--/timing-->",
            "<!--timing:step.ms:2-1-->0<!--/timing-->",
            "<!--timing:step.ms:1-3-->0<!--/timing-->",
            "<!--timing:step.ms-->keep my prose<!--/timing-->",
            "<!--timing:frames-->0",
            "0<!--/timing-->",
        ):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "README.ja.md"):
                design_timing(Path("README.ja.md"), text, {"step": [100, 200]})

    def test_only_pet_notes_are_updated_and_links_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root / "docs/designs/sample"
            folder.mkdir(parents=True)
            note = folder / "README.en.md"
            for page in (note, folder / "draft.md", folder.parent / "README.md"):
                page.write_text("Total <!--timing:frames-->0<!--/timing-->", encoding="utf-8")
            self.assertEqual(list(timing_updates(root)), [note])
            for path in (note, folder, folder.parent):
                with self.subTest(path=path):
                    target = path.rename(root / path.name)
                    path.symlink_to(target, target_is_directory=target.is_dir())
                    with self.assertRaisesRegex(ValueError, "linked"):
                        timing_updates(root)
                    path.unlink()
                    target.rename(path)
