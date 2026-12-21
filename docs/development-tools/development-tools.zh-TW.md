# 預覽與比較畫稿

[回到首頁](../../README.zh-TW.md) · [English](development-tools.md) · **繁體中文** · [日本語](development-tools.ja.md)

[下載整個專案](https://api.github.com/repos/suwa68/inmu-codex-pet/zipball)並解壓縮。打開 `previews` 資料夾，連按兩下其中一個 HTML 檔，就能在瀏覽器使用工具。不用開終端機或架設伺服器，檔案也不會上傳。

## 預覽一份畫稿

開啟 [`index.html`](../../previews/index.html)，選擇 `running`，先輩就會換上藍西裝大跳 INMU KING。按 **Native**，再點下方第 **05** 格，就能停在踢腿的瞬間。

![預覽器左側選取 running，中央以原尺寸顯示穿藍西裝踢腿的先輩，下方六張縮圖中第 05 格已選取](images/sprite-viewer.png)

按 **K** 播放或暫停，用 **←**、**→** 逐格查看。切換 **Grid**（格紋）、**Light**（淺色）和 **Dark**（深色），檢查輪廓旁有沒有多餘的像素。使用完整圖集時，按 **Play jump ×3**，或勾選 **Hover to jump** 再把游標移到桌寵上，就會連播三次 `jumping`，再回到待機動作 `idle`。

## 比較兩個版本

用專案內附的兩個動作，看看「野獣の眼光」能撐多久。

1. 開啟 [`compare.html`](../../previews/compare.html)。**A** 保留「野獣先輩」，按 **Open B** 選擇 `previews/yajuu-senpai/idle.webp`。
2. 把 **Action** 設為 `review`，選擇 **Dark** 深色背景。按 **Face**，將 **Zoom** 設為 **2×**，再把下方進度條拖到 **03 / 06**。

![A/B 比較器停在第 03 格，兩張臉同步放大兩倍。左邊是審查時的「野獣の眼光」，右邊是待機時閉眼的瞬間。](images/compare-versions.png)

按一下 **▶** 前進一格。右邊的先輩已經眨完眼，左邊還在盯著你。

若瀏覽器無法逐格讀取 `idle.webp`，也可以在 `index.html` 用內附圖集，依序選擇 `review` 和 `idle`，各點第 **03**、**04** 格看看。

在任一側的 **Native** 圖上拖曳，兩邊的放大框會一起移動。按 **Face**、**Center** 或 **Feet** 快速定位，再選 **2×**、**4×** 或 **8×** 看細節。鍵盤焦點在圖上時，方向鍵可以移動放大框。

比較自己的畫稿時，按 **Open A** 選原稿、**Open B** 選修改稿。**Action** 會切換完整圖集的動作，單段動畫則保留原本的畫格，跟著同一個節奏播放。格數較少的一邊會停在末格，等下一輪再一起開始。

窄螢幕上出現 **Native · fit**，表示畫面已縮小。要看 192 像素原尺寸，請拉寬視窗，或在單稿預覽中選擇 **Native**。按 **Desktop** 則能看桌寵在 112 像素寬時的效果。

## 載入自己的畫稿

在預覽器按 **Open PNG / WebP** 選擇畫稿，或直接把檔案拖到預覽區。請把 `tools.js`、`tools.css` 和兩份 HTML 留在同一個資料夾。

| 畫稿 | 選取方式 |
| --- | --- |
| 單一姿勢 | 一張 192 × 208 像素的圖片 |
| 單一動作 | 一張橫向排列 2–8 格的長圖，每格 192 × 208 像素 |
| 分開儲存的畫格 | 一次選取最多 8 張 192 × 208 像素的圖片。播放順序依檔名中的數字排列，例如 `1.png`、`2.png`、`10.png`。 |
| WebP 動畫 | 可以先試試 `previews/yajuu-senpai/running.webp`。若瀏覽器無法解碼動畫，請改用橫向長圖或分開的畫格。 |
| 完整圖集 | 1536 × 1872 像素（v1）或 1536 × 2288 像素（v2） |

預覽單一動作時，選擇動作名稱即可套用[各格的播放時間](../creation/contract.zh-TW.md#動畫列與播放時間)。**App timing** 會將待機的每格停留時間延長至六倍，**Sheet timing** 使用原始時間。若格數不符，可在 **Frame** 輸入每格的毫秒數。

範例與截圖中的角色美術由 [suwa68](../../credits/yajuu-senpai.json) 創作，採用 [CC BY-NC 4.0](../../ASSETS-LICENSE.md) 授權。請妥善保管參考素材與授權紀錄。只分享可公開的預覽，並附上作者署名及修改說明。
