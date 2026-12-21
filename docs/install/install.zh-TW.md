# 安裝野獸先輩

[回到首頁](../../README.zh-TW.md) · [English](install.md) · **繁體中文** · [日本語](install.ja.md)

適用於 Mac 和 Windows 版 Codex Desktop。全程不用開終端機。已經安裝過的話，直接跳到[顯示桌寵](#顯示桌寵)。

## 請 Codex 幫你安裝

在這台電腦上開啟 Codex Desktop，把下面整段複製到新的本機對話，送出即可。

```text
請在這台電腦安裝桌寵「野獣先輩」。
從 https://github.com/suwa68/inmu-codex-pet 的 pets/yajuu-senpai/
只下載 pet.json 和 spritesheet.webp，確認兩個檔案都有效。
放到 Codex 主目錄（CODEX_HOME，預設為 ~/.codex）下的 pets/yajuu-senpai/。
若已有 yajuu-senpai 資料夾，請保留原本的內容並停止安裝。
不要執行下載的程式。完成後請告訴我如何在桌面顯示先輩。
```

安裝完成後，請依照下一節的步驟在 Codex 選取先輩。如果你已經下載 ZIP，或 Codex 無法下載檔案，可以[自己複製資料夾](#自己複製資料夾)。

## 顯示桌寵

1. 在 Codex Desktop 開啟 **設定（Settings）→ 桌寵（Pets）**，按 **重新整理（Refresh）**。
2. 在清單中選取 **野獣先輩**，名稱用的是日文的「獣」。
3. 如果桌面上還沒看到先輩，在對話框輸入 `/pet`，或從指令選單選 **Show pet**。再輸入一次會隱藏桌寵。

## 自己複製資料夾

1. [下載 ZIP](https://api.github.com/repos/suwa68/inmu-codex-pet/zipball)。Mac 連按兩下解壓縮，Windows 按右鍵選 **全部解壓縮**。已解壓縮就從第 2 步開始。
2. 打開解壓縮後的資料夾，進入 `pets`，複製整個 `yajuu-senpai` 資料夾。如果手上是單一角色的 ZIP，解壓縮後就會看到這個資料夾。
3. 開啟安裝位置。
   - **Mac** 在 Finder 按 **⌘ + Shift + G**，貼上 `~/.codex`，按 Return。
   - **Windows** 按 **Win + E** 開啟檔案總管，在上方網址列貼上 `%USERPROFILE%\.codex`，按 Enter。
4. 打開裡面的 `pets` 資料夾，找不到就新增一個。如果裡面已有 `yajuu-senpai`，直接到下一步。否則，貼上剛才複製的資料夾。
5. 回到 Codex Desktop，照[顯示桌寵](#顯示桌寵)的步驟選取先輩。

**清單找不到先輩？** 打開剛貼上的 `yajuu-senpai`，應該直接看到以下兩個檔案。若還有一層同名資料夾，請把內層那份放到 `pets` 下，再按 **Refresh**。

```text
pets/
└── yajuu-senpai/
    ├── pet.json
    └── spritesheet.webp
```

如果你曾自行設定 `CODEX_HOME`，請使用該位置下的 `pets` 資料夾。

## 解除安裝

只想暫時隱藏時，輸入 `/pet` 即可。若要移除，先選另一隻桌寵，再把安裝位置裡的 `yajuu-senpai` 移到垃圾桶，保留 `pets` 和其他角色。

[桌寵操作說明](https://learn.chatgpt.com/docs/pets) · [回報安裝問題](https://github.com/suwa68/inmu-codex-pet/issues/new?template=bug-report.yml)
