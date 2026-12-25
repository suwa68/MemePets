# 參與開發

[回到首頁](../../README.zh-TW.md) · [English](../../CONTRIBUTING.md) · **繁體中文** · [日本語](CONTRIBUTING.ja.md)

**用一種語言就能參與。** Issue、Pull Request（PR）和文件可任選繁體中文、日文或英文，翻譯不影響合併。[回報問題](https://github.com/suwa68/MemePets/issues/new?template=bug-report.yml)與[建議新功能](https://github.com/suwa68/MemePets/issues/new?template=feature-request.yml)的表單雖是英文，也可用這三種語言中的任一種填寫。

## 選擇想做的事

- **新增角色**　先[提案](https://github.com/suwa68/MemePets/issues/new?template=new-pet-zh-tw.yml)，之後再補上可公開的全身設計稿。等維護者核准後再製作動畫。詳見[製作新桌寵](../creation/creating-a-pet.zh-TW.md)和[設計紀錄範本](../designs/README.md#繁體中文)。
- **修改現有角色**　先讀[設計紀錄](../designs/)，重畫定稿前請先討論。保留原作者署名，在 [`credits/<pet-id>.json`](../creation/creating-a-pet.zh-TW.md#3-填寫作者署名) 和 PR 中說明修改內容。
- **小幅修正或翻譯**　可以直接提交 PR。若改變工具行為，請附重現步驟或測試。

用瀏覽器就能[預覽和比較草稿](../development-tools/development-tools.zh-TW.md)，不用開終端機。想修改工具，可以先了解 [MemePets 如何讀取動畫（英文）](../architecture/README.md)。

## 授權與署名

請先閱讀[行為準則（英文）](../../CODE_OF_CONDUCT.md)。你保有作品的權利。程式碼、文件文字與翻譯採用 [MIT](../../LICENSE) 授權。每隻桌寵都要確認有權改作原始素材，並依署名檔所列的[美術授權條款](../../ASSETS-LICENSE.md)散布定稿圖集、預覽圖及修改版本。設計核准與公開發表的授權須分別確認。

請只使用適合工作場合的原創或已獲授權作品。新角色與現有角色（含野獸先輩）適用相同的審查標準。既有授權繼續有效。

- **原創角色與自創的動物迷因**　在權利齊備的前提下，預設採用 CC BY-NC 4.0。
- **第三方角色**　請遵守權利人的授權條件。如需採用其他授權，請先交由維護者審查，並在署名檔附上公開條款的連結。
- **以真人為靈感的風格化迷因**　採個案審查。請先[詢問私下聯絡方式](../../RIGHTS.md#繁體中文)，再與維護者確認改作和公開發表的依據。禁止重現真人相貌。

**權利尚未確認時，請只用文字提案。** 參考素材、授權紀錄、往來訊息、提示詞和工作檔請勿公開。禁止上傳真人照片或影片、深偽素材、個人資料，以及色情、羞辱或騷擾他人的內容。

## 設定開發環境與測試

Fork 專案，從最新的 `main` 建立分支。角色用 `feature/<pet-id>`，其他分支用簡短、清楚的名稱。程式碼與提交訊息使用英文，提交訊息遵循 [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)。只修改文件可直接跳到[提交 PR](#提交-pull-request)。

請使用 Python 3.9 以上版本和 Pillow，在專案根目錄執行指令。Windows 請將 `python3` 換成 `py`，`.venv/bin/python` 換成 `.venv\Scripts\python.exe`。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

修改程式後，執行以下兩項檢查。若修改角色，請先[產生預覽](../creation/creating-a-pet.zh-TW.md#4-產生預覽並檢查動作)。

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/pet.py check
```

`check` 會檢查套件、署名、設計紀錄、預覽圖、兩個工具的角色清單和[動畫時間表](../creation/contract.zh-TW.md#動畫列與播放時間)，不會安裝桌寵。若兩個 PR 同時新增角色，請保留雙方檔案，更新分支後重跑 `gallery`。

### 隔離安裝測試

修改套件後請先用暫時的 `CODEX_HOME` 測試安裝。以下為 macOS 和 Linux 範例，請把 `yajuu-senpai` 換成你的角色 ID。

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

### 在瀏覽器測試開發工具

若已安裝 Playwright 和 Chromium，可執行 `node tests/tools-browser.cjs`，離線測試畫格順序、游標移入、同步播放、放大、署名和窄螢幕排版。

### 在自己的電腦安裝測試版（選用）

通過隔離測試後，可安裝到自己的 Codex 主目錄，再依照[顯示桌寵](../install/install.zh-TW.md#顯示桌寵)的步驟選取角色。

- 執行 `.venv/bin/python scripts/pet.py install pets/yajuu-senpai` 安裝，工具不會覆寫現有資料夾。
- 先切換到另一隻桌寵，再用原套件執行 `.venv/bin/python scripts/pet.py uninstall pets/yajuu-senpai`。若安裝目錄的內容與原套件不符，工具會停止移除。

## 提交 Pull Request

1. 用 `git status --short` 和 `git diff --cached --name-only` 核對檔案，排除私人素材、自動產生的審查頁面、本機檢查結果和測試圖樣。
2. 將分支推送到自己的 Fork，向 `main` 提交 PR。每個 PR 聚焦一個主題，附上相關 Issue 和設計核准紀錄的連結。若畫面有變，請附上修改前後的預覽。
3. 若修改程式或角色，請分別列出自動化測試、隔離安裝與 Desktop 手動驗證的結果，標明未執行的項目。在同一分支處理 CI 失敗和審查意見。
