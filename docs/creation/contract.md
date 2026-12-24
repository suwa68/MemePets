# Codex pet format

[Back to the project](../../README.md) · **English** · [繁體中文](contract.zh-TW.md) · [日本語](contract.ja.md)

The [Yajuu Senpai package](../../pets/yajuu-senpai/) uses the nine-row **v1** format documented in the [public OpenAI pet contract](https://github.com/openai/skills/blob/main/skills/.curated/hatch-pet/references/codex-pet-contract.md). It has no pointer-following poses. Desktop 26.1123.92249 for macOS recognizes both formats at runtime. Its bundled hatch-pet workflow requires v2 for new generations.

| Layout | `spriteVersionNumber` in `pet.json` | Size (px) | Extra cells |
| --- | --- | --- | --- |
| v1 | `1` or omitted | 1536 × 1872 | Leave unused cells transparent |
| v2 | `2` | 1536 × 2288 | Neutral pose at (0, 6) and 16 clockwise directions in rows 9–10 |

Both layouts use a single transparent, non-animated sheet, eight 192 × 208 cells across. Coordinates use zero-based (row, column). Playback starts in column 0. In v2 the look sequence starts at up, advances by 22.5° and reaches down at (10, 0). The neutral cell is outside the idle loop.

## Animation rows

The table uses the [base frame timings](https://github.com/openai/skills/blob/main/skills/.curated/hatch-pet/references/animation-rows.md) in milliseconds. The README loops use these timings. The viewer's **App timing** setting applies the inspected Desktop build's sixfold idle duration.

<!-- BEGIN GENERATED TIMING -->

| Row | State | Slots | Frame durations (ms) | Cycle (ms) |
| --- | --- | ---: | --- | ---: |
| 0 | `idle` | 6 | 280, 110, 110, 140, 140, 320 | 1,100 |
| 1 | `running-right` | 8 | 7 × 120, 220 | 1,060 |
| 2 | `running-left` | 8 | 7 × 120, 220 | 1,060 |
| 3 | `waving` | 4 | 3 × 140, 280 | 700 |
| 4 | `jumping` | 5 | 4 × 140, 280 | 840 |
| 5 | `failed` | 8 | 7 × 140, 240 | 1,220 |
| 6 | `waiting` | 6 | 5 × 150, 260 | 1,010 |
| 7 | `running` | 6 | 5 × 120, 220 | 820 |
| 8 | `review` | 6 | 5 × 150, 280 | 1,030 |

<!-- END GENERATED TIMING -->

In `review`, Yajuu Senpai holds the same expression in cells (8, 2) and (8, 3). Count both slots even though the poses match. See the [character notes](../designs/yajuu-senpai/README.md) for each action.

After editing [`TIMING`](../../scripts/adapters/codex/atlas.py), run `gallery` for each pet to refresh the WebPs, both offline tools, these tables and [marked numbers in design notes](../designs/README.md#english). Run `check` to verify the results. To update only the documentation, run `.venv/bin/python scripts/pet.py timing-docs`.

## Directory layout

The installed folder contains only `pet.json` and `spritesheet.webp`. Its name matches the manifest ID. The same ID identifies the artist's credit file in the repository. For example, [Yajuu Senpai](../../pets/yajuu-senpai/) has a separate [credit file](../../credits/yajuu-senpai.json). The [creator guide](creating-a-pet.md) covers assembly, attribution and previews.
