# Codex 桌寵格式規範

[回到首頁](../../README.zh-TW.md) · [English](contract.md) · **繁體中文** · [日本語](contract.ja.md)

[野獸先輩的套件](../../pets/yajuu-senpai/)採用 [OpenAI 公開的桌寵規格（英文）](https://github.com/openai/skills/blob/main/skills/.curated/hatch-pet/references/codex-pet-contract.md)所列的 **v1** 格式。圖集共有九列，沒有視線跟隨游標的姿勢。macOS 版 Codex Desktop 26.1123.92249 能載入 v1 和 v2 兩種格式。使用這個版本內建的 `hatch-pet` 流程製作新桌寵時，則需要 v2。

| 格式 | `pet.json` 的 `spriteVersionNumber` | 圖集尺寸（像素） | 其他格位 |
| --- | --- | --- | --- |
| v1 | `1` 或省略 | 1536 × 1872 | 未使用的格位都要完全透明 |
| v2 | `2` | 1536 × 2288 | 中立姿勢放在 (0, 6)，第 9、10 列依順時針順序排列 16 個視線方向 |

兩種格式都使用一張背景透明的靜態圖集。每列橫排 8 格，每格 192 × 208 像素。座標寫成（列，欄），兩者從 0 開始編號。每個動作都從第 0 欄開始播放。

v2 的視線從正上方開始，順時針每次轉動 22.5°，到 (10, 0) 時看向正下方。(0, 6) 的中立姿勢不參與待機循環。

## 動畫列與播放時間

下表列出[各畫格的基本播放時間（英文）](https://github.com/openai/skills/blob/main/skills/.curated/hatch-pet/references/animation-rows.md)，單位為毫秒。README 的循環動畫使用表中的時間。預覽器的 **App timing** 會比照上述 Desktop 版本，將待機動作每格的停留時間延長為六倍。

<!-- BEGIN GENERATED TIMING -->

| 列 | 狀態 | 格數 | 各格播放時間（毫秒） | 一輪總長（毫秒） |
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

野獸先輩的 `review` 在 (8, 2) 和 (8, 3) 刻意使用同一個表情，讓「野獣の眼光」多停留一會兒。計算格數時，這兩格都要算進去。各動作的細節請看[角色設計紀錄](../designs/yajuu-senpai/README.zh-TW.md)。

修改 [`TIMING`](../../scripts/adapters/codex/atlas.py) 後，對每隻桌寵執行 `gallery`，就會一併更新 WebP 動畫、兩個離線工具、各語言的規格表和[設計紀錄中標記的數字](../designs/README.md#繁體中文)。最後執行 `check` 確認同步。若只想更新文件，執行 `.venv/bin/python scripts/pet.py timing-docs` 即可。

## 資料夾結構

安裝到電腦上的角色資料夾只放 `pet.json` 和 `spritesheet.webp`，資料夾名稱必須與 `pet.json` 中的 `id` 一致。專案裡的作者署名檔也使用相同的 ID。例如，[野獸先輩](../../pets/yajuu-senpai/)的[署名檔](../../credits/yajuu-senpai.json)就獨立放在 `credits` 資料夾。圖集組裝、作者署名與預覽步驟請看[製作新桌寵](creating-a-pet.zh-TW.md)。
