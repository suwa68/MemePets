# 野獸先輩 · 野獣先輩

[回到首頁](../../../README.zh-TW.md) · [English](README.md) · **繁體中文** · [日本語](README.ja.md)

坐回那張沙發，先輩在等你回覆。換上藍西裝，代表 Codex 開工了。要是眼神往旁邊一飄，還盯著不放……你的程式碼正在接受審查。

## 全部 9 個動作

| 工作狀態 | 日常動作 | 互動反應 |
| :---: | :---: | :---: |
| <img src="../../../previews/yajuu-senpai/waiting.webp" width="112" alt="坐在沙發上眨眼、抬頭"><br>等你回覆 | <img src="../../../previews/yajuu-senpai/idle.webp" width="112" alt="桌面尺寸下，待機中的先輩眨了眨眼"><br>待機眨眼 | <img src="../../../previews/yajuu-senpai/waving.webp" width="112" alt="手指朝上、向外，再往下指"><br>こ↑こ↓ |
| <img src="../../../previews/yajuu-senpai/running.webp" width="112" alt="穿藍西裝，雙肘張開跳舞"><br>INMU KING | <img src="../../../previews/yajuu-senpai/running-left.webp" width="112" alt="向左跑，步伐與向右跑一致"><br>向左跑 | <img src="../../../previews/yajuu-senpai/jumping.webp" width="112" alt="雙腳踩地，頭往後仰大吼"><br>野獣の咆哮 |
| <img src="../../../previews/yajuu-senpai/review.webp" width="112" alt="視線移向一側，停住後眨眼"><br>野獣の眼光 | <img src="../../../previews/yajuu-senpai/running-right.webp" width="112" alt="向右跑，手腳交替擺動"><br>向右跑 | <img src="../../../previews/yajuu-senpai/failed.webp" width="112" alt="仰頭抱怨後彎腰，雙手撐膝"><br>累癱了 |

**[安裝野獸先輩](../../install/install.zh-TW.md)**

在下載的專案資料夾中開啟[離線播放器](../../../previews/index.html#yajuu-senpai)，按 **K** 播放或暫停，用 **←** 和 **→** 逐格查看。

## 輪廓與配色

<img src="../../../previews/yajuu-senpai/idle.webp" width="112" alt="桌面尺寸下，待機中的先輩眨了眨眼"> <img src="../../../previews/yajuu-senpai/idle.webp" width="192" alt="原尺寸的全身待機動作">

桌面寬 112 px　/　原尺寸 192 × 208 px

- **髮型與表情**　深色短髮沿著頭頂形成階梯狀的弧線。眉毛下方的眼睛半瞇，視線偏向一側，嘴角接近水平。從待機切到審查，光是眼皮挪動幾個像素，神情就變了。
- **比例與服裝**　站直時，頭部約占身高的一半。四肢短，雙腳分開站穩。向左、向右跑時都穿深藍色 T 恤、白短褲和深色運動鞋。只有跳 INMU KING 時會換上藍西裝，露出敞開的白襯衫領口。

以下色票取自定稿圖集的 `idle` 和 `running` 第 01 格。由左至右依序為頭髮、膚色、T 恤、短褲、運動鞋和西裝，供配色時參考。

![頭髮 #32262C、膚色 #DD9A67、T 恤 #312B45、短褲 #EFEAEC、運動鞋 #1E1A1B、西裝 #0A206D](palette.svg)

## 動作設計重點

[**`yajuu-senpai`**](../../../pets/yajuu-senpai/) · v1 · <!--timing:loops-->9<!--/timing--> 個動作已定稿 · 共 <!--timing:frames-->57<!--/timing--> 格 · [逐格播放時間](../../creation/contract.zh-TW.md#動畫列與播放時間)

| 狀態 | 需要保留的細節 |
| --- | --- |
| `waiting` | **那張熟悉的沙發** · <!--timing:waiting.frames-->6<!--/timing--> 格 · 每輪 <!--timing:waiting.ms-->1,010<!--/timing--> 毫秒<br>先輩往深色椅墊一靠，眨眼後抬頭看你。兩側扶手保持不動，頭部稍微一抬，就像在等你開口。 |
| `running` | **INMU KING** · <!--timing:running.frames-->6<!--/timing--> 格 · 每輪 <!--timing:running.ms-->820<!--/timing--> 毫秒<br>雙手一直放在腦後，屈膝下蹲兩次，第 05 格往前踢出一腳。雙肘向外張開，縮到 112 像素寬也看得出舞步。 |
| `review` | **野獣の眼光** · <!--timing:review.frames-->6<!--/timing--> 格 · 每輪 <!--timing:review.ms-->1,030<!--/timing--> 毫秒<br>身體幾乎不動，視線往旁邊一移，第 03、04 格盯著同一處整整 <!--timing:review.ms:3-4-->300<!--/timing--> 毫秒，第 05 格才眨眼。笑點就在這一停。 |
| `idle` | **待機眨眼** · <!--timing:idle.frames-->6<!--/timing--> 格 · 每輪 <!--timing:idle.ms-->1,100<!--/timing--> 毫秒<br>看先輩微微聳肩，在第 03 格閉眼，再放鬆回到第 01 格。雙腳始終踩穩地面。縮到桌面尺寸時，眼神和嘴角的線條還是要看得清楚。 |
| `running-right` | **向右跑** · <!--timing:running-right.frames-->8<!--/timing--> 格 · 每輪 <!--timing:running-right.ms-->1,060<!--/timing--> 毫秒<br>腳往前跨時，另一側的手臂跟著向前擺。跨大步時讓雙腿之間留出空隙，一眼就能看出跑動方向。 |
| `running-left` | **向左跑** · <!--timing:running-left.frames-->8<!--/timing--> 格 · 每輪 <!--timing:running-left.ms-->1,060<!--/timing--> 毫秒<br>每一格都是向右跑同一格的水平鏡像。轉向時保留畫格順序，兩邊的腳步才接得上。 |
| `waving` | **こ↑こ↓** · <!--timing:waving.frames-->4<!--/timing--> 格 · 每輪 <!--timing:waving.ms-->700<!--/timing--> 毫秒<br>食指跟著兩個重音往上指、向外帶，再往下指。往下指時多停一拍，讓第二個重音落得夠明確。 |
| `jumping` | **野獣の咆哮** · <!--timing:jumping.frames-->5<!--/timing--> 格 · 每輪 <!--timing:jumping.ms-->840<!--/timing--> 毫秒<br>先輩仰頭張嘴大吼。雙腳始終踩穩地面，靠頭部後仰的幅度帶出力道。 |
| `failed` | **疲れたもおおおん** · <!--timing:failed.frames-->8<!--/timing--> 格 · 每輪 <!--timing:failed.ms-->1,220<!--/timing--> 毫秒<br>先仰頭拖長音抱怨，再彎腰用雙手撐住膝蓋。腰和膝蓋一起彎下去，才能看出先輩是真的累癱了。 |

## 修改畫格前的檢查

1. 在播放器選擇 **Sheet timing**。本頁的畫格從 01 開始計算，[圖集座標](../../creation/contract.zh-TW.md#動畫列與播放時間)則從 0 開始。請保留 `(8, 2)` 和 `(8, 3)` 兩格相同的眼神。
2. 用 [A/B 比較器](../../development-tools/development-tools.zh-TW.md)，A 放定稿，B 放修改稿。在 `review` 按 **Face** 看眼神，在 `jumping` 按 **Feet** 看鞋子。切換淺色和深色背景，逐格檢查末格接回第一格是否自然。
3. 要更動定稿的姿勢或節奏，請先討論再重畫。原稿另存保留，試稿放在私人工作區。

[像素美術由 suwa68 創作](../../../credits/yajuu-senpai.json) · [CC BY-NC 4.0](../../../ASSETS-LICENSE.md) · [設計紀錄範本](../README.md#繁體中文)
