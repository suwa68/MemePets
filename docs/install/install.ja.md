# 野獣先輩をインストール

[トップに戻る](../../README.ja.md) · [English](install.md) · [繁體中文](install.zh-TW.md) · **日本語**

Mac・Windows 版の Codex Desktop で使えます。ターミナルは不要です。インストール済みなら[先輩を表示する](#先輩を表示する)に進んでください。

## Codex にインストールを頼む

このパソコンの Codex Desktop で新しいローカルチャットを開き、次の文章をすべてコピーして貼り付け、送信します。

```text
このパソコンにデスクトップペット「野獣先輩」をインストールしてください。
https://github.com/suwa68/inmu-codex-pet の pets/yajuu-senpai/ から
pet.json と spritesheet.webp だけをダウンロードし、両方のファイルを検証してください。
保存先は Codex ホーム（CODEX_HOME、通常は ~/.codex）内の pets/yajuu-senpai/ です。
yajuu-senpai がすでにあれば上書きせずに中止してください。
ダウンロードしたコードは実行しないでください。
最後にデスクトップに先輩を表示する手順を教えてください。
```

インストールが終わったら、次の手順で先輩を選びます。すでに ZIP がある場合や Codex でダウンロードできない場合は、[自分でフォルダーをコピー](#自分でフォルダーをコピー)してください。

## 先輩を表示する

1. Codex Desktop で **設定（Settings）→ ペット（Pets）** を開き、**更新（Refresh）** を選びます。
2. 一覧から **野獣先輩** を選びます。
3. 先輩がまだ見えない場合は、チャットの入力欄に `/pet` と入力するか、コマンドメニューから **Show pet** を選びます。もう一度 `/pet` と入力すると非表示になります。

## 自分でフォルダーをコピー

1. [ZIP をダウンロード](https://api.github.com/repos/suwa68/inmu-codex-pet/zipball)します。Mac ではダブルクリック、Windows では右クリックして **すべて展開** を選びます。展開済みなら手順 2 から始めます。
2. 展開したフォルダーの中の `pets` を開き、`yajuu-senpai` フォルダーを丸ごとコピーします。ペット単体の ZIP なら、展開するとすぐに `yajuu-senpai` が見つかります。
3. コピー先を開きます。
   - **Mac** では Finder で **⌘ + Shift + G** を押し、`~/.codex` を貼り付けて Return を押します。
   - **Windows** では **Win + E** でエクスプローラーを開き、アドレスバーに `%USERPROFILE%\.codex` を貼り付けて Enter を押します。
4. 中の `pets` フォルダーを開き、なければ作成します。すでに `yajuu-senpai` がある場合は、上書きせず手順 5 に進みます。なければコピーしたフォルダーを貼り付けます。
5. Codex Desktop に戻り、[先輩を表示する](#先輩を表示する)の手順に進みます。

**一覧に表示されない場合** は、コピーした `yajuu-senpai` を開いてください。次の 2 ファイルが直接見えれば正しい配置です。同名のフォルダーがもう一段ある場合は、内側のフォルダーを `pets` の直下に移してから、もう一度 **Refresh** を選びます。

```text
pets/
└── yajuu-senpai/
    ├── pet.json
    └── spritesheet.webp
```

`CODEX_HOME` を変更した場合は、その場所にある `pets` フォルダーを使ってください。

## アンインストール

一時的に隠すだけなら `/pet` を使います。削除するには、ほかのペットに切り替えてから、インストール先の `yajuu-senpai` だけをゴミ箱に移します。`pets` フォルダーとほかのペットは残してください。

[ペットの操作方法](https://learn.chatgpt.com/docs/pets) · [インストールの問題を報告](https://github.com/suwa68/inmu-codex-pet/issues/new?template=bug-report.yml)
