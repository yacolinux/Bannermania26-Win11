"""BannerMania-Linux rendering engine: 20 geometric mesh warps, 16 special effects, pattern fills, and EGA colors."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Tuple

from PIL import Image, ImageChops, ImageColor, ImageDraw

from .presets import FONT_BY_NAME, LENGTH_MODES, load_pil_font


@dataclass
class BannerDesign:
    line1: str = "BANNERMANIA!"
    line2: str = ""
    font_name: str = "Broadway"
    shape: str = "Arch Up"
    effect: str = "3D Extrude Right"
    length_mode: str = "Normal (1.0x)"
    face_color: str = "#FFDD00"
    face_alt_color: str = "#FF6600"
    effect_color: str = "#DD1122"
    outline_color: str = "#111166"
    bg_color: str = "#FFFFFF"
    tractor_holes: bool = True
    dot_matrix: bool = False
    show_page_breaks: bool = False
    paper_size: str = "Letter"


def _rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    try:
        r, g, b = ImageColor.getrgb(hex_color)
    except Exception:
        r, g, b = (0, 0, 0)
    return (r, g, b, alpha)


def _shape_envelope(shape: str, u: float) -> Tuple[float, float]:
    """Return normalized (top_y, bot_y) in [0.04, 0.96] for horizontal position u in [0, 1]."""
    if shape == "Straight":
        return (0.12, 0.88)
    if shape == "Arch Up":
        arc = math.sin(math.pi * u) * 0.28
        return (0.36 - arc, 0.92 - arc)
    if shape == "Arch Down":
        arc = math.sin(math.pi * u) * 0.28
        return (0.08 + arc, 0.64 + arc)
    if shape == "Dome":
        arc = math.sin(math.pi * u) * 0.32
        return (0.40 - arc, 0.90)
    if shape == "Bridge":
        arc = math.sin(math.pi * u) * 0.32
        return (0.10, 0.60 + arc)
    if shape == "Pennant Right":
        shrink = 0.32 * u
        return (0.08 + shrink, 0.92 - shrink)
    if shape == "Pennant Left":
        shrink = 0.32 * (1.0 - u)
        return (0.08 + shrink, 0.92 - shrink)
    if shape == "Wedge Up":
        return (0.45 - 0.37 * u, 0.92)
    if shape == "Wedge Down":
        return (0.08 + 0.37 * u, 0.92)
    if shape == "Wave":
        w = math.sin(2.0 * math.pi * u) * 0.16
        return (0.24 - w, 0.76 - w)
    if shape == "Double Wave":
        w = math.sin(4.0 * math.pi * u) * 0.14
        return (0.24 - w, 0.76 - w)
    if shape == "Flag":
        w = math.sin(2.5 * math.pi * u) * 0.14
        return (0.22 - w, 0.78 - w)
    if shape == "Bulge (Convex)":
        b = math.sin(math.pi * u) * 0.22
        return (0.28 - b, 0.72 + b)
    if shape == "Pinch (Concave)":
        p = math.sin(math.pi * u) * 0.20
        return (0.08 + p, 0.92 - p)
    if shape == "Slant Up":
        s = 0.26 * (1.0 - u)
        return (0.08 + s, 0.66 + s)
    if shape == "Slant Down":
        s = 0.26 * u
        return (0.08 + s, 0.66 + s)
    if shape == "Ribbon Scroll":
        w = math.sin(2.0 * math.pi * u) * 0.14
        taper = 0.08 * abs(2.0 * u - 1.0)
        return (0.22 - w + taper, 0.78 - w - taper)
    if shape == "Roof (Chevron)":
        peak = (1.0 - abs(2.0 * u - 1.0)) * 0.28
        return (0.36 - peak, 0.92 - peak * 0.5)
    if shape == "Valley (V-Dip)":
        dip = (1.0 - abs(2.0 * u - 1.0)) * 0.28
        return (0.08 + dip * 0.5, 0.64 + dip)
    if shape == "Perspective":
        # Dramatic receding right-hand billboard perspective
        top = 0.06 + 0.24 * u
        bot = 0.94 - 0.14 * u
        return (top, bot)
    return (0.12, 0.88)


def _build_pattern_fill(
    size: Tuple[int, int],
    effect: str,
    c1: Tuple[int, int, int, int],
    c2: Tuple[int, int, int, int],
) -> Image.Image:
    w, h = size
    pat = Image.new("RGBA", (w, h), c1)
    d = ImageDraw.Draw(pat)

    if effect == "Horizontal Stripes":
        stripe = max(8, h // 14)
        for y in range(0, h, stripe * 2):
            d.rectangle([0, y, w, y + stripe - 1], fill=c2)
    elif effect == "Diagonal Stripes":
        stripe = max(14, h // 10)
        for x in range(-h, w + h, stripe * 2):
            d.polygon([(x, 0), (x + stripe, 0), (x + stripe - h, h), (x - h, h)], fill=c2)
    elif effect == "Checkerboard Fill":
        cell = max(12, h // 12)
        for y in range(0, h, cell):
            row = y // cell
            for x in range(0, w, cell):
                if ((x // cell) + row) % 2 == 1:
                    d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=c2)
    elif effect == "Polka Dots":
        step = max(18, h // 9)
        r = max(4, step // 3)
        for row, y in enumerate(range(step // 2, h + step, step)):
            off = (step // 2) if row % 2 else 0
            for x in range(off, w + step, step):
                d.ellipse([x - r, y - r, x + r, y + r], fill=c2)
    elif effect == "Sunset Gradient":
        for y in range(h):
            t = y / max(1, h - 1)
            r = int(c1[0] * (1 - t) + c2[0] * t)
            g = int(c1[1] * (1 - t) + c2[1] * t)
            b = int(c1[2] * (1 - t) + c2[2] * t)
            d.line([(0, y), (w, y)], fill=(r, g, b, 255))
    return pat


def _render_text_layer(design: BannerDesign, base_h: int) -> Image.Image:
    """Render 1 or 2 lines of text with the chosen BannerMania Special Effect onto a tight RGBA canvas."""
    spec = FONT_BY_NAME.get(design.font_name)
    raw_lines = [design.line1.strip() or "BANNERMANIA!"]
    if design.line2.strip():
        raw_lines.append(design.line2.strip())
    if spec and spec.uppercase_only:
        raw_lines = [ln.upper() for ln in raw_lines]

    n_lines = len(raw_lines)
    font_px = int(base_h * (0.72 if n_lines == 1 else 0.38))
    font = load_pil_font(design.font_name, font_px)

    dummy = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dummy)
    bboxes = [dd.textbbox((0, 0), ln, font=font) for ln in raw_lines]
    line_ws = [max(8, bb[2] - bb[0]) for bb in bboxes]
    line_hs = [max(8, bb[3] - bb[1]) for bb in bboxes]

    gap = int(font_px * 0.16) if n_lines > 1 else 0
    stroke = max(3, font_px // 20)
    eff = design.effect

    extra_x = max(24, int(font_px * 0.24))
    extra_y = max(24, int(font_px * 0.24))
    if eff == "3D Deep Block":
        extra_x = int(font_px * 0.42)
        extra_y = int(font_px * 0.34)
    elif eff == "Long Shadow":
        extra_x = int(font_px * 0.45)
        extra_y = int(font_px * 0.36)
    elif eff == "Accordion Echo":
        extra_x = int(font_px * 0.48)
        extra_y = int(font_px * 0.24)
    elif eff == "Mirror Reflection":
        extra_y = int(font_px * 0.55)

    text_w = max(line_ws)
    text_h = sum(line_hs) + gap
    cw = text_w + extra_x * 2 + stroke * 4
    ch = text_h + extra_y * 2 + stroke * 4

    # Build pure alpha masks for face and outline
    face_mask = Image.new("L", (cw, ch), 0)
    out_mask = Image.new("L", (cw, ch), 0)
    fm_draw = ImageDraw.Draw(face_mask)
    om_draw = ImageDraw.Draw(out_mask)

    cur_y = extra_y + stroke * 2
    for ln, bb, lw, lh in zip(raw_lines, bboxes, line_ws, line_hs):
        ox = extra_x + stroke * 2 + (text_w - lw) // 2 - bb[0]
        oy = cur_y - bb[1]
        fm_draw.text((ox, oy), ln, font=font, fill=255)
        om_draw.text((ox, oy), ln, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
        cur_y += lh + gap

    # Stencil cut for Stencil font
    if spec and spec.stencil_cuts:
        cut_h = max(3, font_px // 22)
        cy = ch // 2
        fm_draw.rectangle([0, cy - cut_h, cw, cy + cut_h], fill=0)

    face_rgba = _rgba(design.face_color)
    alt_rgba = _rgba(design.face_alt_color)
    eff_rgba = _rgba(design.effect_color)
    out_rgba = _rgba(design.outline_color)

    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    # --- Back / 3D / Shadow / Echo Layers ---
    if eff in ("3D Extrude Right", "3D Extrude Left", "3D Deep Block"):
        depth = int(font_px * (0.28 if eff == "3D Deep Block" else 0.16))
        dir_x = -1 if eff == "3D Extrude Left" else 1
        step_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        eff_solid = Image.new("RGBA", (cw, ch), eff_rgba)
        out_solid = Image.new("RGBA", (cw, ch), out_rgba)
        for i in range(depth, 0, -2):
            dx = dir_x * i
            dy = int(i * 0.72)
            shifted_out = ImageChops.offset(out_mask, dx, dy)
            shifted_face = ImageChops.offset(face_mask, dx, dy)
            # Clear wraparound edges
            if dx > 0:
                shifted_out.paste(0, (0, 0, dx, ch))
                shifted_face.paste(0, (0, 0, dx, ch))
            elif dx < 0:
                shifted_out.paste(0, (cw + dx, 0, cw, ch))
                shifted_face.paste(0, (cw + dx, 0, cw, ch))
            if dy > 0:
                shifted_out.paste(0, (0, 0, cw, dy))
                shifted_face.paste(0, (0, 0, cw, dy))
            step_layer.paste(out_solid, (0, 0), shifted_out)
            step_layer.paste(eff_solid, (0, 0), shifted_face)
        canvas = Image.alpha_composite(canvas, step_layer)

    elif eff in ("Drop Shadow", "Long Shadow"):
        depth = int(font_px * (0.30 if eff == "Long Shadow" else 0.10))
        sh_solid = Image.new("RGBA", (cw, ch), eff_rgba)
        steps = range(depth, 0, -3) if eff == "Long Shadow" else [depth]
        for i in steps:
            dx, dy = i, int(i * 0.75)
            sm = ImageChops.offset(out_mask, dx, dy)
            sm.paste(0, (0, 0, dx, ch))
            sm.paste(0, (0, 0, cw, dy))
            canvas.paste(sh_solid, (0, 0), sm)

    elif eff == "Accordion Echo":
        for k in range(4, 0, -1):
            dx = k * max(10, font_px // 11)
            dy = -k * max(4, font_px // 28)
            sm = ImageChops.offset(out_mask, dx, dy)
            sm.paste(0, (0, 0, dx, ch))
            if dy < 0:
                sm.paste(0, (0, ch + dy, cw, ch))
            col = eff_rgba if k % 2 == 1 else alt_rgba
            echo_layer = Image.new("RGBA", (cw, ch), (col[0], col[1], col[2], 190))
            canvas.paste(echo_layer, (0, 0), sm)

    elif eff == "Mirror Reflection":
        # Add flipped subtle reflection below main letters
        refl = Image.new("RGBA", (cw, ch), (eff_rgba[0], eff_rgba[1], eff_rgba[2], 125))
        flipped = face_mask.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        # Position flipped reflection below text baseline
        shift_y = int(text_h * 0.48)
        rm = ImageChops.offset(flipped, 0, shift_y)
        rm.paste(0, (0, 0, cw, min(ch, shift_y)))
        canvas.paste(refl, (0, 0), rm)

    # --- Front Outline & Face Layers ---
    if eff == "Outline":
        ring = ImageChops.subtract(out_mask, face_mask)
        canvas.paste(Image.new("RGBA", (cw, ch), out_rgba), (0, 0), ring)
    elif eff == "Double Outline":
        outer2 = Image.new("L", (cw, ch), 0)
        o2d = ImageDraw.Draw(outer2)
        cur_y = extra_y + stroke * 2
        for ln, bb, lw, lh in zip(raw_lines, bboxes, line_ws, line_hs):
            ox = extra_x + stroke * 2 + (text_w - lw) // 2 - bb[0]
            oy = cur_y - bb[1]
            o2d.text((ox, oy), ln, font=font, fill=255, stroke_width=stroke * 3, stroke_fill=255)
            cur_y += lh + gap
        ring_outer = ImageChops.subtract(outer2, out_mask)
        canvas.paste(Image.new("RGBA", (cw, ch), eff_rgba), (0, 0), ring_outer)
        canvas.paste(Image.new("RGBA", (cw, ch), out_rgba), (0, 0), out_mask)
        canvas.paste(Image.new("RGBA", (cw, ch), face_rgba), (0, 0), face_mask)
    else:
        # Standard outline + face (solid or pattern fill)
        canvas.paste(Image.new("RGBA", (cw, ch), out_rgba), (0, 0), out_mask)
        if eff in ("Horizontal Stripes", "Diagonal Stripes", "Checkerboard Fill", "Polka Dots", "Sunset Gradient"):
            fill_img = _build_pattern_fill((cw, ch), eff, face_rgba, alt_rgba)
        else:
            fill_img = Image.new("RGBA", (cw, ch), face_rgba)
        if eff == "Venetian Blinds":
            # Cut crisp horizontal transparent stripes through face
            vb_mask = face_mask.copy()
            vbd = ImageDraw.Draw(vb_mask)
            bar = max(6, font_px // 18)
            for y in range(0, ch, bar * 2):
                vbd.rectangle([0, y, cw, y + max(2, bar // 2)], fill=0)
            canvas.paste(fill_img, (0, 0), vb_mask)
        else:
            canvas.paste(fill_img, (0, 0), face_mask)

    # Crop tightly around non-transparent pixels
    bbox = canvas.getbbox()
    if bbox:
        pad = max(6, stroke)
        canvas = canvas.crop(
            (
                max(0, bbox[0] - pad),
                max(0, bbox[1] - pad),
                min(cw, bbox[2] + pad),
                min(ch, bbox[3] + pad),
            )
        )

    # Apply font stretch & banner length multiplier
    stretch = (spec.stretch_x if spec else 1.0) * LENGTH_MODES.get(design.length_mode, 1.0)
    if abs(stretch - 1.0) > 0.02:
        new_w = max(16, int(round(canvas.width * stretch)))
        canvas = canvas.resize((new_w, canvas.height), Image.Resampling.BICUBIC)

    return canvas


def _warp_banner_artwork(src: Image.Image, shape: str, out_h: int) -> Image.Image:
    """Warp RGBA banner artwork smoothly into any of the 20 BannerMania geometric shapes using Pillow MESH."""
    sw, sh = src.size
    out_w = sw
    if shape == "Straight":
        # Fit neatly inside [0.12..0.88] of out_h
        target_h = max(16, int(out_h * 0.76))
        scale = target_h / max(1, sh)
        nw = max(16, int(round(sw * scale)))
        resized = src.resize((nw, target_h), Image.Resampling.BICUBIC)
        out = Image.new("RGBA", (nw, out_h), (0, 0, 0, 0))
        out.paste(resized, (0, (out_h - target_h) // 2), resized)
        return out

    # Scale source width proportionally to target banner height
    scale = (out_h * 0.72) / max(1, sh)
    out_w = max(32, int(round(sw * scale)))
    src_scaled = src.resize((out_w, max(16, int(round(sh * scale)))), Image.Resampling.BICUBIC)
    sw, sh = src_scaled.size

    strips = 72
    mesh = []
    for i in range(strips):
        dx0 = int(round(i * out_w / strips))
        dx1 = int(round((i + 1) * out_w / strips))
        if dx1 <= dx0:
            continue
        u0 = i / strips
        u1 = (i + 1) / strips
        t0, b0 = _shape_envelope(shape, u0)
        t1, b1 = _shape_envelope(shape, u1)

        ty0, by0 = t0 * out_h, b0 * out_h
        ty1, by1 = t1 * out_h, b1 * out_h
        span0 = max(4.0, by0 - ty0)
        span1 = max(4.0, by1 - ty1)

        # Inverse map destination y=0 and y=out_h back to source y coordinates
        sy0_top = (0.0 - ty0) / span0 * sh
        sy0_bot = (out_h - ty0) / span0 * sh
        sy1_top = (0.0 - ty1) / span1 * sh
        sy1_bot = (out_h - ty1) / span1 * sh

        sx0 = u0 * sw
        sx1 = u1 * sw
        # Quad order in Pillow MESH: NW, SW, SE, NE
        mesh.append(((dx0, 0, dx1, out_h), (sx0, sy0_top, sx0, sy0_bot, sx1, sy1_bot, sx1, sy1_top)))

    return src_scaled.transform((out_w, out_h), Image.Transform.MESH, mesh, resample=Image.Resampling.BICUBIC)


def _apply_dot_matrix(img: Image.Image) -> Image.Image:
    rgb = img.convert("RGB")
    w, h = rgb.size
    overlay = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(overlay)
    for y in range(2, h, 3):
        d.line([(0, y), (w, y)], fill=1, width=1)
    brightened = rgb.point(lambda p: min(255, int(p * 0.88 + 32)))
    return Image.composite(brightened, rgb, overlay.point(lambda p: 255 if p else 0))


def render_bannermania(design: BannerDesign, height_px: int = 800, include_guides: bool = False) -> Image.Image:
    """Render a complete BannerMania panoramic image (RGB) ready for preview, PNG, or tiled PDF."""
    h = max(320, int(height_px))
    tractor_band = int(h * 0.08) if design.tractor_holes else 0
    art_h = h - tractor_band * 2

    raw_art = _render_text_layer(design, base_h=art_h)
    warped = _warp_banner_artwork(raw_art, design.shape, out_h=art_h)

    side_pad = max(48, int(h * 0.14))
    total_w = max(int(h * 1.8), warped.width + side_pad * 2)

    bg_rgb = _rgba(design.bg_color)[:3]
    out = Image.new("RGB", (total_w, h), bg_rgb)
    out.paste(warped, ((total_w - warped.width) // 2, tractor_band), warped)

    d = ImageDraw.Draw(out)

    # Classic continuous-feed fanfold tractor holes
    if design.tractor_holes:
        hole_r = max(6, tractor_band // 4)
        hole_step = max(34, int(tractor_band * 1.4))
        d.line([(0, tractor_band), (total_w, tractor_band)], fill=(175, 175, 175), width=2)
        d.line([(0, h - tractor_band), (total_w, h - tractor_band)], fill=(175, 175, 175), width=2)
        for x in range(hole_step // 2, total_w, hole_step):
            cy_t = tractor_band // 2
            cy_b = h - tractor_band // 2
            d.ellipse([x - hole_r, cy_t - hole_r, x + hole_r, cy_t + hole_r], fill=(225, 225, 225), outline=(100, 100, 100), width=2)
            d.ellipse([x - hole_r, cy_b - hole_r, x + hole_r, cy_b + hole_r], fill=(225, 225, 225), outline=(100, 100, 100), width=2)

    if design.dot_matrix:
        out = _apply_dot_matrix(out)
        d = ImageDraw.Draw(out)

    # Optional BannerMania page-break dashed lines in preview!
    if include_guides and design.show_page_breaks:
        # Landscape Letter (11 x 8.5 -> aspect 1.294) or A4 (1.414)
        aspect = 1.414 if design.paper_size == "A4" else (11.0 / 8.5)
        page_w = max(120, int(round(h * aspect)))
        page_idx = 1
        x = page_w
        while x < total_w:
            for y in range(0, h, 24):
                d.line([(x, y), (x, min(h, y + 12))], fill=(220, 40, 40), width=2)
            page_idx += 1
            x += page_w

    return out
