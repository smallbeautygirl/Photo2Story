"""Figures 3-6 and 3-7: all four assembled spreads of one storybook, 2 x 2.
Only the PDF is read, never the source photos, so the family album figure
shows generated pages alone.
Run from anywhere:
  .venv/bin/python docs/thesis/figures/make_fig3_6_book.py themepark_ghibli fig3-6-book-themepark.png
  .venv/bin/python docs/thesis/figures/make_fig3_6_book.py cingjing_ghibli fig3-7-book-cingjing.png
"""

from __future__ import annotations

import sys

import figlib

CELL_W = 1560


def main(source_key: str, output_name: str) -> None:
    pdf = figlib.load_sources()[source_key] / "storybook.pdf"
    spreads = figlib.pdf_pages(pdf, dpi=200)
    rows = [spreads[i : i + 2] for i in range(0, len(spreads), 2)]
    grid = figlib.grid(rows, cell_w=CELL_W)
    figlib.save(grid, output_name)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
