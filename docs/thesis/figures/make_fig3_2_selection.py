"""Figure 3-2: every photo of the album, with the stage-0 cluster and relevance
score under each, the four photos the hybrid mode selected framed, and any
photo it replaced marked. Reads the same run as the storybook figures.
Run from anywhere:  .venv/bin/python docs/thesis/figures/make_fig3_2_selection.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

import figlib

COLUMNS = 8
THUMB_W = 320
THUMB_H = 240
CAPTION_H = 46
GAP = 14
SELECTED_RGB = (230, 120, 0)
REPLACED_RGB = (140, 140, 140)
FRAME_PX = 12
OUTPUT = "fig3-2-selection.png"


def _thumbnail(path: Path) -> Image.Image:
    with Image.open(path) as im:
        im = im.convert("RGB")
        scale = max(THUMB_W / im.width, THUMB_H / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        left = (im.width - THUMB_W) // 2
        top = (im.height - THUMB_H) // 2
        return im.crop((left, top, left + THUMB_W, top + THUMB_H))


def _dashed_rectangle(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    dash, step = 18, 30
    for x in range(x0, x1, step):
        draw.line([(x, y0), (min(x + dash, x1), y0)], fill=REPLACED_RGB, width=FRAME_PX)
        draw.line([(x, y1), (min(x + dash, x1), y1)], fill=REPLACED_RGB, width=FRAME_PX)
    for y in range(y0, y1, step):
        draw.line([(x0, y), (x0, min(y + dash, y1))], fill=REPLACED_RGB, width=FRAME_PX)
        draw.line([(x1, y), (x1, min(y + dash, y1))], fill=REPLACED_RGB, width=FRAME_PX)


def main() -> None:
    run = figlib.load_run(figlib.load_sources()["themepark_ghibli"])
    diagnostics = run["diagnostics"]
    photos = sorted(diagnostics["cluster_labels"], key=lambda p: Path(p).name)
    selected = {Path(p).name for p in run["result"]["selected_paths"]}
    replaced = {Path(r["removed"]).name for r in diagnostics.get("replacements", [])}
    scores = {Path(p).name: s for p, s in diagnostics.get("scores", {}).items()}

    rows = -(-len(photos) // COLUMNS)
    tile_h = THUMB_H + CAPTION_H
    sheet = Image.new(
        "RGB", (COLUMNS * THUMB_W + (COLUMNS - 1) * GAP, rows * tile_h + (rows - 1) * GAP), figlib.WHITE
    )
    draw = ImageDraw.Draw(sheet)
    caption_font = figlib.font(30)

    for index, photo in enumerate(photos):
        name = Path(photo).name
        x = (index % COLUMNS) * (THUMB_W + GAP)
        y = (index // COLUMNS) * (tile_h + GAP)
        sheet.paste(_thumbnail(figlib.REPO / photo), (x, y))
        box = (x + FRAME_PX // 2, y + FRAME_PX // 2, x + THUMB_W - FRAME_PX // 2, y + THUMB_H - FRAME_PX // 2)
        if name in selected:
            draw.rectangle(box, outline=SELECTED_RGB, width=FRAME_PX)
        elif name in replaced:
            _dashed_rectangle(draw, box)
        caption = f"群 {diagnostics['cluster_labels'][photo]}"
        if name in scores:
            caption += f"　{scores[name]:.1f}"
        if name in selected:
            caption = "入選　" + caption
        elif name in replaced:
            caption += "　替換"
        draw.text((x + 4, y + THUMB_H + 6), caption, fill=figlib.INK, font=caption_font)

    figlib.save(sheet, OUTPUT)


if __name__ == "__main__":
    main()
