"""Figure 3-4: the four character-continuity conditions of the RQ4 experiment,
one row per reference-image source and one column per page, plus the
character sheet that the third condition conditions on.
Run from anywhere:  .venv/bin/python docs/thesis/figures/make_fig3_4_reference_sources.py
"""

from __future__ import annotations

from PIL import Image

import figlib

CONDITIONS = [
    ("none", "純文字"),
    ("previous_spread", "前一頁插畫"),
    ("character_sheet", "角色設定圖"),
    ("source_photo", "原始照片"),
]
PAGES = 4
CELL_W = 620
OUTPUT = "fig3-4-reference-sources.png"


def main() -> None:
    root = figlib.load_sources()["rq4_themepark"]
    cells: list[list[Image.Image | None]] = []
    for key, _ in CONDITIONS:
        row: list[Image.Image | None] = [
            Image.open(root / key / "illustrations" / f"page_{page:02d}.png")
            for page in range(1, PAGES + 1)
        ]
        sheet_path = root / "character_sheet" / "illustrations" / "references" / "character_sheet.png"
        row.append(Image.open(sheet_path) if key == "character_sheet" else None)
        cells.append(row)
    grid = figlib.grid(
        cells,
        cell_w=CELL_W,
        row_labels=[label for _, label in CONDITIONS],
        col_labels=[f"第 {page} 頁" for page in range(1, PAGES + 1)] + ["設定圖"],
    )
    figlib.save(grid, OUTPUT)


if __name__ == "__main__":
    main()
