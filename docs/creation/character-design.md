# Character design

[Back to the project](../../README.md) · **English** · [繁體中文](character-design.zh-TW.md) · [日本語](character-design.ja.md)

## Full-body prototype

- Use a small palette, a stepped outline and a fully clothed silhouette. Pick one gesture that identifies the character at a glance.
- Show the same pose at **112 px wide** and **192 × 208 px** on light and dark backgrounds. Check the eyes, hands and edges at both sizes. [See Yajuu Senpai](../designs/yajuu-senpai/README.md#silhouette-and-color).
- Share only the cleared prototype. Keep references, permissions, working files and trial history in `private/<pet-id>/`. Preserve the approved version and record which version each trial started from.

## Review motion

Once the maintainer approves the prototype, use the [offline tools](../development-tools/development-tools.md) to check each loop.

- Step through distinct poses. Watch for changes in scale, slipping feet or stray pixels.
- Compare both running directions in playback order. Keep intentional pauses and check the last frame against the first.
- For v2, check all 16 gaze directions clockwise from the top.

[Creating a pet](creating-a-pet.md) · [Sheet format](contract.md) · [Design note template](../designs/README.md#english)
