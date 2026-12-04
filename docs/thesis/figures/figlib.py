"""Shared helpers for the chapter-3 figure scripts.

Every figure reads its inputs from a pipeline run directory named in
`sources.json` (keys -> paths relative to the repo root), so a figure can be
regenerated from the same run later. Output PNGs land next to this file.
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FIG_DIR = Path(__file__).resolve().parent
REPO = FIG_DIR.parents[2]
FONT_PATH = REPO / "assets" / "fonts" / "jf-openhuninn.ttf"
OUTPUT_WIDTH = 3300
WHITE = (255, 255, 255)
INK = (20, 20, 20)


def load_sources() -> dict[str, Path]:
    raw = json.loads((FIG_DIR / "sources.json").read_text(encoding="utf-8"))
    return {key: REPO / value for key, value in raw.items()}


def load_run(run_dir: Path) -> dict:
    result = json.loads((run_dir / "result.json").read_text(encoding="utf-8"))
    diagnostics_path = run_dir / "stage0_diagnostics.json"
    diagnostics = (
        json.loads(diagnostics_path.read_text(encoding="utf-8")) if diagnostics_path.exists() else {}
    )
    return {"result": result, "diagnostics": diagnostics, "dir": run_dir}


def pdf_pages(pdf: Path, dpi: int = 150) -> list[Image.Image]:
    import pymupdf

    pages = []
    with pymupdf.open(pdf) as doc:
        for page in doc:
            pix = page.get_pixmap(dpi=dpi)
            pages.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    return pages


def font(px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_PATH), px)


def fit_width(image: Image.Image, width: int) -> Image.Image:
    height = round(image.height * width / image.width)
    return image.convert("RGB").resize((width, height), Image.LANCZOS)


def grid(
    cells: list[list[Image.Image | None]],
    *,
    cell_w: int,
    gap: int = 24,
    row_labels: list[str] | None = None,
    col_labels: list[str] | None = None,
    label_px: int = 44,
) -> Image.Image:
    """White-background matrix of images; each cell scaled to `cell_w` wide.

    Row heights follow the tallest cell in the row. Row labels sit in a left
    gutter, column labels in a top band; a None cell is left blank.
    """
    scaled = [[fit_width(im, cell_w) if im is not None else None for im in row] for row in cells]
    row_heights = [max((im.height for im in row if im is not None), default=0) for row in scaled]
    columns = max(len(row) for row in scaled)
    gutter = label_px * 6 if row_labels else 0
    band = label_px + gap if col_labels else 0
    width = gutter + columns * cell_w + (columns - 1) * gap
    height = band + sum(row_heights) + (len(scaled) - 1) * gap
    sheet = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(sheet)
    label_font = font(label_px)

    if col_labels:
        for column, label in enumerate(col_labels):
            x = gutter + column * (cell_w + gap)
            draw.text((x, 0), label, fill=INK, font=label_font)

    y = band
    for row_index, row in enumerate(scaled):
        if row_labels:
            draw.text((0, y), row_labels[row_index], fill=INK, font=label_font)
        for column, im in enumerate(row):
            if im is not None:
                sheet.paste(im, (gutter + column * (cell_w + gap), y))
        y += row_heights[row_index] + gap
    return sheet


DOCX_WIDTH = 1650
DOCX_JPEG_QUALITY = 88


def save(image: Image.Image, name: str, width: int = OUTPUT_WIDTH) -> Path:
    """Write the print-resolution PNG and a half-size JPEG sibling.

    The Word export embeds the JPEG (a few hundred KB each) so the chapter
    stays small enough to send; the PNG is the master for print.
    """
    out = FIG_DIR / name
    master = fit_width(image, width)
    master.save(out, optimize=True)
    fit_width(master, DOCX_WIDTH).save(out.with_suffix(".jpg"), quality=DOCX_JPEG_QUALITY)
    print(out)
    return out
