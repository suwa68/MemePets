# Preview and compare artwork

[Back to the project](../../README.md) · **English** · [繁體中文](development-tools.zh-TW.md) · [日本語](development-tools.ja.md)

[Download the whole project](https://api.github.com/repos/suwa68/inmu-codex-pet/zipball) and unzip it. Open the `previews` folder and double-click either HTML file. Both tools run in your browser without a terminal or server. Your files stay on your computer.

## Preview one version

Open [`index.html`](../../previews/index.html) and select `running` to see Yajuu Senpai dance to INMU KING. Choose **Native** and click thumbnail **05** to stop mid-kick.

![Sprite viewer with running selected on the left, Yajuu Senpai in a blue suit at native size and frame 05 highlighted in the strip below](images/sprite-viewer.png)

Press **K** to play or pause and **←** or **→** to step through frames. Switch between **Grid**, **Light** and **Dark** to spot stray pixels. Try **Play jump ×3** or enable **Hover to jump** and move the pointer over the pet. With a full sheet, the pet plays `jumping` three times and returns to `idle`.

## Compare two versions

Try the two included animations to see how long the Beast’s Glare lasts.

1. Open [`compare.html`](../../previews/compare.html). Keep Yajuu Senpai in **A**. Choose **Open B** and select `previews/yajuu-senpai/idle.webp`.
2. Set **Action** to `review` and choose **Dark**. Click **Face**, set **Zoom** to **2×** and drag the shared slider to **03 / 06**.

![Side-by-side comparison at frame 03 with both faces enlarged 2×. A holds the review glare while B blinks.](images/compare-versions.png)

Click **▶** once to advance one frame. The eyes on the right reopen while the glare on the left holds.

If your browser can’t open `idle.webp` frame by frame, use the sample in `index.html` and click **03** and **04** for each action, `review` and `idle`.

Drag on either **Native** view to move both zoom boxes. Use **Face**, **Center** or **Feet** to jump to a detail and **2×**, **4×** or **8×** to inspect it. When a native frame has keyboard focus, the arrow keys move the zoom box.

For your own revisions, choose **Open A** for the original and **Open B** for the new version. **Action** selects a row on a full sheet. A single clip keeps its own frames and follows the shared clock. The shorter version holds its last frame until the loop restarts.

On narrow screens, **Native · fit** means the frame has been scaled down. To check at 192 px, widen the window or select **Native** in the viewer. **Desktop** shows the pet at 112 px.

## Open your own artwork

Choose **Open PNG / WebP** in the viewer or drop files onto a preview. Keep `tools.js` and `tools.css` next to the HTML files.

| Artwork | What to select |
| --- | --- |
| One pose | One 192 × 208 px image |
| One action | One horizontal strip of 2–8 cells, each 192 × 208 px |
| Separate frames | Select up to 8 images of 192 × 208 px together. They play in natural filename order, such as `1.png`, `2.png`, `10.png`. |
| Animated WebP | Try `previews/yajuu-senpai/running.webp`. If your browser cannot decode animated WebP, use a strip or separate frames. |
| Full sheet | 1536 × 1872 px (v1) or 1536 × 2288 px (v2) |

For a single action, choose its name to apply the [frame timings](../creation/contract.md#animation-rows). **App timing** stretches idle frames to six times their base duration. Choose **Sheet timing** for the base durations. If the frame count differs, use **Frame** to set a fixed duration in milliseconds.

The sample and screenshots feature [art by suwa68](../../credits/yajuu-senpai.json) under [CC BY-NC 4.0](../../ASSETS-LICENSE.md). Keep references and permission records private. Only share previews cleared for public use, with credit and a note of any changes.
