"""Figure 3-3: the four selected photos (top row) and the illustration generated
from each one's description (bottom row), from the same run as the storybook.
Run from anywhere:  .venv/bin/python docs/thesis/figures/make_fig3_3_illustrations.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

import figlib

CELL_W = 760
SPREAD_RATIO = 1408 / 992
OUTPUT = "fig3-3-illustrations.png"


def _cover_crop(path: Path, ratio: float) -> Image.Image:
    """Centre-crop a photo to `ratio` (w/h) so it sits level with the illustration."""
    with Image.open(path) as im:
        im = im.convert("RGB")
        if im.width / im.height > ratio:
            new_w = round(im.height * ratio)
            left = (im.width - new_w) // 2
            return im.crop((left, 0, left + new_w, im.height))
        new_h = round(im.width / ratio)
        top = (im.height - new_h) // 2
        return im.crop((0, top, im.width, top + new_h))


def main() -> None:
    run = figlib.load_run(figlib.load_sources()["themepark_ghibli"])
    pages = run["result"]["pages"]
    photos = [_cover_crop(figlib.REPO / p["source_photo"], SPREAD_RATIO) for p in pages]
    illustrations = [Image.open(run["dir"] / p["illustration"]) for p in pages]
    sheet = figlib.grid(
        [photos, illustrations],
        cell_w=CELL_W,
        row_labels=["原始照片", "插畫"],
        col_labels=[f"第 {p['page']} 頁" for p in pages],
    )
    figlib.save(sheet, OUTPUT)


if __name__ == "__main__":
    main()
