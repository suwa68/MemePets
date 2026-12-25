# How MemePets reads animations

[Project home](../../README.md) · [Codex sheet format](../creation/contract.md) · [Contributing](../../CONTRIBUTING.md)

Codex Desktop is the first supported platform. Its two-file package in
`pets/<id>/` is also the artwork source for the current collection. An artist
can still submit one sheet. The tools read it into memory and use the same
frames for every preview.

## Read an action

Run this example from the repository root with Pillow installed.

```python
from pathlib import Path

from scripts.adapters.codex.animation import read_animations
from scripts.adapters.codex.atlas import validate_package

package = Path("pets/yajuu-senpai")
warnings = validate_package(package)
pet = read_animations(package)
glare = pet.clips["inspect"]
print(len(glare.frames), sum(glare.durations_ms))  # 6 frames, 1030 ms
```

[Animation](../../scripts/core/animation.py) pairs each RGBA frame with a
positive duration in milliseconds. Preserve repeated frames. Yajuu Senpai
holds his glare across two 150 ms slots. Dropping either would shorten the
pause. The viewer applies the Desktop idle speed only in **App timing** mode.

The [Codex reader](../../scripts/adapters/codex/animation.py) translates
sheet rows into actions. The [gallery command](../../scripts/gallery.py)
uses the original row names for published WebPs so existing links keep working.

| Codex row and preview name | Shared action |
| --- | --- |
| `idle` | `idle` |
| `running-right` | `walk-right` |
| `running-left` | `walk-left` |
| `waving` | `greet` |
| `jumping` | `celebrate` |
| `failed` | `error` |
| `waiting` | `waiting` |
| `running` | `working` |
| `review` | `inspect` |

On v2 sheets, `pet.gaze` contains 16 poses clockwise from the top.
`pet.neutral` holds the separate resting pose. On v1 sheets these values
are an empty tuple and `None`. The nine public WebPs omit both, so always
read the sheet when you need the full set.

## Add a platform

- A new player can consume an `AnimationSet` directly. Map its events to
  actions and decide how to handle a missing action in the player.
- For another input format, put its reader in `scripts/adapters/<platform>/`.
  Return an `AnimationSet` and keep format rules, packaging and installation
  in that adapter. The [shared tools](../../scripts/core/) accept other frame
  sizes and action names. [The core test](../../tests/test_core.py) shows a
  custom action with its own timing.
- Keep experimental exports under `build/`. Read each pet's
  [artwork credit](../../credits/) with [`read_credit`](../../scripts/core/collection.py)
  and carry its [license](../../ASSETS-LICENSE.md) into the export.
  The current collection check and offline
  pickers still list the Codex packages in `pets/`.
