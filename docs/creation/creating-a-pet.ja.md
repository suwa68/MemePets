# ペットの制作ガイド

[トップに戻る](../../README.ja.md) · [English](creating-a-pet.md) · [繁體中文](creating-a-pet.zh-TW.md) · **日本語**

以下の `paper-fox` は自分のペット ID に置き換えてください。提案、デザインノート、README への追記、インストール手順は 1 言語だけで十分です。

## 1. キャラクターを提案する

[新しいペットの提案フォーム](https://github.com/suwa68/MemePets/issues/new?template=new-pet-ja.yml)に、特徴的なしぐさと未使用の ID を記入します。ID には半角英小文字と数字を使い、単語の間はハイフン 1 つで区切ります。[画像の利用条件](../../ASSETS-LICENSE.md)を確認できていない場合は、まず文章だけで提案してください。

公開の許可を得た[全身の試作画](character-design.ja.md)を添付します。**アニメーション制作はメンテナーが明確に承認してから始めてください。** [開発環境を準備](../contributing/CONTRIBUTING.ja.md#環境の準備とテスト)し、`feature/paper-fox` ブランチを作ります。

## 2. ペット本体のファイルを用意する

`pets/paper-fox/` に置くのは `pet.json` と `spritesheet.webp` の 2 ファイルだけです。`id` はフォルダー名に、`spriteVersionNumber` は[シートの形式](contract.ja.md)に合わせます。

```json
{
  "id": "paper-fox",
  "displayName": "Paper Fox",
  "description": "An origami fox that folds a paper star while Codex works.",
  "spriteVersionNumber": 1,
  "spritesheetPath": "spritesheet.webp"
}
```

背景が透明な静止画の WebP シートがすでにある場合は、[手順 3](#3-制作者のクレジットを記載する)に進みます。

<details>
<summary>PNG のコマからシートを組み立てる</summary>

位置をそろえた 192 × 208 ピクセルの透過 PNG を `private/paper-fox/frames/` に保存します。[状態名とコマ数](contract.ja.md#アニメーションの行)に合わせてフォルダーを分け、再生順に `idle/00.png` から `idle/05.png` のように 0 から連番を付けます。

形式に合うコマンドを 1 つ選びます。検証が通ると出力先のシートを上書きするので、承認済みの原画は別に保管してください。

**v1** では 9 種類の動作フォルダーだけを使います。`look/` は作成しません。

```sh
.venv/bin/python scripts/pet.py assemble --standard private/paper-fox/frames pets/paper-fox/spritesheet.webp
```

**v2** では `spriteVersionNumber` を `2` に設定し、真上から時計回りに 16 方向の異なる目線を `look/00.png` から `look/15.png` に保存します。基本姿勢はツールが追加します。

```sh
.venv/bin/python scripts/pet.py assemble private/paper-fox/frames pets/paper-fox/spritesheet.webp
```

</details>

## 3. 制作者のクレジットを記載する

`credits/paper-fox.json` を作成し、制作者の公開名、作品の出典、ライセンスを記入します。

```json
{
  "artist": "Artist Name",
  "source": "Original pixel art based on the artist's own origami fox design.",
  "license": "CC BY-NC 4.0",
  "licenseUrl": "https://creativecommons.org/licenses/by-nc/4.0/"
}
```

`licenseUrl` を省略できるのは `CC BY-NC 4.0` の場合だけです。それ以外の条件を使う場合は、権利者の許諾を得てメンテナーに確認を依頼してください。`license` にはライセンス名、`licenseUrl` には利用条件を公開している HTTPS ページの固定リンクを記入します。認証情報は含めません。ツールはオフラインでリンクの形式を検査し、メンテナーが許諾の範囲を確認します。

改変した場合は原作と作者を明記し、必要な権利表示を残します。`"changes": "River redrew the waving gesture."` のように、誰が何を変更したかを記録してください。非公開の参考資料は含めません。

- [コントリビューター一覧](../../CONTRIBUTORS.md)に制作者名と、クレジットファイル、ライセンスへのリンクを追加します。プロフィールのリンクも任意で掲載できます。
- `docs/designs/paper-fox/README.md` に[短いデザインノート](../designs/README.md#日本語)を書きます。
- いずれか 1 言語の [README](../../README.ja.md) にペット名と制作者名を載せ、`pets/paper-fox/` と同じ言語のインストール手順にリンクします。手順にはフォルダー名と表示名を明記します。

## 4. プレビューを作成して動きを確認する

シート、ペット名、クレジットを変更したら、プロジェクトのルートで次の 3 つのコマンドを実行します。

```sh
.venv/bin/python scripts/pet.py gallery pets/paper-fox
.venv/bin/python scripts/pet.py check
.venv/bin/python -m unittest discover -s tests -v
```

`gallery` はペット本体を検証し、`previews/paper-fox/` の 9 種類のアニメーション WebP を作り直します。`previews/index.html` と `previews/compare.html` のペット一覧も更新するので、これらも PR に含めてください。

[オフラインプレーヤー](../../previews/index.html)で各動作のループと警告が出た箇所を確認します。コマ送りや修正前後の比較には[開発ツールのガイド](../development-tools/development-tools.ja.md)を参照してください。

<details>
<summary>任意の検証と書き出し</summary>

- `.venv/bin/python scripts/pet.py validate pets/paper-fox` でこのペットだけを検証します。
- `.venv/bin/python scripts/pet.py preview pets/paper-fox` で単独で開けるプレーヤーを `build/paper-fox.html` に書き出します。
- `.venv/bin/python scripts/pet.py package pets/paper-fox` で本体の 2 ファイルを ZIP にまとめます。共有する際は ZIP のコメントにある制作者名、出典、ライセンス名、利用条件へのリンク、変更履歴を残してください。

</details>

## 5. 変更を送る

自分のペット ID で[一時環境でのインストールテスト](../contributing/CONTRIBUTING.ja.md#一時環境でのインストールテスト)を実行します。PR には承認済みの試作画へのリンクを添え、Desktop で未確認の項目を明記してください。`private/`、`build/`、`output/`、テスト用の画像はコミットしません。
