# 野獣先輩のデザインノート

[トップに戻る](../../../README.ja.md) · [English](README.md) · [繁體中文](README.zh-TW.md) · **日本語**

例のソファに腰を下ろしたら、先輩はあなたの返事待ち。青いスーツに着替えたら、Codex が作業中。ふと横を向いた目がそのまま動かなくなったら……コードレビューの時間です。

## 全9種類の動き

| 作業状況 | 基本動作 | しぐさ |
| :---: | :---: | :---: |
| <img src="../../../previews/yajuu-senpai/waiting.webp" width="112" alt="ソファにもたれてまばたきし、顔を上げる"><br>返事待ち | <img src="../../../previews/yajuu-senpai/idle.webp" width="112" alt="デスクトップの大きさで見る先輩のまばたき"><br>まばたき | <img src="../../../previews/yajuu-senpai/waving.webp" width="112" alt="人差し指を上に向け、横に振ってから下を指す"><br>こ↑こ↓ |
| <img src="../../../previews/yajuu-senpai/running.webp" width="112" alt="青いスーツで両肘を広げて踊る"><br>INMU KING | <img src="../../../previews/yajuu-senpai/running-left.webp" width="112" alt="右向きと同じ足取りで左に走る"><br>左に走る | <img src="../../../previews/yajuu-senpai/jumping.webp" width="112" alt="両足を床につけ、頭をのけぞらせてほえる"><br>野獣の咆哮 |
| <img src="../../../previews/yajuu-senpai/review.webp" width="112" alt="横目でにらみ続けたあとにまばたきする"><br>野獣の眼光 | <img src="../../../previews/yajuu-senpai/running-right.webp" width="112" alt="腕と脚を交互に振って右に走る"><br>右に走る | <img src="../../../previews/yajuu-senpai/failed.webp" width="112" alt="顔を上げてぼやいたあと両手を膝につく"><br>疲れ果てる |

**[野獣先輩をインストール](../../install/install.ja.md)**

ダウンロードしたフォルダーから[オフラインプレーヤー](../../../previews/index.html#yajuu-senpai)を開きます。**K** で再生・一時停止、**←** と **→** でコマ送りができます。

## シルエットと配色

<img src="../../../previews/yajuu-senpai/idle.webp" width="112" alt="デスクトップの大きさで見る先輩のまばたき"> <img src="../../../previews/yajuu-senpai/idle.webp" width="192" alt="原寸で見る待機中の先輩の全身">

表示幅 112 px　/　原寸 192 × 208 px

- **髪と表情**　短い黒髪の輪郭は、ドットの段差で緩やかな弧を描きます。眉の下には半開きで横を向いた目。口はほぼ水平に結びます。待機からレビューに移るときは、まぶたの数ドットの違いが表情を変えます。
- **体の比率と服装**　立ち姿はおよそ 2 頭身。手足は短く、両足を開いて立ちます。左右どちらに走るときも紺の T シャツ、白い短パン、暗い色のスニーカーです。青いスーツに着替えて白いシャツの襟元を開けるのは、INMU KING を踊るときだけです。

確定版の `idle` と `running` の 01 コマ目から採った参考色です。左から髪、肌、T シャツ、短パン、スニーカー、スーツの順に並んでいます。

![髪 #32262C、肌 #DD9A67、T シャツ #312B45、短パン #EFEAEC、スニーカー #1E1A1B、スーツ #0A206D](palette.svg)

## 動きのポイント

[**`yajuu-senpai`**](../../../pets/yajuu-senpai/) · v1 · 全 <!--timing:loops-->9<!--/timing--> 動作が確定 · 計 <!--timing:frames-->57<!--/timing--> コマ · [各コマの表示時間](../../creation/contract.ja.md#アニメーションの行)

| 状態 | 残したい動きと表情 |
| --- | --- |
| `waiting` | **例のソファ** · <!--timing:waiting.frames-->6<!--/timing--> コマ · 1 周 <!--timing:waiting.ms-->1,010<!--/timing--> ミリ秒<br>暗い色のクッションに身を預け、まばたきしてからこちらを見上げます。肘掛けが動かないので、ほんの少し顔を上げるだけで返事を待つ様子が伝わります。 |
| `running` | **INMU KING** · <!--timing:running.frames-->6<!--/timing--> コマ · 1 周 <!--timing:running.ms-->820<!--/timing--> ミリ秒<br>両手は頭の後ろに置いたまま。膝を 2 回曲げてリズムを取り、05 コマ目で片足を前に蹴り出します。幅 112 ピクセルでも振り付けが伝わるよう、両肘を大きく開きます。 |
| `review` | **野獣の眼光** · <!--timing:review.frames-->6<!--/timing--> コマ · 1 周 <!--timing:review.ms-->1,030<!--/timing--> ミリ秒<br>体はほとんど動きません。視線を横に移し、03・04 コマ目の計 <!--timing:review.ms:3-4-->300<!--/timing--> ミリ秒はじっとにらんだまま。05 コマ目でようやくまばたきします。この間が肝心です。 |
| `idle` | **待機中のまばたき** · <!--timing:idle.frames-->6<!--/timing--> コマ · 1 周 <!--timing:idle.ms-->1,100<!--/timing--> ミリ秒<br>肩が少し上がり、03 コマ目で目を閉じ、力が抜けて 01 コマ目に戻ります。両足は床につけたままです。デスクトップの大きさでも目線と口元がはっきりわかるか確認してください。 |
| `running-right` | **右へ走る** · <!--timing:running-right.frames-->8<!--/timing--> コマ · 1 周 <!--timing:running-right.ms-->1,060<!--/timing--> ミリ秒<br>脚を前に出すときは反対側の腕を前に振ります。大きく踏み出すコマでは両脚の間に隙間を残し、進む向きを見せます。 |
| `running-left` | **左へ走る** · <!--timing:running-left.frames-->8<!--/timing--> コマ · 1 周 <!--timing:running-left.ms-->1,060<!--/timing--> ミリ秒<br>右向きの同じコマを左右反転した動きです。向きを変えても足運びがずれないよう、コマの順番は保ちます。 |
| `waving` | **こ↑こ↓** · <!--timing:waving.frames-->4<!--/timing--> コマ · 1 周 <!--timing:waving.ms-->700<!--/timing--> ミリ秒<br>声の抑揚に合わせ、人差し指を上に向けてから横に振り、最後に下を指します。下を指したところで少し止め、二つ目のアクセントを効かせます。 |
| `jumping` | **野獣の咆哮** · <!--timing:jumping.frames-->5<!--/timing--> コマ · 1 周 <!--timing:jumping.ms-->840<!--/timing--> ミリ秒<br>頭をのけぞらせて大きく口を開けます。動作中はずっと靴の位置を固定し、頭の傾きで勢いを出します。 |
| `failed` | **疲れたもおおおん** · <!--timing:failed.frames-->8<!--/timing--> コマ · 1 周 <!--timing:failed.ms-->1,220<!--/timing--> ミリ秒<br>上を向いて長く声を伸ばし、前かがみになって両手を膝につきます。膝と腰を一緒に折ることで、急に力が抜けた様子を見せます。 |

## コマを修正する前に

1. プレーヤーで **Sheet timing** を選びます。このページのコマ番号は 01 から、[シートの座標](../../creation/contract.ja.md#アニメーションの行)は 0 から数えます。`(8, 2)` と `(8, 3)` は同じ目線のまま 2 コマとも残してください。
2. [A/B 比較ツール](../../development-tools/development-tools.ja.md)の A に確定版、B に修正版を入れます。`review` は **Face** で目線を、`jumping` は **Feet** で靴の位置を確認します。明るい背景と暗い背景の両方で、最後のコマから最初のコマに自然に戻るか見てください。
3. 確定済みのポーズやタイミングを変えるときは、描き直す前に相談してください。確定版はそのまま残し、試作は非公開の作業フォルダーに保管します。

[ドット絵制作 suwa68](../../../credits/yajuu-senpai.json) · [CC BY-NC 4.0](../../../ASSETS-LICENSE.md) · [デザインノートのひな形](../README.md#日本語)
