"""Check the shared actions against Codex sheet coordinates and base timings."""

import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.adapters.codex.animation import read_animations
from scripts.core.animation import AnimationSet


PET = Path(__file__).resolve().parents[1] / "pets/yajuu-senpai"
# Independent of the adapter so swapping two equally long rows fails the test.
ROWS = {
    "idle": (280, 110, 110, 140, 140, 320),
    "walk-right": (120,) * 7 + (220,),
    "walk-left": (120,) * 7 + (220,),
    "greet": (140,) * 3 + (280,),
    "celebrate": (140,) * 4 + (280,),
    "error": (140,) * 7 + (240,),
    "waiting": (150,) * 5 + (260,),
    "working": (120,) * 5 + (220,),
    "inspect": (150,) * 5 + (280,),
}


class CodexAnimationTests(unittest.TestCase):
    def test_v1_actions_preserve_every_slot_and_base_duration(self):
        animations = read_animations(PET)
        self.assertIsInstance(animations, AnimationSet)
        self.assertEqual(animations.gaze, ())
        self.assertIsNone(animations.neutral)
        self.assertEqual(list(animations.clips), list(ROWS))
        with Image.open(PET / "spritesheet.webp") as source:
            sheet = source.convert("RGBA")
        for row, (action, times) in enumerate(ROWS.items()):
            with self.subTest(action=action):
                clip = animations.clips[action]
                self.assertEqual(clip.durations_ms, times)
                self.assertEqual(len(clip.frames), len(times))
                for col, frame in enumerate(clip.frames):
                    x, y = col * 192, row * 208
                    self.assertEqual(frame, sheet.crop((x, y, x + 192, y + 208)))
        glare = animations.clips["inspect"]
        self.assertEqual(glare.frames[2], glare.frames[3])
        self.assertEqual(sum(glare.durations_ms[2:4]), 300)

    def test_v2_keeps_neutral_and_clockwise_gaze_outside_the_loops(self):
        with tempfile.TemporaryDirectory() as temp:
            package = Path(temp) / "sample"
            package.mkdir()
            manifest = {
                "id": "sample", "displayName": "Sample", "description": "Test pattern",
                "spritesheetPath": "spritesheet.png", "spriteVersionNumber": 2,
            }
            (package / "pet.json").write_text(json.dumps(manifest), encoding="utf-8")
            sheet = Image.new("RGBA", (1536, 2288))
            for row, count in enumerate([*map(len, ROWS.values()), 8, 8]):
                for col in range(count):
                    x, y = col * 192, row * 208
                    sheet.paste((row, col, 0, 255), (x + 40, y + 40, x + 130, y + 180))
            sheet.paste("white", (6 * 192 + 40, 40, 6 * 192 + 130, 180))
            sheet.save(package / "spritesheet.png")
            animations = read_animations(package)

        self.assertEqual(list(animations.clips), list(ROWS))
        self.assertEqual(len(animations.clips["idle"].frames), 6)
        self.assertEqual(animations.neutral.getpixel((60, 60)), (255, 255, 255, 255))
        self.assertEqual([pose.getpixel((60, 60)) for pose in animations.gaze],
                         [(row, col, 0, 255) for row in (9, 10) for col in range(8)])
