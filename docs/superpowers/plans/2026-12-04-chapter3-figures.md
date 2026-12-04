# 第三章範例圖與第二輪修訂 — 實作計畫

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 第三章每個階段都有一張用 ThemePark_11 貫穿的真實範例圖（外加家庭相簿成書一張），套用教授 12-01 版的全部文字修訂，3.8 移到第四章，並匯出新的 Word 給教授。

**Architecture:** 圖全部由 `docs/thesis/figures/` 下的 Python 腳本從 `sources.json` 指定的執行目錄產生 PNG；共用的讀檔、縮圖、字型、PDF 轉圖邏輯放在同目錄的 `figlib.py`。章節 md 以 `![圖說](figures/fig3-x.png)` 引用；既有的 `scripts/export_chapter_docx.js` 嵌圖輸出 Word。`output/*` 在 `.gitignore` 裡，執行目錄不進版控，進版控的是腳本、`sources.json` 和產出的 PNG。

**Tech Stack:** Python 3.14（`.venv`）、Pillow、pymupdf（已裝）、Node 24 + `docx` npm、LibreOffice（僅用來把 docx 轉圖檢查）。

**Spec:** `docs/superpowers/specs/2026-12-03-chapter3-figures-design.md`

## Global Constraints

- 寫作規範 `.claude/rules/thesis-writing.md` 適用於正文與圖說：無「——」、無「；」、不寫實作細節、術語首次出現給定義、英文括號每章一次。
- Python 依 `.claude/rules/code-style.md`：`from __future__ import annotations`、`pathlib.Path`、100 字元、無 `print()` 以外的輸出（產圖腳本是 CLI，可 `print` 寫出的路徑）。
- 圖的來源目錄（已跑好、不可重跑替換）：
  - ThemePark_11 吉卜力 `output/thesis_fig_v3/thesis_fig_ghibli_20261203_102241`
  - 皮克斯 `output/thesis_fig_v3/thesis_fig_pixar_20261203_102448`
  - 迪士尼 `output/thesis_fig_v3/thesis_fig_disney_20261203_102714`
  - 蠟筆 `output/thesis_fig_v3/thesis_fig_crayon_20261203_102958`
  - 清境農場吉卜力 `output/thesis_fig_v3/thesis_fig_ghibli_20261203_103111`
  - RQ4 四條件 `output/character_reference/cufed_ThemePark_11_89804841@N00/{none,previous_spread,character_sheet,source_photo}/illustrations/page_0N.png`，角色設定圖 `…/character_sheet/illustrations/references/character_sheet.png`
- 執行目錄內的檔案：`result.json`（`context`、`effective_context`、`narrative`、`selected_paths`、`pages[]{page, source_photo, vlm_description, page_text, illustration}`）、`stage0_diagnostics.json`（`cluster_labels`、`scores`、`replacements`、`descriptions`）、`illustrations/page_0N.png`（1408×992）、`storybook.pdf`（每頁一個跨頁，1190×842 pt）。
- 清境農場的圖**只能**用 `storybook.pdf` 或 `illustrations/`，不得貼原始照片。
- 所有 PNG 寬度 3300 px（與 `fig3-1-pipeline.png` 同級的列印解析度），白底。
- 中文字型：`assets/fonts/jf-openhuninn.ttf`（repo 內，`stage0_contact_sheet.py` 已在用）。

## Review Focus

1. 清境農場的任何圖裡出現原始照片 → 違反隱私決定；Task 7 的驗證步驟用 `sources.json` 只給 PDF 路徑來防。
2. 圖說裡出現「——」「；」或實作用語（種子、設定檔、JSON）→ Task 8 的 grep 檢查。
3. 章節刪掉 3.8 後，第一章或第三章其他地方仍引用「3.8 節」→ Task 1 的 grep 檢查。
4. Word 匯出把每張圖都當成 3420×1200 縮放 → 直式或 2×2 的圖會變形；Task 9 改成讀 PNG 實際尺寸。
5. 圖 3-2 標示的選取結果與圖 3-3/3-6 的四頁不一致 → Task 3 的驗證步驟比對 `selected_paths` 與 `pages[].source_photo`。

---

### Task 1: 文字修訂、3.8 搬到第四章

**Files:**
- Modify: `docs/thesis/chapter3_methodology.md`
- Create: `docs/thesis/chapter4_experiments.md`

- [ ] **Step 1: 建第四章佔位檔**，內容依序：`# 第四章 實驗設計與結果`、一行「> 4.1 以下待寫。」、`## 4.9 已知限制` 標題，然後把第三章 3.8 的六段（本節列出…、角色一致性、資訊只經由文字描述傳遞、時序依賴拍攝時間、沒有內容過濾、版面的語意盲點）原文搬入，並把「（3.5 節）」改「（第三章 3.5 節）」、「（3.7 節決策二）」改「（第三章 3.7 節決策二）」、「（第一章 1.4 節）」不變。
- [ ] **Step 2: 從第三章刪除 `## 3.8 已知限制` 整節**（標題到檔尾）。
- [ ] **Step 3: 套用教授的修訂**，逐條：
  - 刪開頭 `> 草稿版本 — …` 整段。
  - 3.1：`**RQ1** 比較` → `**RQ1**：比較`，RQ2–RQ4 同；「具體性」→「具體程度」。
  - 3.2 第一句改為系統概念的敘述（教授：「要講的是整個系統概念，不是教人家讀流程圖」）：「Photo2Story 先從使用者上傳的照片中選出少數幾張，再依這些照片的描述與故事主題生成逐頁文字與插畫，最後組裝成一本可列印的繪本。四個階段依序串接，如圖 3-1 所示。」
  - 3.2 四階段段落補模型：「並以視覺語言模型為每張照片產出一段照片描述」「以大型語言模型生成逐頁的故事文字」「以擴散模型為每一頁生成插畫」。
  - 全文 `` `[CITATION NEEDED: …]` `` → `[?]`（正則 `` `\[CITATION NEEDED:[^\]]*\]` `` → `[?]`）。
  - 3.3 表格「做法」欄每格句尾加「。」。
  - 3.4：「可省略的因果推論步驟（對應 RQ3）：」→「因果推論步驟（對應 RQ3），」；「第二步是逐頁生成：」→「第二步是逐頁生成，」。
  - 3.5：刪「前兩種來源的第一頁沒有參考可用，固定以純文字生成。三種來源的取捨見 3.7 節決策四。」
  - 3.6：標題 `## 3.6 第四階段：跨頁組裝`；「組裝為最終的 PDF」→「組裝為最終的繪本」；「本節的權重與各項門檻皆以數張樣本跨頁人工調定，未以第四章的實驗資料調校。」→ 設計文件「已定案的決定」第一條的那句；「整個處理流程固定使用同一套字型：中文以…英文以 Open Sans。」→「整個處理流程固定使用同一套字型。」；「並補上該詞庫對常見破音字（如「著」）、輕聲與「和」等讀法的錯誤」→「並補上該詞庫對常見破音字讀法的錯誤」。
  - 3.7：決策三刪「（3.6 節）」；決策四刪「3.5 節的」與最後一句「本研究不預先選定其一，…使差異只來自參考影像。」
- [ ] **Step 4: 驗證**
  Run: `grep -n "3\.8 節\|3\.8節\|CITATION NEEDED\|——\|；" docs/thesis/chapter3_methodology.md docs/thesis/chapter1_motivation.md | grep -v '^docs/thesis/chapter1'`
  Expected: 第三章沒有任何輸出（第一章的「；」「——」留待該章修訂）。
  Run: `grep -c "已知限制" docs/thesis/chapter4_experiments.md` → `1`。
- [ ] **Step 5: Commit**
  `git add docs/thesis/chapter3_methodology.md docs/thesis/chapter4_experiments.md && git commit -m "docs(thesis): 📝 apply advisor's second-round edits to ch3 and move limitations to ch4"`

### Task 2: `figlib.py` 與 `sources.json`

**Files:**
- Create: `docs/thesis/figures/figlib.py`
- Create: `docs/thesis/figures/sources.json`

**Interfaces (Produces):**
- `REPO: Path`（`figlib.py` 的上三層）；`FIG_DIR: Path = REPO / "docs/thesis/figures"`
- `load_sources() -> dict[str, Path]`：讀 `sources.json`（鍵 → 相對 repo 的目錄或檔案路徑，回傳絕對 Path）。
- `load_run(run_dir: Path) -> dict`：回傳 `{"result": result.json 內容, "diagnostics": stage0_diagnostics.json 內容或 {}, "dir": run_dir}`。
- `pdf_pages(pdf: Path, dpi: int = 150) -> list[Image.Image]`：pymupdf 逐頁轉 RGB。
- `grid(cells: list[list[Image.Image]], *, cell_w: int, gap: int = 24, row_labels: list[str] | None = None, col_labels: list[str] | None = None, label_px: int = 44) -> Image.Image`：白底方陣，每格等比縮到 `cell_w` 寬，列標籤置左、欄標籤置上，用 `font(label_px)`。
- `font(px: int) -> ImageFont.FreeTypeFont`：載入 `assets/fonts/jf-openhuninn.ttf`。
- `save(image: Image.Image, name: str, width: int = 3300) -> Path`：等比縮到 `width`、存 `FIG_DIR / name`、印出路徑。

- [ ] **Step 1: 寫 `sources.json`**：鍵 `themepark_ghibli`、`themepark_pixar`、`themepark_disney`、`themepark_crayon`、`cingjing_ghibli`（值為 Global Constraints 的五個目錄）、`rq4_themepark`（`output/character_reference/cufed_ThemePark_11_89804841@N00`）。
- [ ] **Step 2: 實作 `figlib.py`** 上述六個函式。`grid` 的縮放用 `Image.thumbnail` 等比；列標籤欄寬固定 `label_px * 6`。
- [ ] **Step 3: 驗證**
  Run: `cd docs/thesis/figures && ../../../.venv/bin/python -c "import figlib; s=figlib.load_sources(); print({k: v.exists() for k, v in s.items()})"`
  Expected: 六個鍵全為 `True`。
- [ ] **Step 4: Commit**
  `git add docs/thesis/figures/figlib.py docs/thesis/figures/sources.json && git commit -m "docs(thesis): 📝 add shared figure helpers and run manifest for chapter 3 figures"`

### Task 3: 圖 3-2 照片選取

**Files:**
- Create: `docs/thesis/figures/make_fig3_2_selection.py`
- Output: `docs/thesis/figures/fig3-2-selection.png`

**Interfaces (Consumes):** `figlib.load_sources`、`load_run`、`font`、`save`。

- [ ] **Step 1: 實作**：讀 `themepark_ghibli`；`image_paths` = `diagnostics["cluster_labels"]` 的鍵依檔名排序（46 張）；每張縮圖 320 px 寬、8 欄；縮圖下方一行標籤 `群 {cluster}　{score:.1f}`（分數來自 `diagnostics["scores"]`，沒有分數的照片只標群）；`result["selected_paths"]` 內的四張加 12 px 橘色框（`(230, 120, 0)`）並在標籤前加「✔」；`diagnostics["replacements"]` 內被 `removed` 的照片加灰色虛線框並標「替換」。白底、黑字、字型 `font(30)`。
- [ ] **Step 2: 執行**
  Run: `cd docs/thesis/figures && ../../../.venv/bin/python make_fig3_2_selection.py`
  Expected: 印出 `fig3-2-selection.png`；`python -c "from PIL import Image; print(Image.open('docs/thesis/figures/fig3-2-selection.png').size)"` 寬 3300。
- [ ] **Step 3: 驗證一致性**
  Run: `python3 -c "import json;r=json.load(open('output/thesis_fig_v3/thesis_fig_ghibli_20261203_102241/result.json'));print(sorted(p.split('/')[-1] for p in r['selected_paths'])==sorted(p['source_photo'].split('/')[-1] for p in r['pages']))"`
  Expected: `True`。
- [ ] **Step 4: 目視**：Read 圖檔，確認四張加框的是 015、021、027、044。
- [ ] **Step 5: Commit** 腳本與 PNG。

### Task 4: 圖 3-3 照片到插畫

**Files:**
- Create: `docs/thesis/figures/make_fig3_3_illustrations.py`
- Output: `docs/thesis/figures/fig3-3-illustrations.png`

- [ ] **Step 1: 實作**：讀 `themepark_ghibli`；上排 `pages[].source_photo`（置中裁成 1408:992 比例），下排 `pages[].illustration`；`grid(..., row_labels=["原始照片", "插畫"], col_labels=["第 1 頁", …, "第 4 頁"])`。
- [ ] **Step 2: 執行並目視**（同 Task 3 的 Run 形式）。
- [ ] **Step 3: Commit**。

### Task 5: 圖 3-4 角色延續的四個條件

**Files:**
- Create: `docs/thesis/figures/make_fig3_4_reference_sources.py`
- Output: `docs/thesis/figures/fig3-4-reference-sources.png`

- [ ] **Step 1: 實作**：讀 `rq4_themepark`；四列依序 `none`→「純文字」、`previous_spread`→「前一頁插畫」、`character_sheet`→「角色設定圖」、`source_photo`→「原始照片」；四欄為 page_01–04；右側額外一欄只在「角色設定圖」列放 `references/character_sheet.png`，欄標籤「設定圖」。
- [ ] **Step 2: 執行並目視**；確認第一列第 1 頁與 Task 4 下排第 1 頁相同構圖（同種子）。
- [ ] **Step 3: Commit**。

### Task 6: 圖 3-5 四種畫風的同一跨頁

**Files:**
- Create: `docs/thesis/figures/make_fig3_5_styles.py`
- Output: `docs/thesis/figures/fig3-5-styles.png`

- [ ] **Step 1: 實作**：四個 themepark 來源各取 `pdf_pages(storybook.pdf)[0]`，2×2，標籤「吉卜力」「皮克斯 3D」「經典迪士尼」「蠟筆」。
- [ ] **Step 2: 執行並目視**（文字與注音要清楚，必要時 dpi 提到 200）。
- [ ] **Step 3: Commit**。

### Task 7: 圖 3-6、3-7 整本書

**Files:**
- Create: `docs/thesis/figures/make_fig3_6_book.py`（參數：來源鍵、輸出檔名）
- Output: `docs/thesis/figures/fig3-6-book-themepark.png`、`docs/thesis/figures/fig3-7-book-cingjing.png`

- [ ] **Step 1: 實作**：`pdf_pages` 四頁 2×2，標籤「第 1 頁」…；CLI `python make_fig3_6_book.py themepark_ghibli fig3-6-book-themepark.png`。
- [ ] **Step 2: 執行兩次**（themepark_ghibli、cingjing_ghibli）並目視。
- [ ] **Step 3: 驗證隱私**
  Run: `grep -n "data/清境\|清境.*jpg" docs/thesis/figures/make_fig3_6_book.py docs/thesis/figures/sources.json`
  Expected: 無輸出（腳本只讀 PDF）。
- [ ] **Step 4: Commit**。

### Task 8: 把圖與表放進第三章

**Files:**
- Create: `docs/thesis/figures/make_table3_2.py`（印出 markdown 表）
- Modify: `docs/thesis/chapter3_methodology.md`

- [ ] **Step 1: `make_table3_2.py`**：讀 `themepark_ghibli`，印三欄表「頁 | 照片描述（節錄前 60 字）| 生成的頁面文字」，表前一行印故事大綱全文。
- [ ] **Step 2: 插入圖與圖說**（每張圖：`![圖 3-N　標題](figures/fig3-N-….png)` 一行、空行、`**圖 3-N　標題** 圖說`）：
  - 圖 3-2 在 3.3 表格後的說明段之後：「圖 3-2　第一階段的照片選取。相簿共 46 張，故事主題為使用者提供的「a family trip to Disneyland with the kids」。每張照片標示所屬的視覺分群與相關性分數，加框者為混合過濾法選出的 4 張。」
  - 表 3-2 在 3.4 末：「表 3-2　故事生成範例。」加 `make_table3_2.py` 的輸出。
  - 圖 3-3 在 3.5 畫風段之後：「圖 3-3　第三階段的插畫生成。上排為第一階段選出的 4 張照片，下排為依其描述生成的吉卜力畫風插畫。」
  - 圖 3-4 在 3.5 末：「圖 3-4　角色延續的四種條件。每列為一種參考影像來源，每欄為一頁。純文字條件下角色外觀逐頁改變，影像條件下較穩定，但原始照片條件未完成重繪。右側為角色設定圖。」
  - 圖 3-5、3-6、3-7 在 3.6 末：「圖 3-5　同一跨頁在四種畫風下的組裝結果。四種畫風各自獨立生成，故事文字略有差異。」「圖 3-6　ThemePark_11 相簿的完整繪本（吉卜力畫風）。」「圖 3-7　作者家庭舊照片相簿的完整繪本。原始照片為翻拍底片，經家人同意使用，本文只呈現生成結果。」
  - 3.2 提到 `圖 3-1` 之處不動；確認全章圖號 3-1…3-7 依出現順序遞增。
- [ ] **Step 3: 驗證**
  Run: `grep -o "圖 3-[0-9]" docs/thesis/chapter3_methodology.md | uniq | tr '\n' ' '` → `圖 3-1 圖 3-2 圖 3-3 圖 3-4 圖 3-5 圖 3-6 圖 3-7`（各可重複出現，順序遞增）。
  Run: `grep -n "——\|；" docs/thesis/chapter3_methodology.md` → 無。
  Run: `ls docs/thesis/figures/fig3-*.png | wc -l` → `7`。
- [ ] **Step 4: Commit**。

### Task 9: Word 匯出

**Files:**
- Modify: `scripts/export_chapter_docx.js:88-100`
- Create: `package.json`（`{"private": true, "devDependencies": {"docx": "^9"}}`）；`.gitignore` 加 `node_modules/`

- [ ] **Step 1: 修 `image()`**：用 PNG 檔頭讀寬高（IHDR：第 16–24 byte 兩個 big-endian uint32），`widthPx = 620`，`heightPx = Math.round(widthPx * height / width)`；移除「the figure is 3420x1200 px」註解。圖 3-2（直幅較高）高度超過 760 時改以 `heightPx = 760` 為準反推寬度。
- [ ] **Step 2: 裝 docx**：`npm install`（產生 `package-lock.json`，一併進版控）。
- [ ] **Step 3: 匯出**
  Run: `node scripts/export_chapter_docx.js docs/thesis/chapter3_methodology.md docs/thesis/exports/2026-12-04-chapter3-draft.docx`
  Expected: 檔案存在且 > 5 MB（七張圖）。
- [ ] **Step 4: 目視**：`soffice --headless --convert-to pdf` 後用 pymupdf 轉前 6 頁為圖，Read 確認每張圖比例正確、圖說在圖下方、表 3-2 完整。
- [ ] **Step 5: Commit** `scripts/export_chapter_docx.js package.json package-lock.json .gitignore docs/thesis/exports/2026-12-04-chapter3-draft.docx`。

### Task 10: 收尾

- [ ] **Step 1:** 更新 `docs/adr/0004-flux-kontext-character-reference.md` 末尾「Not yet implemented」段為一句現況（已實作三種參考來源、提示字修正 b25cdb4）。
- [ ] **Step 2:** 把這份計畫裡用到的執行目錄名稱寫進 `docs/thesis/figures/README.md`（一段：怎麼重產所有圖：`for f in make_fig3_*.py; do python $f; done`）。
- [ ] **Step 3:** Commit；`git push`。
