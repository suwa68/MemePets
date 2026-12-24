"""Named MemePets animations in playback order, independent of any sheet layout."""

from dataclasses import dataclass
from typing import Mapping, Optional

from PIL import Image


@dataclass(frozen=True)
class Animation:
    """One duration per frame, including repeated frames used to hold a pose."""

    frames: tuple[Image.Image, ...]
    durations_ms: tuple[int, ...]

    def __post_init__(self):
        if not self.frames or len(self.frames) != len(self.durations_ms):
            raise ValueError("An animation needs one duration per frame and at least one frame")
        if any(type(ms) is not int or ms <= 0 for ms in self.durations_ms):
            raise ValueError("Frame durations must be positive integer milliseconds")
        size = self.frames[0].size
        if any(frame.mode != "RGBA" or frame.size != size for frame in self.frames):
            raise ValueError("Frames in an animation must be equally sized RGBA images")


@dataclass(frozen=True)
class AnimationSet:
    """Clips by action, plus optional gaze poses clockwise from up and a resting pose."""

    clips: Mapping[str, Animation]
    gaze: tuple[Image.Image, ...] = ()
    neutral: Optional[Image.Image] = None
