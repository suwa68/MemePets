# 製作新桌寵

[回到首頁](../../README.zh-TW.md) · [English](creating-a-pet.md) · **繁體中文** · [日本語](creating-a-pet.ja.md)

把下方的 `paper-fox` 換成自己的角色 ID。提案、設計紀錄、README 項目和安裝說明只要用一種語言撰寫。

## 1. 提議新角色

填寫[新角色提案](https://github.com/suwa68/MemePets/issues/new?template=new-pet-zh-tw.yml)，說明招牌動作，並選用尚未使用的 ID。ID 由小寫英文字母或數字組成，單字之間用一個連字號 `-` 分隔。若[美術授權](../../ASSETS-LICENSE.md)還沒確認，先用文字提案。

附上可公開審查的[全身靜態設計稿](character-design.zh-TW.md)。**等維護者明確核准後，再開始製作動畫。** 接著[設定開發環境](../contributing/CONTRIBUTING.zh-TW.md#設定開發環境與測試)，建立 `feature/paper-fox` 分支。

## 2. 準備安裝用檔案

`pets/paper-fox/` 只放 `pet.json` 和 `spritesheet.webp`。`id` 要與資料夾同名，`spriteVersionNumber` 要符合[圖集格式](contract.zh-TW.md)。

```json
{
  "id": "paper-fox",
  "displayName": "Paper Fox",
  "description": "An origami fox that folds a paper star while Codex works.",
  "spriteVersionNumber": 1,
  "spritesheetPath": "spritesheet.webp"
}
```

已有背景透明的靜態 WebP 圖集，就可以[跳到第 3 步](#3-填寫作者署名)。

<details>
<summary>從 PNG 畫格組裝圖集</summary>

將對齊好的 192 × 208 像素透明 PNG 存入 `private/paper-fox/frames/`。依照[動作名稱與格數](contract.zh-TW.md#動畫列與播放時間)建立子資料夾，各動作按播放順序從零編號，例如 `idle/00.png` 到 `idle/05.png`。

依版本選一個指令。組裝工具會在驗證通過後覆寫目標圖集，請另外保留已核准的原稿。

**v1** 只需要九個動作資料夾，請勿建立 `look/`。

```sh
.venv/bin/python scripts/pet.py assemble --standard private/paper-fox/frames pets/paper-fox/spritesheet.webp
```

**v2** 要將 `spriteVersionNumber` 設為 `2`。從正上方開始，順時針將 16 個不同視線方向存為 `look/00.png` 到 `look/15.png`。工具會自動補上中立姿勢。

```sh
.venv/bin/python scripts/pet.py assemble private/paper-fox/frames pets/paper-fox/spritesheet.webp
```

</details>

## 3. 填寫作者署名

建立 `credits/paper-fox.json`，填寫作者的公開署名、作品來源和授權條款。

```json
{
  "artist": "Artist Name",
  "source": "Original pixel art based on the artist's own origami fox design.",
  "license": "CC BY-NC 4.0",
  "licenseUrl": "https://creativecommons.org/licenses/by-nc/4.0/"
}
```

只有 `CC BY-NC 4.0` 可省略 `licenseUrl`。採用其他條款時，請先取得權利人許可並交由維護者審查。在 `license` 填寫公開的授權名稱，`licenseUrl` 填寫穩定、不含帳密的 HTTPS 條款連結。工具只會離線檢查連結格式，實際授權範圍由維護者確認。

改作時，請註明原作與作者、保留必要的授權聲明，並用 `changes` 記錄修改者與內容，例如 `"changes": "River redrew the waving gesture."`。請勿附上私人參考素材。

- 在[貢獻者名單](../../CONTRIBUTORS.md)列出作者，附上署名檔及授權連結。作者的個人頁面連結可選填在此處。
- 在 `docs/designs/paper-fox/README.md` 寫一份[簡短的設計紀錄](../designs/README.md#繁體中文)。
- 選一種語言的[專案 README](../../README.zh-TW.md)，加入角色和作者，連到 `pets/paper-fox/` 和同語言的安裝說明。安裝說明要寫明資料夾名稱和桌寵顯示名稱。

## 4. 產生預覽並檢查動作

修改圖集、角色名稱或署名後，在專案根目錄執行以下三個指令。

```sh
.venv/bin/python scripts/pet.py gallery pets/paper-fox
.venv/bin/python scripts/pet.py check
.venv/bin/python -m unittest discover -s tests -v
```

`gallery` 會驗證角色套件，重建 `previews/paper-fox/` 下的九個 WebP 動畫，並更新 `previews/index.html` 和 `previews/compare.html` 的角色清單。這些產出請一併放進 PR。

在[離線播放器](../../previews/index.html)逐一查看動作循環，特別留意工具提出警告的畫格。逐格播放和比對畫稿的方法請看[開發工具指南](../development-tools/development-tools.zh-TW.md)。

<details>
<summary>選用的檢查與匯出指令</summary>

- `.venv/bin/python scripts/pet.py validate pets/paper-fox` 單獨檢查這個角色套件。
- `.venv/bin/python scripts/pet.py preview pets/paper-fox` 匯出可獨立開啟的播放器 `build/paper-fox.html`。
- `.venv/bin/python scripts/pet.py package pets/paper-fox` 將兩個安裝用檔案打包成 ZIP。分享時請保留 ZIP 註解中的作者、來源、授權名稱、條款連結與修改紀錄。

</details>

## 5. 提交變更

用自己的角色 ID 執行[隔離安裝測試](../contributing/CONTRIBUTING.zh-TW.md#隔離安裝測試)。在 PR 附上已核准設計稿的連結，並標明未在 Desktop 驗證的項目。請勿提交 `private/`、`build/`、`output/` 或測試圖樣。
