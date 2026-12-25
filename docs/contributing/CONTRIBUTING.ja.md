# 開発に参加する

[トップに戻る](../../README.ja.md) · [English](../../CONTRIBUTING.md) · [繁體中文](CONTRIBUTING.zh-TW.md) · **日本語**

**日本語・繁体字中国語・英語のいずれか 1 言語で参加できます。** Issue、プルリクエスト（PR）、文書は好きな言語で書けます。マージに翻訳は不要です。[不具合の報告](https://github.com/suwa68/MemePets/issues/new?template=bug-report.yml)と[機能の提案](https://github.com/suwa68/MemePets/issues/new?template=feature-request.yml)のフォームは英語ですが、回答には 3 言語のどれでも使えます。

## 取り組む内容を選ぶ

- **新しいペット**　[提案](https://github.com/suwa68/MemePets/issues/new?template=new-pet-ja.yml)は文章だけでも始められます。全身の試作画が承認されてからアニメーションを描きます。[ペットの制作ガイド](../creation/creating-a-pet.ja.md)と[デザインノートのひな形](../designs/README.md#日本語)をご覧ください。
- **既存のペット**　[デザインノート](../designs/)を読み、承認済みの絵を描き直す前にご相談ください。元のクレジットを残し、変更点を [`credits/<pet-id>.json`](../creation/creating-a-pet.ja.md#3-制作者のクレジットを記載する) と PR に記載します。
- **小さな修正や翻訳**　直接 PR を送れます。動作を変更する場合は再現手順かテストを添えてください。

ターミナルを開かずに、ブラウザーで[制作中の絵をプレビューして見比べる](../development-tools/development-tools.ja.md)こともできます。ツールを変更する場合は、[MemePets がアニメーションを読み込む仕組み（英語）](../architecture/README.md)をご覧ください。

## 権利とクレジット

[行動規範（英語）](../../CODE_OF_CONDUCT.md)をお読みください。作品の権利は引き続きご本人に帰属します。コード・文書の本文・翻訳は [MIT](../../LICENSE) で公開します。ペットごとに、元の素材を改変し、完成したスプライトシートやプレビューとその修正版をクレジットに記載した[ライセンス](../../ASSETS-LICENSE.md)で配布できることを確認してください。デザインの承認と公開の許諾は別々に確認します。

職場で安心して表示できる自作または許諾済みの絵だけを使ってください。新しいペットにも、野獣先輩を含む既存のペットにも同じ審査基準を適用します。既に付与されたライセンスは引き続き有効です。

- **オリジナルキャラクターと自作の動物ミーム**　必要な権利がすべて揃っている場合、原則として CC BY-NC 4.0 を使います。
- **第三者のキャラクター**　権利者の許諾条件に従ってください。別のライセンスを使う場合はメンテナーの審査を受け、公開された条件へのリンクをクレジットに記載します。
- **実在の人物を題材にしたミームのデフォルメ作品**　個別に審査します。まず[非公開の連絡方法](../../RIGHTS.md#日本語)を問い合わせ、改変・公開できる根拠をメンテナーと確認してください。本人の容姿の再現は禁止です。

**権利関係が未確認の場合は文章だけで提案してください。** 参考資料、許諾の記録、個別のやり取り、プロンプト、作業ファイルは非公開にします。実在の人物の写真や映像、ディープフェイク、個人情報、性的な内容、侮辱や嫌がらせに当たる内容の投稿は禁止です。

## 環境の準備とテスト

リポジトリをフォークし、最新の `main` からブランチを作ります。ペットには `feature/<pet-id>`、それ以外には内容が伝わる短い名前を使います。コードと [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) に沿ったコミットメッセージは英語で書きます。文書のみの変更なら[プルリクエストを送る](#プルリクエストを送る)に進めます。

Python 3.9 以上と Pillow を使い、リポジトリのルートで実行します。Windows では `python3` を `py` に、`.venv/bin/python` を `.venv\Scripts\python.exe` に置き換えてください。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

コードを変更したら次の 2 つを実行します。ペットを変更した場合は先に[プレビューを作成](../creation/creating-a-pet.ja.md#4-プレビューを作成して動きを確認する)してください。

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/pet.py check
```

`check` はインストールせずに、各パッケージ、クレジット、デザインノート、プレビュー、両ツールのペット一覧、[アニメーションの時間表](../creation/contract.ja.md#アニメーションの行)を確認します。2 件の PR で同時にペットを追加した場合は両方のファイルを残し、ブランチの更新後に `gallery` を再実行します。

### 一時環境でのインストールテスト

パッケージを変更したら、まず一時的な `CODEX_HOME` でインストールをテストします。以下は macOS・Linux の例です。`yajuu-senpai` を自分のペットの ID に置き換えてください。

```sh
(
  set -e
  id=yajuu-senpai
  CODEX_HOME="$(mktemp -d)"
  export CODEX_HOME
  .venv/bin/python scripts/pet.py install "pets/$id"
  .venv/bin/python scripts/pet.py validate "$CODEX_HOME/pets/$id"
  .venv/bin/python scripts/pet.py uninstall "pets/$id"
  test ! -e "$CODEX_HOME/pets/$id"
  rmdir "$CODEX_HOME/pets" "$CODEX_HOME"
)
```

### 開発ツールのブラウザーテスト

Playwright と Chromium があれば、`node tests/tools-browser.cjs` でコマ順、ホバー時の動作、同期再生、拡大表示、クレジット、狭い画面でのレイアウトをオフラインで確認できます。

### ローカルインストーラーを使う場合

一時環境でのテスト後は、普段使う Codex ホームにもインストールできます。[先輩を表示する](../install/install.ja.md#先輩を表示する)の手順でペットを選んでください。

- `.venv/bin/python scripts/pet.py install pets/yajuu-senpai` でインストールします。既存のフォルダーは上書きしません。
- ほかのペットに切り替え、同じパッケージで `.venv/bin/python scripts/pet.py uninstall pets/yajuu-senpai` を実行します。インストール先の内容が元と異なる場合は削除を中止します。

## プルリクエストを送る

1. `git status --short` と `git diff --cached --name-only` でファイルを確認し、非公開の素材、自動生成したレビュー用ページ、手元の確認用ファイル、テストパターンを除きます。
2. 自分のフォークにプッシュし、テーマごとに `main` 宛ての PR を送ります。関連する Issue やデザインの承認記録へのリンクを添え、見た目が変わる場合は変更前後のプレビューも載せます。
3. コードやペットを変更した場合は、自動テスト、一時環境でのインストール、Desktop での手動確認の結果を分けて報告し、未実施の項目も明記します。CI の失敗やレビューの指摘には同じブランチで対応します。
