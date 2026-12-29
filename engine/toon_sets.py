#!/usr/bin/env python3
"""
toon_sets.py — Procedural clean-cel recurring SETS (same layout, different time of day).

The reference revisits the SAME few rooms (day -> sunset -> night) from the same camera angle,
so the home feels real and lighting carries the emotion. Sets are drawn in stage coordinates
(1080x1920) and cached at 2x for crisp camera push-ins.

Usage:
    bg = render_set("room", tod="sunset", closet_open=False)   # cairo ImageSurface (2x)
    fg = render_foreground("room", tod="sunset")                 # PIL RGBA blurred foreground props
"""
from __future__ import annotations

import math
import random
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageFilter

from toon_rig import INK, cairo, ellipse, fill_ink, fill_only, hexc, line, mix, stroke

W, H = 1080, 1920
SS = 2  # supersample for cache

PALETTES: Dict[str, Dict[str, Tuple[float, float, float]]] = {
    "day": dict(
        wall=hexc("#F6EACB"), wall2=hexc("#EEDDB6"), ceil=hexc("#EAD3A3"), wood=hexc("#C38D57"), wood_d=hexc("#94622F"),
        floor=hexc("#DCD68D"), floor2=hexc("#CFC97C"), fline=hexc("#4F8E3D"), sky0=hexc("#7EC2EE"), sky1=hexc("#D9F0FB"),
        house=hexc("#FBF7EE"), roof=hexc("#C8634B"), roof2=hexc("#7F93B5"), tree=hexc("#7BC35A"), paper=hexc("#FBF5E4"),
        shelf_in=hexc("#A9743F"), closet_in=hexc("#6B4A2E"), ink=INK, glow=hexc("#FFF6DA"), pole=hexc("#8B7A6A"),
    ),
    "sunset": dict(
        wall=hexc("#F7DFB2"), wall2=hexc("#F0CF9C"), ceil=hexc("#E4BE88"), wood=hexc("#B97A40"), wood_d=hexc("#8A532A"),
        floor=hexc("#DECB7C"), floor2=hexc("#D3BC6A"), fline=hexc("#5E8434"), sky0=hexc("#EE8A5A"), sky1=hexc("#FCDB93"),
        house=hexc("#F6DDB8"), roof=hexc("#A9513D"), roof2=hexc("#8E6E7F"), tree=hexc("#8E9A44"), paper=hexc("#F8E1B8"),
        shelf_in=hexc("#9A6234"), closet_in=hexc("#5E3B22"), ink=INK, glow=hexc("#FFD08A"), pole=hexc("#6E5A4E"),
    ),
    "night": dict(
        wall=hexc("#8789C2"), wall2=hexc("#7A7CB6"), ceil=hexc("#6C6DA4"), wood=hexc("#6F5D7E"), wood_d=hexc("#4E4262"),
        floor=hexc("#7A8868"), floor2=hexc("#6E7C5E"), fline=hexc("#3A5232"), sky0=hexc("#1B285A"), sky1=hexc("#3C4F8E"),
        house=hexc("#525C8E"), roof=hexc("#3D3F6E"), roof2=hexc("#3A3A62"), tree=hexc("#3E5A55"), paper=hexc("#A7A9D2"),
        shelf_in=hexc("#4E4466"), closet_in=hexc("#2A2442"), ink=hexc("#1E1A2A"), glow=hexc("#FFE6A6"), pole=hexc("#3F3A55"),
    ),
}

BOOK_COLS = ["#E8475E", "#F29A3A", "#F6D33C", "#5CB85C", "#3C8FD8", "#8A5BD6", "#E86FA8", "#41B7B0", "#F16A4B"]


def _book_col(c: str, tod: str):
    col = hexc(c)
    if tod == "night":
        return mix(col, hexc("#4A4C86"), 0.55)
    if tod == "sunset":
        return mix(col, hexc("#F0A050"), 0.18)
    return col


def _vgrad(ctx, x, y, w, h, c0, c1):
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgb(0, *c0)
    g.add_color_stop_rgb(1, *c1)
    ctx.rectangle(x, y, w, h)
    ctx.set_source(g)
    ctx.fill()


# ---------------------------------------------------------------------------
# room pieces
# ---------------------------------------------------------------------------
def _window_view(ctx, p, tod, x0, y0, x1, y1):
    ctx.save()
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.clip()
    _vgrad(ctx, x0, y0, x1 - x0, y1 - y0, p["sky0"], p["sky1"])
    if tod == "night":
        ellipse(ctx, x0 + (x1 - x0) * 0.72, y0 + 95, 42, 42)
        fill_only(ctx, hexc("#FFF6D8"))
        g = cairo.RadialGradient(x0 + (x1 - x0) * 0.72, y0 + 95, 40, x0 + (x1 - x0) * 0.72, y0 + 95, 150)
        g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.35)
        g.add_color_stop_rgba(1, 1, 0.97, 0.85, 0.0)
        ctx.set_source(g)
        ctx.paint()
        rnd = random.Random(4)
        for _ in range(16):
            sx, sy = rnd.uniform(x0, x1), rnd.uniform(y0, y0 + 240)
            ellipse(ctx, sx, sy, 2.2, 2.2)
            fill_only(ctx, (1, 1, 0.9), 0.8)
    else:
        for cx, cy, s in ((x0 + 120, y0 + 110, 1.0), (x0 + 360, y0 + 70, 0.7)):
            for dx, dy, r in ((-40, 8, 34), (0, -10, 44), (44, 6, 34), (10, 18, 36)):
                ellipse(ctx, cx + dx * s, cy + dy * s, r * s, r * s * 0.8)
                fill_only(ctx, (1, 1, 1), 0.9 if tod == "day" else 0.55)
    # distant houses
    base = y1 - 30
    for i, (hx, hw, hh, roof) in enumerate(((x0 - 20, 190, 150, "roof"), (x0 + 170, 170, 120, "roof2"), (x0 + 330, 200, 160, "roof"))):
        ctx.rectangle(hx, base - hh, hw, hh + 40)
        fill_ink(ctx, p["house"], lw=3.0, ink=p["ink"])
        ctx.move_to(hx - 16, base - hh)
        ctx.line_to(hx + hw / 2, base - hh - 62)
        ctx.line_to(hx + hw + 16, base - hh)
        ctx.close_path()
        fill_ink(ctx, p[roof], lw=3.0, ink=p["ink"])
        for wx in (hx + 30, hx + hw - 70):
            ctx.rectangle(wx, base - hh + 34, 40, 34)
            lit = tod == "night" and (i + int(wx)) % 2 == 0
            fill_ink(ctx, hexc("#F6D77A") if lit else mix(p["sky1"], (1, 1, 1), 0.3), lw=2.4, ink=p["ink"])
    # tree + utility pole + wires
    for dx, dy, r in ((0, 0, 46), (-34, 26, 36), (34, 24, 38)):
        ellipse(ctx, x0 + 60 + dx, base - 110 + dy, r, r)
        fill_ink(ctx, p["tree"], lw=2.6, ink=p["ink"])
    px = x0 + (x1 - x0) * 0.82
    ctx.rectangle(px - 9, y0 + 30, 18, y1 - y0)
    fill_ink(ctx, p["pole"], lw=2.6, ink=p["ink"])
    for yy in (y0 + 70, y0 + 100):
        ctx.rectangle(px - 40, yy, 80, 8)
        fill_ink(ctx, p["pole"], lw=2.0, ink=p["ink"])
    for k in range(2):
        ctx.move_to(x0, y0 + 60 + k * 26)
        ctx.curve_to(x0 + 150, y0 + 100 + k * 26, px - 150, y0 + 100 + k * 26, px, y0 + 74 + k * 26)
        stroke(ctx, lw=2.0, col=p["ink"], alpha=0.8)
    ctx.restore()


def draw_room(ctx, tod: str = "day", closet_open: bool = False):
    p = PALETTES[tod]
    ink = p["ink"]
    # wall + ceiling
    _vgrad(ctx, 0, 0, W, 1090, mix(p["wall"], p["wall2"], 0.0), p["wall2"])
    ctx.rectangle(0, 0, W, 120)
    fill_only(ctx, p["ceil"])
    ellipse(ctx, 540, 82, 120, 16)
    fill_ink(ctx, mix(p["ceil"], (1, 1, 1), 0.55), lw=3.0, ink=ink)
    # nageshi beam + pillars
    ctx.rectangle(-10, 120, W + 20, 34)
    fill_ink(ctx, p["wood"], lw=3.0, ink=ink)
    for x in (-6, W - 42):
        ctx.rectangle(x, 120, 48, 980)
        fill_ink(ctx, p["wood"], lw=3.0, ink=ink)
    # window + green rolled curtain
    wx0, wy0, wx1, wy1 = 330, 300, 790, 820
    ctx.rectangle(wx0 - 22, wy0 - 22, (wx1 - wx0) + 44, (wy1 - wy0) + 44)
    fill_ink(ctx, p["wood"], lw=3.4, ink=ink)
    _window_view(ctx, p, tod, wx0, wy0, wx1, wy1)
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0)
    stroke(ctx, lw=3.4, col=ink)
    for x in ((wx0 + wx1) / 2 - 6,):
        ctx.rectangle(x, wy0, 12, wy1 - wy0)
        fill_ink(ctx, p["wood"], lw=2.6, ink=ink)
    ctx.rectangle(wx0, wy0 + 150, wx1 - wx0, 10)
    fill_ink(ctx, p["wood"], lw=2.4, ink=ink)
    # windowsill
    ctx.rectangle(wx0 - 34, wy1 + 18, (wx1 - wx0) + 68, 20)
    fill_ink(ctx, p["wood_d"], lw=3.0, ink=ink)
    # curtain bundle (homage to the reference's green rolled curtain)
    ctx.move_to(256, 270)
    ctx.curve_to(236, 420, 236, 640, 262, 780)
    ctx.curve_to(290, 800, 330, 800, 350, 780)
    ctx.curve_to(368, 640, 368, 420, 350, 270)
    ctx.close_path()
    cur = hexc("#5DBE4E") if tod != "night" else hexc("#3F6E55")
    if tod == "sunset":
        cur = hexc("#7DB044")
    fill_ink(ctx, cur, lw=3.2, ink=ink)
    for k in range(5):
        ctx.move_to(270 + k * 18, 290)
        ctx.curve_to(262 + k * 18, 480, 262 + k * 18, 620, 276 + k * 18, 770)
        stroke(ctx, lw=1.6, col=mix(cur, (0, 0, 0), 0.25))
    ctx.rectangle(240, 258, 128, 18)
    fill_ink(ctx, p["wood_d"], lw=2.4, ink=ink)
    # wall clock
    ellipse(ctx, 560, 228, 40, 40)
    fill_ink(ctx, mix(p["wall"], (1, 1, 1), 0.6), lw=3.4, ink=ink)
    line(ctx, 560, 228, 560, 202, lw=3.0, col=ink)
    line(ctx, 560, 228, 578, 236, lw=3.0, col=ink)
    # calendar
    ctx.rectangle(110, 300, 110, 140)
    fill_ink(ctx, mix(p["paper"], (1, 1, 1), 0.3), lw=3.0, ink=ink)
    ctx.rectangle(110, 300, 110, 34)
    fill_ink(ctx, mix(hexc("#E8475E"), p["wall"], 0.35 if tod == "night" else 0.0), lw=3.0, ink=ink)
    for r in range(4):
        for c in range(4):
            ctx.rectangle(122 + c * 24, 346 + r * 22, 14, 12)
            fill_only(ctx, ink, 0.25)
    # bookshelf
    bx0, by0, bx1, by1 = 50, 480, 300, 1085
    ctx.rectangle(bx0, by0, bx1 - bx0, by1 - by0)
    fill_ink(ctx, p["wood"], lw=3.4, ink=ink)
    rnd = random.Random(11)
    shelves = [by0 + 24 + i * 140 for i in range(4)]
    for sy in shelves:
        ctx.rectangle(bx0 + 14, sy, bx1 - bx0 - 28, 118)
        fill_only(ctx, p["shelf_in"])
        x = bx0 + 18
        while x < bx1 - 34:
            bw = rnd.randint(16, 26)
            bh = rnd.randint(84, 112)
            ctx.rectangle(x, sy + 118 - bh, bw, bh)
            fill_ink(ctx, _book_col(rnd.choice(BOOK_COLS), tod), lw=2.2, ink=ink)
            x += bw + 2
        ctx.rectangle(bx0 + 8, sy + 118, bx1 - bx0 - 16, 14)
        fill_ink(ctx, p["wood_d"], lw=2.4, ink=ink)
    # toys on top: robot + ball
    ctx.rectangle(90, 430, 44, 50)
    fill_ink(ctx, mix(hexc("#B0B8C4"), p["wall"], 0.3 if tod == "night" else 0), lw=2.6, ink=ink)
    ctx.rectangle(98, 404, 28, 26)
    fill_ink(ctx, mix(hexc("#B0B8C4"), p["wall"], 0.3 if tod == "night" else 0), lw=2.6, ink=ink)
    ellipse(ctx, 220, 456, 24, 24)
    fill_ink(ctx, _book_col("#F29A3A", tod), lw=2.6, ink=ink)
    # closet (oshiire) with fusuma
    cx0, cy0, cx1, cy1 = 830, 250, 1040, 1085
    ctx.rectangle(cx0 - 12, cy0 - 12, cx1 - cx0 + 24, cy1 - cy0 + 12)
    fill_ink(ctx, p["wood"], lw=3.0, ink=ink)
    ctx.rectangle(cx0, cy0, cx1 - cx0, 110)
    fill_ink(ctx, p["paper"], lw=3.0, ink=ink)
    if not closet_open:
        for k in range(2):
            x = cx0 + k * (cx1 - cx0) / 2
            ctx.rectangle(x, cy0 + 120, (cx1 - cx0) / 2, cy1 - cy0 - 120)
            fill_ink(ctx, p["paper"], lw=3.0, ink=ink)
            ellipse(ctx, x + (28 if k == 1 else (cx1 - cx0) / 2 - 28), cy0 + 520, 10, 14)
            fill_ink(ctx, p["wood_d"], lw=2.2, ink=ink)
            # subtle fusuma pattern
            for yy in range(cy0 + 200, cy1 - 40, 120):
                ctx.move_to(x + 20, yy)
                ctx.curve_to(x + 40, yy - 18, x + 70, yy + 18, x + 90, yy)
                stroke(ctx, lw=1.6, col=mix(p["paper"], ink, 0.25))
    else:
        ctx.rectangle(cx0, cy0 + 120, cx1 - cx0, cy1 - cy0 - 120)
        fill_ink(ctx, p["closet_in"], lw=3.0, ink=ink)
        midy = 700
        ctx.rectangle(cx0, midy, cx1 - cx0, 24)
        fill_ink(ctx, p["wood"], lw=3.0, ink=ink)
        # Doraemon's futon on the upper shelf
        ctx.rectangle(cx0 + 8, midy - 46, cx1 - cx0 - 16, 46)
        fill_ink(ctx, mix(hexc("#F2EEE2"), p["wall"], 0.4 if tod == "night" else 0.1), lw=2.6, ink=ink)
        ellipse(ctx, cx0 + 60, midy - 58, 40, 18)
        fill_ink(ctx, mix(hexc("#FFFFFF"), p["wall"], 0.35 if tod == "night" else 0.05), lw=2.6, ink=ink)
        # boxes below
        for i, (bx, bw, bh) in enumerate(((cx0 + 14, 90, 110), (cx0 + 110, 80, 80))):
            ctx.rectangle(bx, cy1 - bh - 6, bw, bh)
            fill_ink(ctx, mix(hexc("#D9B27A"), p["wall"], 0.45 if tod == "night" else 0.0), lw=2.6, ink=ink)
        # slid-open door panels at the far right edge
        ctx.rectangle(cx1 - 6, cy0 + 120, 46, cy1 - cy0 - 120)
        fill_ink(ctx, p["paper"], lw=3.0, ink=ink)
    # baseboard
    ctx.rectangle(-10, 1072, W + 20, 20)
    fill_ink(ctx, p["wood_d"], lw=3.0, ink=ink)
    # tatami floor with perspective borders
    _vgrad(ctx, 0, 1090, W, H - 1090, p["floor"], p["floor2"])
    vp = (540, 520)
    for x_top in (300, 780):
        xb = vp[0] + (x_top - vp[0]) * (H - vp[1]) / (1090 - vp[1])
        ctx.move_to(x_top, 1090)
        ctx.line_to(xb, H)
        stroke(ctx, lw=9, col=p["fline"])
    for y in (1330, 1700):
        ctx.move_to(-10, y)
        ctx.line_to(W + 10, y)
        stroke(ctx, lw=9 + (y - 1090) / 120, col=p["fline"])
    # faint tatami weave
    for y in range(1100, H, 26):
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        stroke(ctx, lw=1.0, col=mix(p["floor"], p["fline"], 0.25), alpha=0.35)
    # light pools
    if tod == "sunset":
        ctx.move_to(wx0 - 10, 1092)
        ctx.line_to(wx1 + 10, 1092)
        ctx.line_to(wx1 + 260, 1700)
        ctx.line_to(wx0 + 120, 1700)
        ctx.close_path()
        g = cairo.LinearGradient(0, 1092, 0, 1700)
        g.add_color_stop_rgba(0, 1.0, 0.86, 0.55, 0.42)
        g.add_color_stop_rgba(1, 1.0, 0.86, 0.55, 0.0)
        ctx.set_source(g)
        ctx.fill()
    if tod == "night":
        ctx.move_to(wx0 + 20, 1092)
        ctx.line_to(wx1 - 20, 1092)
        ctx.line_to(wx1 + 160, 1600)
        ctx.line_to(wx0 + 80, 1600)
        ctx.close_path()
        g = cairo.LinearGradient(0, 1092, 0, 1600)
        g.add_color_stop_rgba(0, 0.78, 0.84, 1.0, 0.22)
        g.add_color_stop_rgba(1, 0.78, 0.84, 1.0, 0.0)
        ctx.set_source(g)
        ctx.fill()


SET_DRAWERS = {"room": draw_room}
_CUSTOM_FG: Dict[str, object] = {}
_CACHE: Dict[Tuple, object] = {}


def register_set(name: str, draw_fn, fg_fn=None):
    """Register a standalone procedural set drawer (and optional fg_fn(tod) -> PIL RGBA)."""
    SET_DRAWERS[name] = draw_fn
    if fg_fn is not None:
        _CUSTOM_FG[name] = fg_fn


def register_plate(name: str, paths_by_tod: Dict[str, str]):
    """Use a pre-painted 9:16 background plate (clean flat cel style ONLY) as a set.
    paths_by_tod: {"day": ".../street_day.png", "night": ".../street_night.png"}."""
    def _draw(ctx, tod: str = "day", **_):
        path = paths_by_tod.get(tod) or next(iter(paths_by_tod.values()))
        img = cairo.ImageSurface.create_from_png(path) if path.lower().endswith(".png") else None
        if img is None:
            raise ValueError("plates must be PNG")
        sx, sy = W / img.get_width(), H / img.get_height()
        s = max(sx, sy)
        ctx.save()
        ctx.translate((W - img.get_width() * s) / 2, (H - img.get_height() * s) / 2)
        ctx.scale(s, s)
        ctx.set_source_surface(img, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BEST)
        ctx.paint()
        ctx.restore()
    SET_DRAWERS[name] = _draw


def render_set(name: str = "room", tod: str = "day", **kw):
    key = (name, tod, tuple(sorted(kw.items())))
    if key in _CACHE:
        return _CACHE[key]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * SS, H * SS)
    ctx = cairo.Context(surf)
    ctx.scale(SS, SS)
    SET_DRAWERS[name](ctx, tod=tod, **kw)
    surf.flush()
    _CACHE[key] = surf
    return surf


def render_set_blurred(name: str, tod: str, blur: float, **kw):
    """Background depth-of-field: cached Gaussian-blurred copy of a set (blur in stage px)."""
    if blur <= 0.05:
        return render_set(name, tod, **kw)
    key = ("__blur", round(blur, 1), name, tod, tuple(sorted(kw.items())))
    if key in _CACHE:
        return _CACHE[key]
    import cv2
    src = render_set(name, tod, **kw)
    w2, h2 = src.get_width(), src.get_height()
    arr = np.frombuffer(src.get_data(), dtype=np.uint8).reshape(h2, src.get_stride() // 4, 4)[:, :w2].copy()
    arr = cv2.GaussianBlur(arr, (0, 0), blur * SS)
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, w2, h2)
    dst = np.frombuffer(out.get_data(), dtype=np.uint8).reshape(h2, out.get_stride() // 4, 4)
    dst[:, :w2] = arr
    out.mark_dirty()
    _CACHE[key] = out
    return out


def paint_set(ctx, surf):
    ctx.save()
    ctx.scale(1.0 / SS, 1.0 / SS)
    ctx.set_source_surface(surf, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint()
    ctx.restore()


# ---------------------------------------------------------------------------
# blurred foreground props (depth cue the reference uses at the bottom corners)
# ---------------------------------------------------------------------------
_FG: Dict[tuple, Image.Image] = {}


def render_foreground(tod: str = "day", set_name: str = "room") -> Image.Image:
    key = (tod, set_name)
    if key in _FG:
        return _FG[key]
    if set_name in _CUSTOM_FG:
        _FG[key] = _CUSTOM_FG[set_name](tod)
        return _FG[key]
    if set_name != "room":
        from toon_sets_extra import render_extra_foreground
        _FG[key] = render_extra_foreground(set_name, tod)
        return _FG[key]
    p = PALETTES[tod]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    leaf = hexc("#4E9E3A") if tod != "night" else hexc("#2F5A45")
    pot = hexc("#C4703E") if tod != "night" else hexc("#6A4A5A")
    # potted plant bottom-left
    ctx.rectangle(-30, 1800, 170, 160)
    fill_ink(ctx, pot, lw=4, ink=p["ink"])
    rnd = random.Random(3)
    for i in range(9):
        a = -math.pi / 2 + rnd.uniform(-1.1, 1.1)
        L = rnd.uniform(140, 230)
        x0, y0 = 55, 1800
        ellipse(ctx, x0 + math.cos(a) * L * 0.55, y0 + math.sin(a) * L * 0.55, L * 0.5, 34, rot=a)
        fill_ink(ctx, mix(leaf, (1, 1, 1), rnd.uniform(0, 0.15)), lw=4, ink=p["ink"])
    # stacked manga bottom-right
    for i, c in enumerate(("#3C8FD8", "#E8475E", "#F6D33C")):
        ctx.rectangle(890 + i * 8, 1840 - i * 46, 260, 44)
        fill_ink(ctx, _book_col(c, tod), lw=4, ink=p["ink"])
    surf.flush()
    a = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(H, W, 4)
    rgba = np.concatenate([a[:, :, [2, 1, 0]], a[:, :, 3:4]], axis=2).copy()
    al = rgba[:, :, 3:4].astype(np.float32) / 255.0
    rgba[:, :, :3] = np.clip(rgba[:, :, :3].astype(np.float32) / np.maximum(al, 1e-3), 0, 255).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA").filter(ImageFilter.GaussianBlur(9))
    _FG[key] = img
    return img


from toon_sets_extra import EXTRA_SETS  # noqa: E402
SET_DRAWERS.update(EXTRA_SETS)
