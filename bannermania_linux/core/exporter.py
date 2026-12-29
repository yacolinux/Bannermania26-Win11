"""PNG and PDF (Tiled Multi-Page & Single Panoramic) export engine for BannerMania-Linux."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Tuple

from PIL import Image
from reportlab.lib.pagesizes import A4, LETTER, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas as rl_canvas


def export_png(img: Image.Image, output_path: Path) -> Path:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, format="PNG", optimize=True)
    return out


def export_panoramic_pdf(img: Image.Image, output_path: Path, height_mm: float = 210.0) -> Path:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    iw, ih = img.size
    page_h = height_mm * mm
    page_w = page_h * (iw / max(1, ih))
    c = rl_canvas.Canvas(str(out), pagesize=(page_w, page_h))
    c.setTitle("BannerMania-Linux Panoramic Banner")
    c.drawImage(ImageReader(img.convert("RGB")), 0, 0, width=page_w, height=page_h)
    c.showPage()
    c.save()
    return out


def export_tiled_pdf(
    img: Image.Image,
    output_path: Path,
    paper_size: str = "Letter",
) -> Tuple[Path, int]:
    """Slice a long BannerMania banner into landscape pages with cut/tape guides."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    base = A4 if paper_size.upper() == "A4" else LETTER
    pw, ph = landscape(base)

    margin_x = 10 * mm
    margin_y = 12 * mm
    printable_w = pw - margin_x * 2
    printable_h = ph - margin_y * 2

    iw, ih = img.size
    px_per_pt = ih / printable_h
    slice_w_px = max(120, int(round(printable_w * px_per_pt)))
    num_pages = max(1, math.ceil(iw / slice_w_px))

    c = rl_canvas.Canvas(str(out), pagesize=(pw, ph))
    c.setTitle("BannerMania-Linux Tiled Banner")
    rgb = img.convert("RGB")

    for idx in range(num_pages):
        x0 = idx * slice_w_px
        x1 = min(iw, x0 + slice_w_px)
        tile = rgb.crop((x0, 0, x1, ih))
        tile_w_pt = (x1 - x0) / px_per_pt
        c.drawImage(ImageReader(tile), margin_x, margin_y, width=tile_w_pt, height=printable_h)

        c.setStrokeColorRGB(0.45, 0.45, 0.45)
        c.setLineWidth(0.5)
        c.rect(margin_x, margin_y, tile_w_pt, printable_h, stroke=1, fill=0)
        c.setFont("Courier", 8)
        c.setFillColorRGB(0.3, 0.3, 0.3)
        c.drawString(
            margin_x,
            4 * mm,
            f"BannerMania-Linux  |  Sheet {idx + 1} of {num_pages}  |  Align & tape along border",
        )
        c.showPage()

    c.save()
    return out, num_pages
