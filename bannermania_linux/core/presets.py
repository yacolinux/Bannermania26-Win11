"""Classic BannerMania (1989) Fonts, 20 Warp Shapes, 16 Special Effects, and 12 EGA Color Schemes."""

from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import ImageFont

_WIN_FONTS = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"


@dataclass(frozen=True)
class BannerFontSpec:
    name: str
    candidates: Tuple[str, ...]
    uppercase_only: bool = False
    stencil_cuts: bool = False
    stretch_x: float = 1.0


BANNER_FONTS: List[BannerFontSpec] = [
    BannerFontSpec(
        name="Broadway",
        candidates=(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            str(_WIN_FONTS / "ariblk.ttf"),
            str(_WIN_FONTS / "arialbd.ttf"),
        ),
        uppercase_only=True,
        stretch_x=1.28,
    ),
    BannerFontSpec(
        name="Hollywood",
        candidates=(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            str(_WIN_FONTS / "arialbi.ttf"),
            str(_WIN_FONTS / "arialbd.ttf"),
        ),
        uppercase_only=True,
        stretch_x=1.12,
    ),
    BannerFontSpec(
        name="Block",
        candidates=(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
            str(_WIN_FONTS / "impact.ttf"),
            str(_WIN_FONTS / "arialbd.ttf"),
        ),
        uppercase_only=True,
        stretch_x=1.0,
    ),
    BannerFontSpec(
        name="Western",
        candidates=(
            "/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            str(_WIN_FONTS / "impact.ttf"),
            str(_WIN_FONTS / "timesbd.ttf"),
        ),
        uppercase_only=True,
        stretch_x=0.78,
    ),
    BannerFontSpec(
        name="Circus",
        candidates=(
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            str(_WIN_FONTS / "georgiab.ttf"),
            str(_WIN_FONTS / "timesbd.ttf"),
        ),
        uppercase_only=True,
        stretch_x=1.18,
    ),
    BannerFontSpec(
        name="Deco",
        candidates=(
            "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            str(_WIN_FONTS / "trebucbd.ttf"),
            str(_WIN_FONTS / "arialbd.ttf"),
        ),
        uppercase_only=True,
        stretch_x=0.72,
    ),
    BannerFontSpec(
        name="Futura",
        candidates=(
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            str(_WIN_FONTS / "verdanab.ttf"),
            str(_WIN_FONTS / "arialbd.ttf"),
        ),
        stretch_x=1.05,
    ),
    BannerFontSpec(
        name="Modern",
        candidates=(
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            str(_WIN_FONTS / "seguisb.ttf"),
            str(_WIN_FONTS / "arialbd.ttf"),
        ),
        stretch_x=0.95,
    ),
    BannerFontSpec(
        name="News",
        candidates=(
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf",
            str(_WIN_FONTS / "timesbd.ttf"),
            str(_WIN_FONTS / "georgiab.ttf"),
        ),
        stretch_x=1.0,
    ),
    BannerFontSpec(
        name="Poster",
        candidates=(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            str(_WIN_FONTS / "impact.ttf"),
            str(_WIN_FONTS / "arialbd.ttf"),
        ),
        uppercase_only=True,
        stretch_x=0.84,
    ),
    BannerFontSpec(
        name="Script",
        candidates=(
            "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf",
            str(_WIN_FONTS / "georgiaz.ttf"),
            str(_WIN_FONTS / "timesbi.ttf"),
        ),
        stretch_x=1.06,
    ),
    BannerFontSpec(
        name="Gothic",
        candidates=(
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",
            str(_WIN_FONTS / "timesbi.ttf"),
            str(_WIN_FONTS / "georgiaz.ttf"),
        ),
        stretch_x=0.88,
    ),
    BannerFontSpec(
        name="Stencil",
        candidates=(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            str(_WIN_FONTS / "ariblk.ttf"),
            str(_WIN_FONTS / "arialbd.ttf"),
        ),
        uppercase_only=True,
        stencil_cuts=True,
        stretch_x=1.08,
    ),
    BannerFontSpec(
        name="Computer",
        candidates=(
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
            str(_WIN_FONTS / "consolab.ttf"),
            str(_WIN_FONTS / "courbd.ttf"),
        ),
        uppercase_only=True,
        stretch_x=1.0,
    ),
]

FONT_BY_NAME: Dict[str, BannerFontSpec] = {f.name: f for f in BANNER_FONTS}

# 20 Classic BannerMania Geometric Warp Shapes
BANNER_SHAPES: List[str] = [
    "Straight",
    "Arch Up",
    "Arch Down",
    "Dome",
    "Bridge",
    "Pennant Right",
    "Pennant Left",
    "Wedge Up",
    "Wedge Down",
    "Wave",
    "Double Wave",
    "Flag",
    "Bulge (Convex)",
    "Pinch (Concave)",
    "Slant Up",
    "Slant Down",
    "Ribbon Scroll",
    "Roof (Chevron)",
    "Valley (V-Dip)",
    "Perspective",
]

# 16 Classic BannerMania Special Effects
BANNER_EFFECTS: List[str] = [
    "3D Extrude Right",
    "3D Extrude Left",
    "3D Deep Block",
    "Solid",
    "Outline",
    "Double Outline",
    "Drop Shadow",
    "Long Shadow",
    "Accordion Echo",
    "Venetian Blinds",
    "Horizontal Stripes",
    "Diagonal Stripes",
    "Checkerboard Fill",
    "Polka Dots",
    "Sunset Gradient",
    "Mirror Reflection",
]

LENGTH_MODES: Dict[str, float] = {
    "Compact (0.75x)": 0.75,
    "Normal (1.0x)": 1.0,
    "Wide (1.35x)": 1.35,
    "Mega Banner (1.75x)": 1.75,
}


@dataclass(frozen=True)
class ColorScheme:
    name: str
    face: str
    effect: str
    outline: str
    background: str
    face_alt: str = "#FFFFFF"


COLOR_SCHEMES: List[ColorScheme] = [
    ColorScheme("BannerMania Classic", "#FFDD00", "#DD1122", "#111166", "#FFFFFF", "#FF6600"),
    ColorScheme("EGA Neon Arcade", "#55FFFF", "#FF55FF", "#0000AA", "#101022", "#FFFF55"),
    ColorScheme("Fire & Gold", "#FFCC00", "#CC1100", "#330000", "#FFFDF5", "#FF4400"),
    ColorScheme("Ocean Wave", "#00CCFF", "#0033AA", "#001144", "#F4FBFF", "#00FFAA"),
    ColorScheme("Patriotic USA", "#DD1122", "#1133AA", "#000044", "#FFFFFF", "#FFFFFF"),
    ColorScheme("Electric Lime", "#55FF33", "#007722", "#002200", "#F8FFF4", "#CCFF00"),
    ColorScheme("Royal Purple", "#CC66FF", "#440088", "#1A0033", "#FCF7FF", "#FFCC33"),
    ColorScheme("Sunset Miami", "#FF66AA", "#33CCFF", "#220044", "#FFF8FC", "#FFCC33"),
    ColorScheme("Retro Comic", "#FF3333", "#FFCC00", "#000000", "#FFFFFF", "#3399FF"),
    ColorScheme("Blueprint Tech", "#FFFFFF", "#55CCFF", "#003366", "#004488", "#99EEFF"),
    ColorScheme("Classic B&W Bold", "#111111", "#888888", "#000000", "#FFFFFF", "#CCCCCC"),
    ColorScheme("Outline B&W Print", "#FFFFFF", "#222222", "#000000", "#FFFFFF", "#DDDDDD"),
]

SCHEME_BY_NAME: Dict[str, ColorScheme] = {c.name: c for c in COLOR_SCHEMES}


@lru_cache(maxsize=32)
def resolve_font_path(font_name: str) -> str | None:
    spec = FONT_BY_NAME.get(font_name, BANNER_FONTS[0])
    for candidate in spec.candidates:
        if Path(candidate).exists():
            return candidate
    if sys.platform == "win32":
        for fallback in ("arialbd.ttf", "arial.ttf", "timesbd.ttf", "consolab.ttf"):
            p = _WIN_FONTS / fallback
            if p.exists():
                return str(p)
        return None
    try:
        out = subprocess.check_output(
            ["fc-match", "-f", "%{file}", "DejaVu Sans:bold"],
            text=True,
            timeout=2,
        ).strip()
        if out and Path(out).exists():
            return out
    except Exception:
        pass
    return None


@lru_cache(maxsize=128)
def load_pil_font(font_name: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = resolve_font_path(font_name)
    if path:
        try:
            return ImageFont.truetype(path, max(10, int(size)))
        except Exception:
            pass
    return ImageFont.load_default()
