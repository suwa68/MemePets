# Yajuu Senpai · 野獣先輩

[Project home](../../../README.md) · **English** · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md)

On the sofa, he waits for your reply. In the blue suit, he’s working. When the eyes slide sideways and stay there, your code is under review.

## All 9 animations

| Codex | Moves | Reactions |
| :---: | :---: | :---: |
| <img src="../../../previews/yajuu-senpai/waiting.webp" width="112" alt="Sitting back on the sofa and glancing up"><br>Waiting | <img src="../../../previews/yajuu-senpai/idle.webp" width="112" alt="Yajuu Senpai blinking at desktop size"><br>Idle | <img src="../../../previews/yajuu-senpai/waving.webp" width="112" alt="One finger points up, out and down"><br>Pointing |
| <img src="../../../previews/yajuu-senpai/running.webp" width="112" alt="Dancing in the blue suit with both elbows out"><br>INMU KING | <img src="../../../previews/yajuu-senpai/running-left.webp" width="112" alt="Running to the left"><br>Run left | <img src="../../../previews/yajuu-senpai/jumping.webp" width="112" alt="Tilting the head back to roar with both feet planted"><br>Roar |
| <img src="../../../previews/yajuu-senpai/review.webp" width="112" alt="Eyes sliding sideways and holding before a blink"><br>Review | <img src="../../../previews/yajuu-senpai/running-right.webp" width="112" alt="Running to the right"><br>Run right | <img src="../../../previews/yajuu-senpai/failed.webp" width="112" alt="Throwing the head back and folding over with hands on knees"><br>Tired |

**[Install Yajuu Senpai](../../install/install.md)**

In the downloaded project, open the [offline viewer](../../../previews/index.html#yajuu-senpai). Press **K** to play or pause and **←** or **→** to step through frames.

## Silhouette and color

<img src="../../../previews/yajuu-senpai/idle.webp" width="112" alt="Yajuu Senpai blinking at desktop size"> <img src="../../../previews/yajuu-senpai/idle.webp" width="192" alt="Full-body idle pose at native size">

Desktop (112 px wide) / Native (192 × 208 px)

- **Head and face.** Short, dark hair forms a stepped arc above the brows. Keep the half-lidded eyes, sideways glance and nearly level mouth. A few pixels in the eyelids carry the change from idle to review.
- **Proportions and clothing.** The head takes up about half the standing figure’s height. Short limbs and a broad stance keep the pose readable. A navy T-shirt, white shorts and dark sneakers carry through both runs. Only the INMU KING dance gets a blue suit and open white collar.

These shades come from the first frames of `idle` and `running` on the approved sheet. From left to right, they represent hair, skin, T-shirt, shorts, sneakers and suit.

![Hair #32262C, skin #DD9A67, T-shirt #312B45, shorts #EFEAEC, sneakers #1E1A1B, suit #0A206D](palette.svg)

## Animation notes

[**`yajuu-senpai`**](../../../pets/yajuu-senpai/) · v1 · <!--timing:loops-->9<!--/timing--> approved loops · <!--timing:frames-->57<!--/timing--> frames · [Frame timings](../../creation/contract.md#animation-rows)

| State | What to preserve |
| --- | --- |
| `waiting` | **That sofa** · <!--timing:waiting.frames-->6<!--/timing--> frames · <!--timing:waiting.ms-->1,010<!--/timing--> ms per loop<br>He sinks into the dark cushions, blinks and looks up. Keep the armrests still so the small head movement signals that he’s waiting for you. |
| `running` | **INMU KING** · <!--timing:running.frames-->6<!--/timing--> frames · <!--timing:running.ms-->820<!--/timing--> ms per loop<br>Both hands stay behind his head. He bends his knees twice, then kicks one foot forward on frame 05. Keep the elbows wide enough to see the dance at 112 px. |
| `review` | **野獣の眼光** · <!--timing:review.frames-->6<!--/timing--> frames · <!--timing:review.ms-->1,030<!--/timing--> ms per loop<br>The body barely moves. The eyes turn, hold for <!--timing:review.ms:3-4-->300<!--/timing--> ms across frames 03 and 04, then blink on 05. That pause is the punch line. |
| `idle` | **Blink and breathe** · <!--timing:idle.frames-->6<!--/timing--> frames · <!--timing:idle.ms-->1,100<!--/timing--> ms per loop<br>Watch the shoulders rise and the eyes close on frame 03. The feet stay planted as he settles back into frame 01. At desktop size, the eyes and the line of the mouth should still read separately. |
| `running-right` | **Rightward stride** · <!--timing:running-right.frames-->8<!--/timing--> frames · <!--timing:running-right.ms-->1,060<!--/timing--> ms per loop<br>The forward foot and opposite arm reach out together. Let the gap between the legs open on the long strides so the direction is clear. |
| `running-left` | **Leftward stride** · <!--timing:running-left.frames-->8<!--/timing--> frames · <!--timing:running-left.ms-->1,060<!--/timing--> ms per loop<br>Each frame mirrors the matching rightward frame. Keep the order and the footfalls in sync when changing direction. |
| `waving` | **こ↑こ↓** · <!--timing:waving.frames-->4<!--/timing--> frames · <!--timing:waving.ms-->700<!--/timing--> ms per loop<br>The pointing finger follows the two accents. Let it reach up, swing out and finish pointing down. Hold the downward point to land the second accent. |
| `jumping` | **野獣の咆哮** · <!--timing:jumping.frames-->5<!--/timing--> frames · <!--timing:jumping.ms-->840<!--/timing--> ms per loop<br>He throws his head back and opens his mouth. Keep both shoes planted throughout the roar. The force comes from the head tilt. |
| `failed` | **疲れたもおおおん** · <!--timing:failed.frames-->8<!--/timing--> frames · <!--timing:failed.ms-->1,220<!--/timing--> ms per loop<br>A long complaint ends with both hands on the knees. Let the knees and back bend together so the sudden drop in height reads as exhaustion. |

## Before changing a frame

1. Choose **Sheet timing** in the viewer. The frame numbers here start at 01. The [sheet coordinates](../../creation/contract.md#animation-rows) start at 0. Keep both copies of the glare at `(8, 2)` and `(8, 3)`.
2. In [Compare A/B](../../development-tools/development-tools.md), put the approved sheet in A and the revision in B. Check **Face** during `review` and **Feet** during `jumping`. Step from the last frame back to the first on light and dark backgrounds.
3. Discuss any change to the approved poses or timing before redrawing. Keep the approved sheet intact and working drafts private.

[Pixel art by suwa68](../../../credits/yajuu-senpai.json) · [CC BY-NC 4.0](../../../ASSETS-LICENSE.md) · [Start a design note](../README.md#english)
