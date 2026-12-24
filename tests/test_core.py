"""Exercise the shared tools without any platform package or state table."""

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.core.animation import Animation, AnimationSet
from scripts.core.gallery import check_gallery, write_gallery


class CoreTests(unittest.TestCase):
    def test_custom_action_with_its_own_size_and_timing(self):
        first = Image.new("RGBA", (27, 19), (25, 50, 100, 128))
        last = Image.new("RGBA", first.size, "orange")
        snack = Animation((first, first, last), (90, 220, 140))
        animations = AnimationSet({"eat": snack})
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, destination = root / "source", root / "gallery"
            source.mkdir()
            write_gallery(source, destination, animations.clips)
            check_gallery(source, destination, animations.clips)
            self.assertEqual(list(destination.iterdir()), [destination / "eat.webp"])
            with Image.open(destination / "eat.webp") as output:
                self.assertEqual(output.size, first.size)
                self.assertEqual(output.n_frames, 3)
                for index, frame in enumerate(snack.frames):
                    output.seek(index)
                    self.assertEqual(output.convert("RGBA").tobytes(), frame.tobytes())
                    self.assertEqual(output.info["duration"], snack.durations_ms[index])

    def test_bad_frame_data_cannot_silently_lose_slots(self):
        frame = Image.new("RGBA", (12, 20))
        for frames, times in (
            ((), ()), ((frame, frame), (80,)), ((frame,), (80, 80)),
            ((frame,), (0,)), ((frame,), (True,)), ((frame,), (1.5,)),
            ((frame, frame.resize((16, 16))), (100, 100)),
            ((frame.convert("RGB"),), (80,)),
        ):
            with self.subTest(times=times), self.assertRaises(ValueError):
                Animation(frames, times)

    def test_clip_names_cannot_escape_the_gallery(self):
        frame = Image.new("RGBA", (16, 16), "red")
        clip = Animation((frame, frame), (100, 150))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("../outside", "unsafe/name", r"..\outside", ""):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    write_gallery(root / "source", root / "gallery", {name: clip})
            self.assertEqual(list(root.iterdir()), [])
