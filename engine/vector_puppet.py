#!/usr/bin/env python3
# !!! LEGACY (paper-cut-story v1) — DO NOT USE FOR NEW EPISODES. Use engine/toon_*.py (see SKILL.md). !!!
"""
Reusable PyCairo Vector 2D Paper-Cutout Puppet Engine
Crafts crisp, anti-aliased, cel-shaded Bezier vector characters with real articulated
limbs, facial expressions, blinking eyelids, voice-reactive lip-sync, subtle cardstock
paper texture, and live seamless die-cut white sticker borders + drop shadows.

Designed to composite seamlessly over illustrated paper-cutout backgrounds (e.g. Nano Banana)
without any static "AI-slop" character stickers.
"""
import ctypes
import math
import os
from typing import Callable, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# ---------------------------------------------------------------------------
# SEAMLESS CAIRO BOOTSTRAP (macOS Homebrew + Linux compatible)
# ---------------------------------------------------------------------------
for _cairo_candidate in (
    "/opt/homebrew/opt/cairo/lib/libcairo.2.dylib",
    "/usr/local/opt/cairo/lib/libcairo.2.dylib",
):
    if os.path.exists(_cairo_candidate):
        try:
            ctypes.CDLL(_cairo_candidate)
            break
        except OSError:
            pass

try:
    import cairo  # type: ignore
except ImportError:
    import cairocffi as cairo  # type: ignore


INK = (0.11, 0.095, 0.125)  # Warm charcoal cartoon ink (#1C1820)


# ---------------------------------------------------------------------------
# COLOR & VECTOR PRIMITIVES
# ---------------------------------------------------------------------------
def rgb(hex_str: str) -> Tuple[float, float, float]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)


def darken(col: Tuple[float, float, float], factor: float = 0.84) -> Tuple[float, float, float]:
    return (max(0.0, col[0] * factor), max(0.0, col[1] * factor), max(0.0, col[2] * factor))


def lighten(col: Tuple[float, float, float], amount: float = 0.16) -> Tuple[float, float, float]:
    return (
        min(1.0, col[0] + (1.0 - col[0]) * amount),
        min(1.0, col[1] + (1.0 - col[1]) * amount),
        min(1.0, col[2] + (1.0 - col[2]) * amount),
    )


def rrect(ctx, x: float, y: float, w: float, h: float, r: float):
    r = max(0.0, min(r, abs(w) * 0.5, abs(h) * 0.5))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi * 0.5, 0.0)
    ctx.arc(x + w - r, y + h - r, r, 0.0, math.pi * 0.5)
    ctx.arc(x + r, y + h - r, r, math.pi * 0.5, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, math.pi * 1.5)
    ctx.close_path()


def ellipse_path(ctx, cx: float, cy: float, rx: float, ry: float, rot: float = 0.0):
    ctx.save()
    ctx.translate(cx, cy)
    if abs(rot) > 1e-4:
        ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.new_sub_path()
    ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
    ctx.close_path()
    ctx.restore()


def fill_stroke(
    ctx,
    fill_col: Optional[Tuple[float, float, float]],
    stroke_col: Optional[Tuple[float, float, float]] = INK,
    lw: float = 3.8,
    fill_alpha: float = 1.0,
    stroke_alpha: float = 1.0,
):
    if fill_col is not None:
        if fill_alpha >= 0.999:
            ctx.set_source_rgb(*fill_col)
        else:
            ctx.set_source_rgba(fill_col[0], fill_col[1], fill_col[2], fill_alpha)
        ctx.fill_preserve()
    if stroke_col is not None and lw > 0:
        if stroke_alpha >= 0.999:
            ctx.set_source_rgb(*stroke_col)
        else:
            ctx.set_source_rgba(stroke_col[0], stroke_col[1], stroke_col[2], stroke_alpha)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    else:
        ctx.new_path()


def stroke_line(ctx, x1: float, y1: float, x2: float, y2: float, col=INK, lw: float = 3.8, alpha: float = 1.0):
    ctx.set_source_rgba(col[0], col[1], col[2], alpha)
    ctx.set_line_width(lw)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(x1, y1)
    ctx.line_to(x2, y2)
    ctx.stroke()


def draw_brass_brad(ctx, cx: float, cy: float, r: float = 4.2):
    """Subtle optional paper-craft brass brad rivet for articulated puppet joints."""
    ctx.arc(cx, cy, r + 1.0, 0, math.tau)
    ctx.set_source_rgb(*rgb("#5B4326"))
    ctx.fill()
    ctx.arc(cx, cy, r, 0, math.tau)
    ctx.set_source_rgb(*rgb("#DFBE88"))
    ctx.fill()
    ctx.arc(cx - r * 0.28, cy - r * 0.28, r * 0.36, 0, math.tau)
    ctx.set_source_rgb(*rgb("#FAF0D0"))
    ctx.fill()


# ---------------------------------------------------------------------------
# ORGANIC MOTION & ACTING HELPERS
# ---------------------------------------------------------------------------
def smooth_blink(t: float, seed: float = 0.0, period: float = 3.3) -> float:
    """Organic eyelid blink curve (0=open, 1=closed) with natural occasional double-blinks."""
    p = period + (seed * 0.71) % 1.3
    phase = (t + seed * 1.17) % p
    if phase < 0.16:
        return math.sin((phase / 0.16) * math.pi) ** 1.25
    cycle = int((t + seed * 1.17) // p)
    if (cycle % 3 == 1) and (0.25 <= phase < 0.39):
        return math.sin(((phase - 0.25) / 0.14) * math.pi) ** 1.25
    return 0.0


def spring_pop(u: float) -> float:
    u = max(0.0, min(1.0, u))
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    return 1.0 - math.exp(-7.2 * u) * math.cos(10.2 * u)


def ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def step_t(t: float, step_fps: Optional[float] = None) -> float:
    if step_fps is None or step_fps <= 0:
        return t
    return math.floor(t * step_fps) / float(step_fps)


def _stroke_seamless_path(ctx, pts, width: float, fill_col, stroke_col=INK, lw: float = 3.8, shade_factor: float = 0.84):
    """Draws a seamless bent cartoon limb (zero ugly inner outline seams at elbows/knees!)."""
    if len(pts) < 2:
        return

    def _trace():
        ctx.move_to(pts[0][0], pts[0][1])
        for px, py in pts[1:]:
            ctx.line_to(px, py)

    ctx.save()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # Pass 1: Crisp outer ink silhouette
    _trace()
    ctx.set_source_rgb(*stroke_col)
    ctx.set_line_width(width + lw * 2.0)
    ctx.stroke()
    # Pass 2: Base colored fill
    _trace()
    ctx.set_source_rgb(*fill_col)
    ctx.set_line_width(width)
    ctx.stroke()
    # Pass 3: Subtle cel-highlight edge shifted slightly top-left
    hi = lighten(fill_col, 0.12)
    ctx.save()
    ctx.translate(-width * 0.12, -width * 0.12)
    _trace()
    ctx.set_source_rgba(hi[0], hi[1], hi[2], 0.32)
    ctx.set_line_width(width * 0.42)
    ctx.stroke()
    ctx.restore()
    ctx.restore()


def draw_articulated_arm(
    ctx,
    sx: float,
    sy: float,
    ex: float,
    ey: float,
    wx: float,
    wy: float,
    sleeve_col: Tuple[float, float, float],
    skin_col: Tuple[float, float, float],
    upper_w: float = 24.0,
    lower_w: float = 20.0,
    sleeve_ratio: float = 0.55,
    hand_r: float = 15.0,
    hand_pose: str = "open",
    lw: float = 3.8,
    prop_fn: Optional[Callable] = None,
    brass_pin: bool = False,
):
    """
    Seamless 2-segment forward-kinematic cartoon arm: Shoulder (sx,sy) -> Elbow (ex,ey) -> Wrist (wx,wy) + Hand.
    Uses continuous multi-pass strokes so elbows bend smoothly with zero ugly seam lines.
    """
    if sleeve_ratio <= 0.65:
        # Short sleeve: continuous bare skin arm from shoulder -> elbow -> wrist, topped by crisp short sleeve!
        _stroke_seamless_path(ctx, [(sx, sy), (ex, ey), (wx, wy)], lower_w, skin_col, INK, lw)
        sl_f = min(0.88, max(0.35, sleeve_ratio * 1.15))
        sl_x = sx + (ex - sx) * sl_f
        sl_y = sy + (ey - sy) * sl_f
        _stroke_seamless_path(ctx, [(sx, sy), (sl_x, sl_y)], upper_w * 1.10, sleeve_col, INK, lw)
    else:
        # Long sleeve: seamless continuous sleeved arm from shoulder -> elbow -> wrist!
        _stroke_seamless_path(ctx, [(sx, sy), (ex, ey), (wx, wy)], (upper_w + lower_w) * 0.5, sleeve_col, INK, lw)

    if brass_pin:
        draw_brass_brad(ctx, sx, sy, r=3.8)
        draw_brass_brad(ctx, ex, ey, r=3.4)

    # Hand at wrist aligned along forearm direction
    ang_w = math.atan2(wy - ey, wx - ex)
    ctx.save()
    ctx.translate(wx, wy)
    ctx.rotate(ang_w)
    if hand_pose == "point":
        ellipse_path(ctx, hand_r * 0.35, 0, hand_r * 0.85, hand_r * 0.72)
        fill_stroke(ctx, skin_col, INK, lw * 0.9)
        rrect(ctx, hand_r * 0.4, -hand_r * 0.35, hand_r * 1.45, hand_r * 0.48, hand_r * 0.24)
        fill_stroke(ctx, skin_col, INK, lw * 0.85)
    elif hand_pose == "fist":
        ellipse_path(ctx, hand_r * 0.4, 0, hand_r * 0.88, hand_r * 0.78)
        fill_stroke(ctx, skin_col, INK, lw * 0.9)
        stroke_line(ctx, hand_r * 0.1, -hand_r * 0.15, hand_r * 0.75, -hand_r * 0.15, INK, lw * 0.65)
    else:  # cute rounded cartoon hand with thumb bump
        ctx.arc(hand_r * 0.42, 0, hand_r * 0.86, 0, math.tau)
        fill_stroke(ctx, skin_col, INK, lw * 0.9)
        ctx.arc(hand_r * 0.15, -hand_r * 0.72, hand_r * 0.36, -math.pi * 0.85, math.pi * 0.25)
        fill_stroke(ctx, skin_col, INK, lw * 0.75)

    if prop_fn is not None:
        prop_fn(ctx)
    ctx.restore()


def draw_articulated_leg(
    ctx,
    hx: float,
    hy: float,
    kx: float,
    ky: float,
    ax: float,
    ay: float,
    leg_col: Tuple[float, float, float],
    sock_col: Optional[Tuple[float, float, float]],
    shoe_col: Tuple[float, float, float],
    leg_w: float = 24.0,
    shoe_w: float = 42.0,
    shoe_h: float = 20.0,
    facing_dir: float = 1.0,
    lw: float = 3.8,
):
    """Seamless 2-segment cartoon leg (Hip -> Knee -> Ankle) + optional sock cuff + chunky rounded shoe."""
    _stroke_seamless_path(ctx, [(hx, hy), (kx, ky), (ax, ay)], leg_w, leg_col, INK, lw)

    # Sock cuff near ankle
    if sock_col is not None:
        rrect(ctx, ax - leg_w * 0.56, ay - leg_w * 0.65, leg_w * 1.12, leg_w * 0.88, leg_w * 0.32)
        fill_stroke(ctx, sock_col, INK, lw * 0.88)

    # Rounded cartoon shoe pointing along facing_dir
    ctx.save()
    ctx.translate(ax, ay)
    if facing_dir < 0:
        ctx.scale(-1.0, 1.0)
    rrect(ctx, -shoe_w * 0.34, -shoe_h * 0.25, shoe_w, shoe_h, shoe_h * 0.48)
    fill_stroke(ctx, shoe_col, INK, lw * 0.95)
    stroke_line(ctx, -shoe_w * 0.26, shoe_h * 0.45, shoe_w * 0.56, shoe_h * 0.45, darken(shoe_col, 0.68), lw * 0.7)
    ctx.restore()


# ---------------------------------------------------------------------------
# REUSABLE VECTOR PROPS & COMIC FX (CAIRO)
# ---------------------------------------------------------------------------
def draw_red_umbrella(ctx, x: float, y: float, scale: float = 1.0, tilt: float = -0.14, t: float = 0.0):
    """Crisp paper-cutout red umbrella with dome ribs, specular sheen, handle, and bouncing rain splashes."""
    RED = rgb("#D93832")
    RED_DARK = rgb("#AC231E")
    RED_HI = rgb("#F1675C")
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(tilt)
    ctx.scale(scale, scale)

    # Handle shaft + J-hook (long clear shaft so umbrella canopy rides well above character head!)
    stroke_line(ctx, 0, -142, 0, 118, rgb("#3A343C"), 6.5)
    ctx.set_source_rgb(*rgb("#D8A24A"))
    ctx.set_line_width(7.5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(11, 118, 11, 0, math.pi)
    ctx.stroke()

    # Umbrella top tip
    stroke_line(ctx, 0, -158, 0, -138, INK, 6.0)

    # Scalloped umbrella canopy dome
    ctx.move_to(-124, -76)
    ctx.curve_to(-118, -148, -56, -154, 0, -154)
    ctx.curve_to(56, -154, 118, -148, 124, -76)
    # 4 gentle bottom scallops
    ctx.curve_to(96, -90, 74, -90, 56, -74)
    ctx.curve_to(36, -88, 18, -88, 0, -72)
    ctx.curve_to(-18, -88, -36, -88, -56, -74)
    ctx.curve_to(-74, -90, -96, -90, -124, -76)
    ctx.close_path()
    fill_stroke(ctx, RED, INK, 4.5)

    # Shaded left panel + highlight right-top rib
    ctx.save()
    ctx.move_to(-124, -76)
    ctx.curve_to(-118, -148, -56, -154, 0, -154)
    ctx.curve_to(56, -154, 118, -148, 124, -76)
    ctx.close_path()
    ctx.clip()
    ctx.set_source_rgba(RED_DARK[0], RED_DARK[1], RED_DARK[2], 0.45)
    ctx.move_to(0, -154)
    ctx.curve_to(-32, -130, -52, -100, -56, -72)
    ctx.line_to(-130, -72)
    ctx.line_to(-130, -160)
    ctx.close_path()
    ctx.fill()
    # Specular highlight
    ctx.set_source_rgba(RED_HI[0], RED_HI[1], RED_HI[2], 0.55)
    ellipse_path(ctx, 36, -122, 34, 12, rot=0.35)
    ctx.fill()
    ctx.restore()

    # Rib curves
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(3.0)
    for rx in (-56, 56):
        ctx.move_to(0, -152)
        ctx.curve_to(rx * 0.52, -130, rx * 0.92, -104, rx, -75)
        ctx.stroke()
    stroke_line(ctx, 0, -152, 0, -73, INK, 3.0)

    # Animated little rain-splash ticks popping off the umbrella dome!
    for i, (sx, sy) in enumerate([(-68, -134), (-14, -156), (48, -142), (92, -114)]):
        p = (t * 2.4 + i * 0.27) % 1.0
        if p < 0.45:
            a = math.sin((p / 0.45) * math.pi)
            d = 4.0 + p * 22.0
            stroke_line(ctx, sx - d * 0.4, sy - d * 0.4, sx - d, sy - d * 1.1, rgb("#C8E6FF"), 2.8, alpha=a * 0.9)
            stroke_line(ctx, sx + d * 0.4, sy - d * 0.4, sx + d, sy - d * 1.1, rgb("#C8E6FF"), 2.8, alpha=a * 0.9)

    ctx.restore()


def draw_briefcase_prop(ctx, x: float = 0, y: float = 0, scale: float = 1.0):
    """Japanese salaryman worn leather briefcase."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    # Top handle
    rrect(ctx, -18, -14, 36, 18, 6)
    fill_stroke(ctx, None, INK, 4.2)
    # Main body
    rrect(ctx, -46, 0, 92, 62, 7)
    fill_stroke(ctx, rgb("#6B442A"), INK, 3.8)
    # Flap + shadow
    rrect(ctx, -46, 0, 92, 24, 6)
    fill_stroke(ctx, rgb("#7E5234"), INK, 3.2)
    # Brass clasps
    for bx in (-22, 16):
        rrect(ctx, bx, 18, 8, 12, 2)
        fill_stroke(ctx, rgb("#E5C068"), INK, 2.2)
    ctx.restore()


def draw_teardrop_cairo(ctx, x: float, y: float, r: float = 14.0, alpha: float = 0.92):
    ctx.save()
    ctx.translate(x, y)
    ctx.move_to(0, -r * 1.65)
    ctx.curve_to(r * 1.1, -r * 0.15, r * 0.95, r * 1.15, 0, r * 1.15)
    ctx.curve_to(-r * 0.95, r * 1.15, -r * 1.1, -r * 0.15, 0, -r * 1.65)
    ctx.close_path()
    fill_stroke(ctx, rgb("#84D6FF"), INK, max(2.2, r * 0.22), fill_alpha=alpha, stroke_alpha=alpha * 0.9)
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.85 * alpha)
    ctx.arc(-r * 0.26, r * 0.24, r * 0.24, 0, math.tau)
    ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------------------
# CAIRO <-> PIL + LIVE DIE-CUT PAPER STICKER COMPOSITOR
# ---------------------------------------------------------------------------
_NOISE_TILE: Optional[np.ndarray] = None


def _get_paper_tooth_tile() -> np.ndarray:
    """Subtle deterministic cardstock tooth tile so vector shapes read as physical colored paper."""
    global _NOISE_TILE
    if _NOISE_TILE is None:
        rng = np.random.default_rng(2026)
        raw = rng.normal(1.0, 0.022, (256, 256)).astype(np.float32)
        # Smooth tiny bit to mimic fibrous paper tooth
        raw = cv2.GaussianBlur(raw, (3, 3), 0.7)
        _NOISE_TILE = np.clip(raw, 0.93, 1.07)
    return _NOISE_TILE


def cairo_to_pil(surf) -> Image.Image:
    surf.flush()
    w, h = surf.get_width(), surf.get_height()
    arr = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((h, w, 4)).copy()
    a = arr[:, :, 3:4].astype(np.float32) / 255.0
    rgb_ch = arr[:, :, [2, 1, 0]].astype(np.float32)
    safe_a = np.where(a > 1e-4, a, 1.0)
    unpremul = np.clip(rgb_ch / safe_a, 0, 255).astype(np.uint8)
    rgba = np.concatenate([unpremul, arr[:, :, 3:4]], axis=2)
    return Image.fromarray(rgba, mode="RGBA")


def render_cutout_puppet(
    canvas: Image.Image,
    draw_fn: Callable,
    x: float,
    y: float,
    box_w: int = 560,
    box_h: int = 760,
    anchor_x: float = 0.5,
    anchor_y: float = 0.86,
    scale: float = 1.0,
    facing: int = 1,
    border_px: int = 7,
    shadow_offset: Tuple[int, int] = (7, 10),
    shadow_alpha: float = 0.34,
    alpha: float = 1.0,
    ground_shadow: bool = True,
    ground_shadow_rx: float = 92.0,
    paper_tooth: bool = True,
):
    """
    Renders a live articulated PyCairo character onto an offscreen surface, applies
    subtle physical colored-paper tooth, wraps its animated silhouette with a razor-sharp
    warm-white die-cut cardstock border (#F6F1E7) + soft directional drop shadow,
    and composites it grounded at (x, y) on the destination PIL RGBA canvas.
    """
    if alpha <= 0.02:
        return

    bw_eff = max(64, int(round(box_w * scale)))
    bh_eff = max(64, int(round(box_h * scale)))
    pad = int(border_px * 2 + max(abs(shadow_offset[0]), abs(shadow_offset[1])) + 20)
    sw, sh = bw_eff + pad * 2, bh_eff + pad * 2

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    ax = pad + bw_eff * anchor_x
    ay = pad + bh_eff * anchor_y
    ctx.translate(ax, ay)
    ctx.scale(scale * (1.0 if facing >= 0 else -1.0), scale)
    draw_fn(ctx)
    surf.flush()

    fg = cairo_to_pil(surf)
    arr = np.array(fg, dtype=np.uint8)

    # Apply subtle physical cardstock paper tooth inside opaque character pixels
    if paper_tooth:
        tile = _get_paper_tooth_tile()
        ty = np.tile(tile, (sh // 256 + 1, sw // 256 + 1))[:sh, :sw]
        mask = arr[:, :, 3] > 20
        for c in range(3):
            arr[:, :, c] = np.where(mask, np.clip(arr[:, :, c].astype(np.float32) * ty, 0, 255), arr[:, :, c]).astype(np.uint8)
        fg = Image.fromarray(arr, mode="RGBA")

    a_np = arr[:, :, 3]
    if not np.any(a_np > 10):
        return

    # Ground contact shadow oval directly under feet
    if ground_shadow:
        sh_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh_layer)
        rx = ground_shadow_rx * scale
        ry = max(10.0, rx * 0.21)
        sd.ellipse([x - rx, y - ry * 0.5, x + rx, y + ry * 0.9], fill=(24, 18, 14, int(74 * alpha)))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=6.0))
        canvas.alpha_composite(sh_layer)

    # Circular elliptical dilation for crisp die-cut warm-white cardstock rim (#F6F1E7)
    k = max(3, int(border_px) * 2 + 1)
    ell = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    dilated_np = cv2.dilate(a_np, ell, iterations=1)
    dilated_img = Image.fromarray(dilated_np, mode="L").filter(ImageFilter.GaussianBlur(radius=0.75))

    sticker = Image.new("RGBA", (sw, sh), (246, 241, 231, 0))
    sticker.putalpha(dilated_img)

    # Soft directional warm-umber drop shadow behind die-cut sticker
    sh_blur = dilated_img.filter(ImageFilter.GaussianBlur(radius=5.5))
    sh_a = (np.asarray(sh_blur, dtype=np.float32) * shadow_alpha).astype(np.uint8)
    shadow = Image.new("RGBA", (sw, sh), (30, 22, 16, 0))
    shadow.putalpha(Image.fromarray(sh_a, mode="L"))

    out = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    out.alpha_composite(shadow, dest=shadow_offset)
    out.alpha_composite(sticker)
    out.alpha_composite(fg)

    if alpha < 0.99:
        a_ch = out.split()[3].point(lambda p: int(p * alpha))
        out.putalpha(a_ch)

    px = int(round(x - ax))
    py = int(round(y - ay))
    canvas.alpha_composite(out, dest=(px, py))


def render_fullscreen_cairo(w: int, h: int, draw_fn: Callable) -> Image.Image:
    """Renders a full-frame PyCairo scene (e.g. Macro Emotional Eye Close-Up) directly to PIL RGB."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    draw_fn(ctx, w, h)
    surf.flush()
    return cairo_to_pil(surf).convert("RGB")
