# Character design notes · 角色設計紀錄 · デザインノート

[English](#english) · [繁體中文](#繁體中文) · [日本語](#日本語)

## English

**One short note in English, Traditional Chinese or Japanese is enough.** Copy this template to `docs/designs/<pet-id>/README.md`. Replace `pet-id` in both the title and credit link. Swatches and a full animation table are optional.

```md
# Character name · pet-id

- Look — Which features make the character recognizable at 112 px?
- Signature gesture — What pose or beat should future edits preserve?
- Artwork — [Artist name](../../../credits/pet-id.json)
```

Optional translations go in the same folder as `README.en.md`, `README.zh-TW.md` or `README.ja.md`. Keep the original in `README.md`.

<details>
<summary>Optional automatic frame counts and durations</summary>

Write `<!--timing:idle.frames-->0<!--/timing--> frames` in your note. Run `gallery` or `timing-docs` to fill in the number from [`TIMING`](../../scripts/adapters/codex/atlas.py). Use `idle.ms` for a full loop or `review.ms:3-4` for frames 03 and 04 together, in milliseconds. Use `loops` and `frames` for the total numbers of animations and frames.

</details>

[Example with animations · Yajuu Senpai](yajuu-senpai/README.md) · [Character design guide](../creation/character-design.md)

## 繁體中文

**繁體中文、日文或英文擇一，寫一份簡短紀錄即可。** 複製下方範本到 `docs/designs/<pet-id>/README.md`，把標題和署名連結中的 `pet-id` 換成角色 ID。色票和完整動作表可省略。

```md
# 角色名稱 · pet-id

- 外觀 — 縮到 112 像素寬時，哪些特徵讓人一眼就認出角色？
- 招牌動作 — 以後修改時，要保留哪個姿勢或節奏？
- 像素美術 — [作者署名](../../../credits/pet-id.json)
```

譯本可日後再補。原文保留在 `README.md`，譯本放在同一個資料夾，依語言命名為 `README.zh-TW.md`、`README.ja.md` 或 `README.en.md`。

<details>
<summary>選用功能｜自動更新格數與播放時間</summary>

在紀錄中寫入 `<!--timing:idle.frames-->0<!--/timing--> 格`，執行 `gallery` 或 `timing-docs` 就會從 [`TIMING`](../../scripts/adapters/codex/atlas.py) 填入格數。把 `idle.frames` 換成 `idle.ms` 可取得一輪的毫秒數，換成 `review.ms:3-4` 可計算第 03、04 格合計的毫秒數。`loops` 和 `frames` 分別代表動作總數和總格數。

</details>

[含動畫的完整範例 · 野獸先輩](yajuu-senpai/README.zh-TW.md) · [角色設計指南](../creation/character-design.zh-TW.md)

## 日本語

**日本語・繁体字中国語・英語のいずれかで短いノートを 1 つ書けば十分です。** ひな形を `docs/designs/<pet-id>/README.md` にコピーし、見出しとクレジットのリンクにある `pet-id` を置き換えます。色見本や全動作の一覧表は任意です。

```md
# キャラクター名 · pet-id

- 外見 — 幅 112 ピクセルでも誰だかわかる特徴は何ですか？
- しぐさ — 修正するときに残してほしいポーズや間はありますか？
- ドット絵 — [作者名](../../../credits/pet-id.json)
```

翻訳は後から追加できます。原文は `README.md` に残し、訳文は同じフォルダーに `README.ja.md`、`README.zh-TW.md`、`README.en.md` のいずれかの名前で保存します。

<details>
<summary>コマ数と表示時間の自動更新（任意）</summary>

ノートに `<!--timing:idle.frames-->0<!--/timing--> コマ` と書き、`gallery` か `timing-docs` を実行すると、[`TIMING`](../../scripts/adapters/codex/atlas.py) からコマ数が入ります。`idle.frames` を `idle.ms` に変えると 1 周の時間、`review.ms:3-4` に変えると 03・04 コマ目の合計時間がミリ秒で入ります。`loops` は動作の総数、`frames` は総コマ数です。

</details>

[アニメーション付きの作例 · 野獣先輩](yajuu-senpai/README.ja.md) · [キャラクターデザインガイド](../creation/character-design.ja.md)
