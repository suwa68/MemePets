# Codex ペットの仕様

[トップに戻る](../../README.ja.md) · [English](contract.md) · [繁體中文](contract.zh-TW.md) · **日本語**

[野獣先輩のパッケージ](../../pets/yajuu-senpai/)は、[OpenAI が公開しているペットの仕様（英語）](https://github.com/openai/skills/blob/main/skills/.curated/hatch-pet/references/codex-pet-contract.md)にある 9 行の **v1** 形式です。ポインターを目で追うポーズは含まれていません。macOS 版 Codex Desktop 26.1123.92249 は v1 と v2 の両方を読み込めます。同梱の hatch-pet で新たに生成する場合は v2 が必要です。

| 形式 | `pet.json` の `spriteVersionNumber` | サイズ（ピクセル） | その他のマス |
| --- | --- | --- | --- |
| v1 | `1` または省略 | 1536 × 1872 | 未使用のマスはすべて透明 |
| v2 | `2` | 1536 × 2288 | (0, 6) に基本姿勢、行 9～10 に時計回りの 16 方向の目線 |

どちらの形式でも、背景が透明な 1 枚の静止画をスプライトシートとして使います。横に 192 × 208 ピクセルのマスを 8 個並べます。座標は (行, 列) で表し、行も列も 0 から数えます。再生は列 0 から始まります。v2 の目線は真上から時計回りに 22.5° ずつ移り、(10, 0) で真下を向きます。基本姿勢のマスは待機中のループには含まれません。

## アニメーションの行

下の表は[各コマの基本表示時間（英語）](https://github.com/openai/skills/blob/main/skills/.curated/hatch-pet/references/animation-rows.md)をミリ秒単位で示しています。README のアニメーションもこの時間で再生されます。プレビュー画面で **App timing** を選ぶと、前述の macOS 版 Codex Desktop の仕様に合わせて、待機時の各コマの表示時間が 6 倍になります。

<!-- BEGIN GENERATED TIMING -->

| 行 | 状態 | コマ数 | 各コマの表示時間 (ms) | 1 周の時間 (ms) |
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

野獣先輩の `review` では、にらみを利かせるために (8, 2) と (8, 3) に同じ表情を入れています。絵が同じでも 2 コマとして数えます。各動作の詳細は[デザインノート](../designs/yajuu-senpai/README.ja.md)をご覧ください。

[`TIMING`](../../scripts/adapters/codex/atlas.py) を変更したら、ペットごとに `gallery` を実行します。WebP、両方のオフラインツール、各言語の表、[デザインノートで指定した数値](../designs/README.md#日本語)がまとめて更新されます。最後に `check` で確認します。文書だけを更新するには `.venv/bin/python scripts/pet.py timing-docs` を実行します。

## フォルダー構成

インストール先のフォルダーに入れるのは `pet.json` と `spritesheet.webp` だけです。フォルダー名はマニフェストの ID と一致させます。リポジトリ内の制作者のクレジットファイルにも同じ ID を使います。たとえば、[野獣先輩](../../pets/yajuu-senpai/)には別に[クレジットファイル](../../credits/yajuu-senpai.json)があります。シートの組み立て方、クレジットの記載方法、プレビューの作り方は[ペットの制作ガイド](creating-a-pet.ja.md)をご覧ください。
