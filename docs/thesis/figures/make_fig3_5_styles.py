"""Figure 3-5: the first assembled spread of the same album in the four
illustration styles, text and zhuyin included. Style names sit in a band
above each row so they never cover the page text.
Run from anywhere:  .venv/bin/python docs/thesis/figures/make_fig3_5_styles.py
"""

from __future__ import annotations

from PIL import Image

import figlib

STYLES = [
    ("themepark_ghibli", "吉卜力"),
    ("themepark_pixar", "皮克斯 3D"),
    ("themepark_disney", "經典迪士尼"),
    ("themepark_crayon", "蠟筆"),
]
CELL_W = 1560
GAP = 24
OUTPUT = "fig3-5-styles.png"


def main() -> None:
    sources = figlib.load_sources()
    spreads = [figlib.pdf_pages(sources[key] / "storybook.pdf", dpi=200)[0] for key, _ in STYLES]
    labels = [label for _, label in STYLES]
    rows = [
        figlib.grid([spreads[i : i + 2]], cell_w=CELL_W, gap=GAP, col_labels=labels[i : i + 2])
        for i in range(0, len(spreads), 2)
    ]
    sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows) + GAP), figlib.WHITE)
    y = 0
    for row in rows:
        sheet.paste(row, (0, y))
        y += row.height + GAP
    figlib.save(sheet, OUTPUT)


if __name__ == "__main__":
    main()
