# 第三章的圖怎麼重產

每張圖由同目錄的一個腳本從 `sources.json` 指定的執行目錄產生：`fig3-x.png`
是 3300 px 的列印母片，`fig3-x.jpg` 是 1650 px 的 Word 用副本（`figlib.save`
同時寫出兩個）。執行目錄在 `output/` 下，不進版控；`sources.json` 記錄的是
2026-12-03 用 `configs/thesis_fig.yaml` 跑出的五本書與 RQ4 實驗的目錄名稱。

```bash
cd docs/thesis/figures
PY=../../../.venv/bin/python
$PY make_fig3_1_pipeline.py                      # 流程圖（不讀執行目錄）
$PY make_fig3_2_selection.py
$PY make_fig3_3_illustrations.py
$PY make_fig3_4_reference_sources.py
$PY make_fig3_5_styles.py
$PY make_fig3_6_book.py themepark_ghibli fig3-6-book-themepark.png
$PY make_fig3_6_book.py cingjing_ghibli fig3-7-book-cingjing.png
$PY make_table3_2.py                             # 印出表 3-2 的 Markdown
```

要用新的執行結果重產，先改 `sources.json` 裡的目錄，再跑上面的指令。清境農場
（作者家庭相簿）的圖只讀 `storybook.pdf`，不讀原始照片。

Word 匯出：`npm install` 一次，然後
`node scripts/export_chapter_docx.js docs/thesis/chapter3_methodology.md docs/thesis/exports/<日期>-chapter3-draft.docx`。
