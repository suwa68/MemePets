"""Protect the gestures in Yajuu Senpai's approved v1 design."""

import unittest
from pathlib import Path

from PIL import ImageOps

from scripts.atlas import HEIGHT, TIMING, WIDTH, read_manifest, validate_package
from scripts.gallery import animation_rows

PET = Path(__file__).resolve().parents[1] / "pets/yajuu-senpai"


class YajuuSenpaiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frames = dict(animation_rows(PET))

    def test_approved_v1_package_has_no_motion_warnings(self):
        self.assertEqual(read_manifest(PET).get("spriteVersionNumber", 1), 1)
        self.assertEqual(validate_package(PET), [])

    def test_left_run_mirrors_each_rightward_stride_in_order(self):
        mirrored = [ImageOps.mirror(frame) for frame in self.frames["running-right"]]
        self.assertEqual(self.frames["running-left"], mirrored)

    def test_review_holds_the_glare_for_300_ms(self):
        review = self.frames["review"]
        self.assertEqual(review[2], review[3])
        self.assertNotEqual(review[1], review[2])
        self.assertNotEqual(review[3], review[4])
        self.assertEqual(sum(TIMING["review"][2:4]), 300)

    def test_roar_keeps_both_feet_planted(self):
        # The shoes occupy the bottom quarter of each jumping frame.
        feet = (0, HEIGHT * 3 // 4, WIDTH, HEIGHT)
        first, *rest = self.frames["jumping"]
        stance = first.crop(feet)
        self.assertIsNotNone(stance.getbbox())
        for frame in rest:
            self.assertEqual(frame.crop(feet), stance)
