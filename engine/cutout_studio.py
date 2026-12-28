#!/usr/bin/env python3
"""
cutout_studio.py — Hybrid 2D Paper-Cutout Cinema Engine (Pillow + NumPy + OpenCV + FFmpeg)
Pure cross-platform Python (zero pycairo dependency). Renders 1080x1920 (9:16) or
1920x1080 (16:9) @ 30fps with optional 12fps stepped stop-motion puppet feel:
  - Background plates with smooth Ken Burns zoom/pan, horizontal parallax, soft bokeh
  - Tactile 4K parchment paper grain overlay & warm mood vignette
  - Smart cutout sprite extractor (4-corner BFS alpha key + warm-white sticker rim + drop shadow)
  - Expressive cutout animation physics (idle, walk, run, sad_shiver, happy_bounce, jump, pop_in, talk, lean)
  - Animated vector comic & atmospheric FX (rain, dust motes, volumetric sunbeams, teardrops,
    spotlight cone, sparkles, hearts, anger vein, dizzy stars, impact starburst, music notes)
  - Animated macro close-up eyelid blink & falling teardrop overlay
  - Tilted masking-tape / dark-navy hook banner (14.5% Y)
  - Voice-RMS-gated jagged torn-paper captions (77.4% Y) with crimson power-word highlights
  - 12-frame QA contact sheet + 4K cover exporter
"""
import collections
import math
import os
import random
import subprocess
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ENGINE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDIO_ROOT = os.path.dirname(ENGINE_DIR)
ASSETS_DIR = os.path.join(STUDIO_ROOT, "assets")

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}
_TEX_CACHE: Dict[Tuple[str, int, int], np.ndarray] = {}
_MASK_CACHE: List[Image.Image] = []
_SPRITE_CACHE: Dict[Tuple[str, int, int], Image.Image] = {}
_BG_CACHE: Dict[Tuple[str, int, int, float], Image.Image] = {}


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, float(t)))
    return t * t * (3.0 - 2.0 * t)


def spring_pop(u: float) -> float:
    u = max(0.0, min(1.0, float(u)))
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    return 1.0 - math.exp(-7.5 * u) * math.cos(10.8 * u)


def step_time(t: float, step_fps: Optional[float] = 12.0) -> float:
    """Optional stop-motion stepped time (12fps) for handmade paper puppet motion."""
    if not step_fps or step_fps <= 0:
        return t
    return math.floor(t * step_fps) / float(step_fps)


def load_font(size: int, style: str = "caption") -> ImageFont.FreeTypeFont:
    key = (style, int(size))
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    fonts_dir = os.path.join(ASSETS_DIR, "fonts")
    if style == "banner":
        cands = [
            os.path.join(fonts_dir, "Anton-Regular.ttf"),
            os.path.join(fonts_dir, "BebasNeue-Regular.ttf"),
            os.path.join(fonts_dir, "BarlowCondensed-ExtraBold.ttf"),
        ]
    elif style == "sub":
        cands = [
            os.path.join(fonts_dir, "BarlowCondensed-Bold.ttf"),
            os.path.join(fonts_dir, "BarlowCondensed-ExtraBold.ttf"),
        ]
    else:
        cands = [
            os.path.join(fonts_dir, "BarlowCondensed-ExtraBold.ttf"),
            os.path.join(fonts_dir, "Anton-Regular.ttf"),
            os.path.join(fonts_dir, "BebasNeue-Regular.ttf"),
        ]
    cands.extend([
        "/System/Library/Fonts/Avenir Next Condensed.ttc",
        "/System/Library/Fonts/HelveticaNeue.ttc",
    ])
    for p in cands:
        if os.path.exists(p):
            try:
                f = ImageFont.truetype(p, int(size))
                _FONT_CACHE[key] = f
                return f
            except Exception:
                continue
    f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def get_paper_texture(mood: str, w: int, h: int) -> np.ndarray:
    key = (mood, w, h)
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]
    mood_map = {
        "daylight": "paper_grain_warm_4k.png",
        "dusk": "paper_grain_dusk_4k.png",
        "night": "paper_grain_night_4k.png",
        "spotlight": "paper_grain_spotlight_4k.png",
        "indoor": "paper_grain_indoor_4k.png",
    }
    p = os.path.join(ASSETS_DIR, "textures", mood_map.get(mood, "paper_grain_warm_4k.png"))
    if os.path.exists(p):
        im = Image.open(p).convert("RGB").resize((w, h), Image.Resampling.BILINEAR)
        arr = np.asarray(im, dtype=np.float32) / 255.0
    else:
        rng = np.random.default_rng(42)
        arr = np.clip(0.92 + rng.normal(0, 0.04, (h, w, 3)), 0.78, 1.0).astype(np.float32)
    arr = arr / (float(np.mean(arr)) + 1e-6)
    _TEX_CACHE[key] = arr
    return arr


def get_torn_masks() -> List[Image.Image]:
    global _MASK_CACHE
    if _MASK_CACHE:
        return _MASK_CACHE
    for i in range(1, 5):
        p = os.path.join(ASSETS_DIR, "masks", f"torn_paper_strip_0{i}.png")
        if os.path.exists(p):
            _MASK_CACHE.append(Image.open(p).convert("RGBA"))
    return _MASK_CACHE


def apply_paper_grain_and_vignette(img_rgb: Image.Image, mood: str = "daylight", grain_strength: float = 0.13) -> Image.Image:
    """Blends tactile paper tooth + warm cinematic edge vignette without dulling colors."""
    arr = np.asarray(img_rgb.convert("RGB"), dtype=np.float32) / 255.0
    h, w = arr.shape[:2]
    tex = get_paper_texture(mood, w, h)
    s = grain_strength * (0.70 if mood == "spotlight" else 1.0)
    grain = np.clip((1.0 - s) + s * tex, 0.80, 1.12)
    out = arr * grain

    vig_str = 0.34 if mood in ("spotlight", "night") else (0.24 if mood == "dusk" else 0.16)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rad = np.sqrt(((xx - w * 0.5) / (w * 0.5)) ** 2 + ((yy - h * 0.5) / (h * 0.5)) ** 2)
    vig = 1.0 - vig_str * np.clip((rad - 0.62) / 0.82, 0.0, 1.0) ** 2
    out = np.clip(out * vig[:, :, None] * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB")


# ---------------------------------------------------------------------------
# BACKGROUND PLATES & KEN BURNS CAMERA
# ---------------------------------------------------------------------------
def load_bg_plate(img_path: str, w: int, h: int, overscan: float = 1.16, bokeh: float = 0.0) -> Image.Image:
    """Loads an illustrated paper-craft background with overscan for smooth Ken Burns pan/zoom."""
    tw, th = int(round(w * overscan)), int(round(h * overscan))
    key = (img_path, tw, th, round(bokeh, 2))
    if key in _BG_CACHE:
        return _BG_CACHE[key]
    pil = Image.open(img_path).convert("RGB")
    iw, ih = pil.size
    target_ratio = tw / float(th)
    src_ratio = iw / float(ih)
    if src_ratio > target_ratio:
        nw = int(round(ih * target_ratio))
        x0 = (iw - nw) // 2
        pil = pil.crop((x0, 0, x0 + nw, ih))
    else:
        nh = int(round(iw / target_ratio))
        y0 = (ih - nh) // 2
        pil = pil.crop((0, y0, iw, y0 + nh))
    pil = pil.resize((tw, th), Image.Resampling.LANCZOS)
    if bokeh > 0.2:
        pil = pil.filter(ImageFilter.GaussianBlur(radius=bokeh))
    _BG_CACHE[key] = pil
    return pil


def render_ken_burns_bg(
    bg_plate: Image.Image,
    out_w: int,
    out_h: int,
    progress: float,
    z0: float = 1.0,
    z1: float = 1.07,
    px0: float = 0.0,
    px1: float = 0.0,
    py0: float = 0.0,
    py1: float = 0.0,
) -> Image.Image:
    """Renders smooth sub-pixel Ken Burns zoom & pan from an overscanned background plate."""
    p = ease_in_out(progress)
    zoom = z0 + (z1 - z0) * p
    px = px0 + (px1 - px0) * p
    py = py0 + (py1 - py0) * p

    bw, bh = bg_plate.size
    crop_w = min(bw, out_w / max(0.5, zoom))
    crop_h = min(bh, out_h / max(0.5, zoom))
    cx = bw * 0.5 + px
    cy = bh * 0.5 + py
    x0 = max(0.0, min(bw - crop_w, cx - crop_w * 0.5))
    y0 = max(0.0, min(bh - crop_h, cy - crop_h * 0.5))
    cropped = bg_plate.crop((x0, y0, x0 + crop_w, y0 + crop_h))
    return cropped.resize((out_w, out_h), Image.Resampling.BILINEAR)


# ---------------------------------------------------------------------------
# SMART CUTOUT SPRITE EXTRACTOR (4-CORNER BFS + WARM WHITE PAPER RIM + SHADOW)
# ---------------------------------------------------------------------------
def _flood_remove_bg(pil_rgba: Image.Image, tol: int = 44) -> Image.Image:
    """
    Removes outer solid background (pure white, off-white, or chroma-green) via 4-corner
    BFS flood-fill while keeping interior white shirts, socks, eyes, and dog fur 100% intact!
    """
    arr = np.array(pil_rgba.convert("RGBA"), dtype=np.uint8)
    h, w = arr.shape[:2]
    corners = np.concatenate([
        arr[:10, :10, :3].reshape(-1, 3),
        arr[:10, -10:, :3].reshape(-1, 3),
        arr[-10:, :10, :3].reshape(-1, 3),
        arr[-10:, -10:, :3].reshape(-1, 3),
    ], axis=0)
    bg_rgb = np.median(corners, axis=0).astype(np.float32)
    is_green = bool(bg_rgb[1] > 165 and bg_rgb[0] < 130 and bg_rgb[2] < 130)

    rgb_f = arr[:, :, :3].astype(np.float32)
    dist = np.sqrt(np.sum((rgb_f - bg_rgb[None, None, :]) ** 2, axis=2))
    eff_tol = tol * (2.1 if is_green else 1.25)
    bg_like = dist < eff_tol

    # OpenCV connected components on bg_like is 30x faster than Python deque BFS
    num_labels, labels = cv2.connectedComponents(bg_like.astype(np.uint8), connectivity=4)
    border_labels = set()
    border_labels.update(np.unique(labels[0, :]).tolist())
    border_labels.update(np.unique(labels[-1, :]).tolist())
    border_labels.update(np.unique(labels[:, 0]).tolist())
    border_labels.update(np.unique(labels[:, -1]).tolist())
    border_labels.discard(0)

    visited = np.isin(labels, list(border_labels))
    if is_green:
        # Also remove enclosed pure chroma-green holes (e.g. between arms, legs, umbrella handles)
        pure_green_holes = (arr[:, :, 1] > 165) & (arr[:, :, 0] < 105) & (arr[:, :, 2] < 105)
        visited = visited | pure_green_holes
    alpha = arr[:, :, 3].copy()
    alpha[visited] = 0

    # Clean 1px color fringe + green spill suppression if chroma-keyed
    kernel = np.ones((3, 3), np.uint8)
    alpha = cv2.erode(alpha, kernel, iterations=2 if is_green else 1)
    if is_green:
        # Despill any remaining greenish fringe on outer 3px ring
        inner = cv2.erode(alpha, np.ones((7, 7), np.uint8), iterations=1)
        edge = (alpha > 0) & (inner == 0)
        g_excess = np.maximum(0, arr[:, :, 1].astype(np.int16) - np.maximum(arr[:, :, 0], arr[:, :, 2]).astype(np.int16))
        arr[:, :, 1] = np.where(edge, np.clip(arr[:, :, 1].astype(np.int16) - g_excess, 0, 255), arr[:, :, 1]).astype(np.uint8)

    arr[:, :, 3] = alpha
    return Image.fromarray(arr, mode="RGBA")


def extract_cutout_sprite(
    img_path: str,
    border_px: int = 8,
    shadow_offset: Tuple[int, int] = (8, 11),
    shadow_alpha: float = 0.36,
    tol: int = 44,
    max_height: int = 900,
) -> Image.Image:
    """
    Turns any isolated character/prop image into a tactile die-cut paper sticker sprite
    with a crisp warm-white cardstock rim (#F5F0E6) and soft directional drop shadow.
    """
    key = (img_path, int(border_px), int(max_height))
    if key in _SPRITE_CACHE:
        return _SPRITE_CACHE[key]

    pil_raw = Image.open(img_path).convert("RGBA")
    if pil_raw.height > max_height:
        sc = max_height / float(pil_raw.height)
        pil_raw = pil_raw.resize((int(pil_raw.width * sc), max_height), Image.Resampling.LANCZOS)

    a_arr = np.array(pil_raw.split()[3])
    if float(np.mean(a_arr < 20)) > 0.12:
        fg = pil_raw
    else:
        fg = _flood_remove_bg(pil_raw, tol=tol)

    bbox = fg.split()[3].getbbox()
    if not bbox:
        _SPRITE_CACHE[key] = fg
        return fg
    fg = fg.crop(bbox)

    pad = border_px * 2 + max(abs(shadow_offset[0]), abs(shadow_offset[1])) + 20
    cw, ch = fg.width + pad * 2, fg.height + pad * 2
    padded = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    padded.alpha_composite(fg, dest=(pad, pad))

    # Crisp circular dilation via OpenCV for smooth die-cut cardstock outline
    a_np = np.array(padded.split()[3], dtype=np.uint8)
    k = max(3, int(border_px) * 2 + 1)
    ell = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    dilated_np = cv2.dilate(a_np, ell, iterations=1)
    dilated_img = Image.fromarray(dilated_np, mode="L").filter(ImageFilter.GaussianBlur(radius=0.8))

    # Warm cardstock off-white rim (#F5F0E6)
    sticker = Image.new("RGBA", (cw, ch), (245, 240, 230, 0))
    sticker.putalpha(dilated_img)

    # Warm umber directional drop shadow
    sh_blur = dilated_img.filter(ImageFilter.GaussianBlur(radius=6.0))
    sh_a = (np.asarray(sh_blur, dtype=np.float32) * shadow_alpha).astype(np.uint8)
    shadow = Image.new("RGBA", (cw, ch), (32, 24, 18, 0))
    shadow.putalpha(Image.fromarray(sh_a, mode="L"))

    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(shadow, dest=shadow_offset)
    out.alpha_composite(sticker)
    out.alpha_composite(padded)

    _SPRITE_CACHE[key] = out
    return out


def draw_animated_sprite(
    canvas: Image.Image,
    sprite: Image.Image,
    x: float,
    y: float,
    target_h: float,
    t: float = 0.0,
    motion: str = "idle",
    progress: float = 1.0,
    facing: int = 1,
    voice_energy: float = 0.0,
    rot_deg: float = 0.0,
    alpha: float = 1.0,
    step_fps: Optional[float] = 12.0,
    ground_shadow: bool = True,
):
    """
    Composites an extracted paper-cutout sprite grounded at (x, y) onto RGBA/RGB canvas
    with handmade stop-motion paper physics.
    """
    st = step_time(t, step_fps)
    sw, sh = sprite.size
    if sh <= 0 or alpha <= 0.02:
        return
    base_scale = target_h / float(sh)

    sx, sy = 1.0, 1.0
    dx, dy = 0.0, 0.0
    ang = rot_deg

    if motion == "idle":
        b = math.sin(st * 2.6)
        sy = 1.0 + 0.018 * b
        sx = 1.0 - 0.012 * b
        ang += math.sin(st * 1.4) * 1.1
    elif motion == "walk":
        s = math.sin(st * 9.5)
        dy = -abs(s) * (target_h * 0.055)
        ang += s * 5.2
        sy = 1.0 + abs(s) * 0.032
        sx = 1.0 - abs(s) * 0.022
    elif motion == "run":
        s = math.sin(st * 15.0)
        dy = -abs(s) * (target_h * 0.085)
        ang += (8.0 * facing) + s * 7.5
        sy = 1.0 + abs(s) * 0.05
        sx = 1.0 - abs(s) * 0.035
    elif motion == "sad_shiver":
        dx = math.sin(st * 24.0) * 2.4
        sy = 0.985 + 0.012 * math.sin(st * 2.2)
        ang += -2.0 + math.sin(st * 1.6) * 0.8
    elif motion == "happy_bounce":
        hop = abs(math.sin(st * 6.8))
        dy = -hop * (target_h * 0.085)
        sy = 0.94 + hop * 0.11
        sx = 1.06 - hop * 0.08
        ang += math.sin(st * 6.8) * 3.8
    elif motion == "pop_in":
        sc = max(0.04, spring_pop(progress))
        sx *= sc
        sy *= sc
    elif motion == "talk":
        b = math.sin(st * 2.8) * 0.012 + voice_energy * 0.042
        sy = 1.0 + b
        sx = 1.0 - b * 0.55
        dy = -voice_energy * 8.0
    elif motion == "sway":
        ang += math.sin(st * 2.4) * 4.2
        dy = math.sin(st * 4.8) * 4.0

    # Ground contact shadow
    if ground_shadow:
        sh_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh_layer)
        sh_scale = max(0.55, 1.0 + dy / max(1.0, target_h * 0.9))
        rx = (sw * base_scale * 0.30) * sh_scale
        ry = max(8.0, (target_h * 0.038) * sh_scale)
        sd.ellipse([x - rx, y - ry * 0.5, x + rx, y + ry * 0.9], fill=(24, 18, 14, int(72 * alpha)))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=6.0))
        canvas.alpha_composite(sh_layer)

    nw = max(4, int(round(sw * base_scale * abs(sx))))
    nh = max(4, int(round(sh * base_scale * abs(sy))))
    img = sprite
    if facing < 0:
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    img = img.resize((nw, nh), Image.Resampling.BILINEAR)
    if abs(ang) > 0.15:
        img = img.rotate(-ang, resample=Image.Resampling.BICUBIC, expand=True)
    if alpha < 0.99:
        a = img.split()[3].point(lambda p: int(p * alpha))
        img.putalpha(a)

    px = int(round(x + dx - img.width * 0.5))
    py = int(round(y + dy - img.height * 0.93))
    canvas.alpha_composite(img, dest=(px, py))


# ---------------------------------------------------------------------------
# ATMOSPHERIC & VECTOR COMIC FX (ZERO UNICODE EMOJI TOFU BOXES!)
# ---------------------------------------------------------------------------
def draw_spotlight_cone(canvas: Image.Image, cx: float, top_y: float = 0, bot_y: float = 1480, top_w: float = 160, bot_w: float = 760, alpha: float = 0.28):
    """Warm theater overhead spotlight cone + oval floor glow for Act 3 emotional reveals."""
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pts = [
        (cx - top_w * 0.5, top_y),
        (cx + top_w * 0.5, top_y),
        (cx + bot_w * 0.5, bot_y),
        (cx - bot_w * 0.5, bot_y),
    ]
    d.polygon(pts, fill=(238, 198, 118, int(255 * alpha)))
    d.ellipse([cx - bot_w * 0.44, bot_y - 70, cx + bot_w * 0.44, bot_y + 70], fill=(228, 186, 108, int(255 * alpha * 0.9)))
    ov = ov.filter(ImageFilter.GaussianBlur(radius=28))
    canvas.alpha_composite(ov)


def draw_volumetric_sunbeam(canvas: Image.Image, x_top: float, w_top: float, x_bot: float, w_bot: float, t: float = 0.0, alpha: float = 0.24):
    """Diagonal golden volumetric sunbeam + floating glowing dust motes."""
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.polygon([(x_top, 0), (x_top + w_top, 0), (x_bot + w_bot, h * 0.85), (x_bot, h * 0.85)], fill=(255, 238, 178, int(255 * alpha)))
    ov = ov.filter(ImageFilter.GaussianBlur(radius=32))
    canvas.alpha_composite(ov)

    # Floating glowing dust motes
    motes = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    md = ImageDraw.Draw(motes)
    for i in range(22):
        p = (t * 0.07 + i * 0.137) % 1.0
        mx = x_top + (x_bot - x_top) * p + ((i * 71) % 100) * 0.01 * (w_top + (w_bot - w_top) * p)
        my = p * h * 0.80 + math.sin(t * 1.9 + i) * 16.0
        a = int(math.sin(p * math.pi) * 175)
        r = 3.5 + (i % 3) * 1.8
        md.ellipse([mx - r, my - r, mx + r, my + r], fill=(255, 248, 212, a))
    canvas.alpha_composite(motes)


def draw_rain_overlay(canvas: Image.Image, t: float, count: int = 95, alpha: int = 120):
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    rng = random.Random(33)
    for _ in range(count):
        bx, by = rng.uniform(0, w), rng.uniform(0, h)
        spd = rng.uniform(680, 1020)
        yy = (by + t * spd) % (h + 80) - 40
        xx = (bx - t * spd * 0.16) % (w + 80) - 40
        d.line([(xx, yy), (xx - 7, yy + 32)], fill=(215, 232, 252, alpha), width=3)
    canvas.alpha_composite(ov)


def draw_comic_fx(canvas: Image.Image, fx_type: str, x: float, y: float, scale: float = 1.0, t: float = 0.0):
    """Crisp vector comic FX icons (teardrops, sparkles, hearts, anger_vein, dizzy_stars, starburst, music_notes, dots, exclaim)."""
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    ink = (28, 26, 32, 255)

    if fx_type == "teardrop":
        p = (t * 0.85) % 1.0
        ty = y + p * 115 * scale
        tx = x - math.sin(p * math.pi) * 8 * scale
        a = int(max(0.0, 1.0 - p * 0.85) * 245)
        r = 16 * scale
        pts = [(tx, ty - r * 1.6), (tx + r * 0.95, ty + r * 0.3), (tx, ty + r), (tx - r * 0.95, ty + r * 0.3)]
        d.polygon(pts, fill=(115, 206, 252, a))
        d.ellipse([tx - r * 0.9, ty - r * 0.2, tx + r * 0.9, ty + r * 1.3], fill=(115, 206, 252, a), outline=(28, 26, 32, a), width=3)
        d.ellipse([tx - r * 0.35, ty + r * 0.2, tx - r * 0.05, ty + r * 0.55], fill=(255, 255, 255, a))

    elif fx_type == "sparkles":
        for i in range(5):
            ang = i * (math.tau / 5.0) + t * 0.8
            rad = (68 + 18 * math.sin(t * 3.0 + i)) * scale
            sx, sy = x + math.cos(ang) * rad, y + math.sin(ang) * rad
            sz = (15 + 5 * math.sin(t * 4.5 + i)) * scale
            pts = [
                (sx, sy - sz), (sx + sz * 0.28, sy - sz * 0.28),
                (sx + sz, sy), (sx + sz * 0.28, sy + sz * 0.28),
                (sx, sy + sz), (sx - sz * 0.28, sy + sz * 0.28),
                (sx - sz, sy), (sx - sz * 0.28, sy - sz * 0.28),
            ]
            d.polygon(pts, fill=(255, 224, 96, 245), outline=ink, width=2)

    elif fx_type == "hearts":
        for i, (ox, oy, ph) in enumerate([(-48, -20, 0.0), (0, -55, 0.35), (52, -15, 0.7)]):
            p = (t * 0.55 + ph) % 1.0
            hx = x + ox * scale + math.sin(t * 2.5 + i) * 10
            hy = y + oy * scale - p * 85 * scale
            a = int(math.sin(p * math.pi) * 240)
            s = (18 + (i % 2) * 5) * scale
            d.ellipse([hx - s, hy - s * 0.7, hx, hy + s * 0.3], fill=(224, 68, 76, a))
            d.ellipse([hx, hy - s * 0.7, hx + s, hy + s * 0.3], fill=(224, 68, 76, a))
            d.polygon([(hx - s * 0.95, hy - s * 0.05), (hx + s * 0.95, hy - s * 0.05), (hx, hy + s * 1.15)], fill=(224, 68, 76, a))

    elif fx_type == "anger_vein":
        pop = 0.9 + 0.12 * math.sin(t * 10.0)
        s = 24 * scale * pop
        col = (224, 44, 44, 255)
        for dx1, dy1 in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            d.line([(x + dx1 * s * 0.25, y + dy1 * s * 0.95), (x + dx1 * s * 0.32, y + dy1 * s * 0.32), (x + dx1 * s * 0.95, y + dy1 * s * 0.25)], fill=col, width=max(3, int(6 * scale)))

    elif fx_type == "impact_starburst":
        r = 64 * scale * (0.88 + 0.14 * math.sin(t * 12.0))
        pts = []
        for i in range(20):
            rad = r if i % 2 == 0 else r * 0.48
            a = i * math.pi / 10.0 + t * 2.0
            pts.append((x + math.cos(a) * rad, y + math.sin(a) * rad))
        d.polygon(pts, fill=(252, 218, 68, 250), outline=ink, width=4)

    elif fx_type == "music_notes":
        for i, (ox, ph) in enumerate([(-55, 0.0), (50, 0.45)]):
            p = (t * 0.7 + ph) % 1.0
            nx = x + ox * scale + math.sin(t * 3.5 + i) * 14
            ny = y - p * 95 * scale
            a = int(math.sin(p * math.pi) * 245)
            s = 14 * scale
            col = (232, 82, 74, a) if i == 0 else (58, 128, 210, a)
            d.ellipse([nx - s, ny - s * 0.7, nx + s * 0.6, ny + s * 0.7], fill=col, outline=(28, 26, 32, a), width=3)
            d.line([(nx + s * 0.45, ny), (nx + s * 0.45, ny - s * 2.6), (nx + s * 1.9, ny - s * 2.0)], fill=(28, 26, 32, a), width=4)

    elif fx_type == "sweatdrop":
        dy = math.sin(t * 5.0) * 6 * scale
        s = 16 * scale
        d.polygon([(x, y + dy - s * 1.4), (x + s, y + dy + s * 0.2), (x, y + dy + s), (x - s, y + dy + s * 0.2)], fill=(122, 204, 252, 245), outline=ink, width=3)

    elif fx_type == "dots":
        r = 34 * scale
        d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 247, 240, 250), outline=ink, width=4)
        for dx in (-13 * scale, 0, 13 * scale):
            d.ellipse([x + dx - 4 * scale, y - 4 * scale, x + dx + 4 * scale, y + 4 * scale], fill=ink)

    canvas.alpha_composite(ov)


def apply_macro_eye_animation(canvas: Image.Image, t: float, local_t: float, eye_y_ratio: float = 0.47, tear_x_ratio: float = 0.30):
    """Adds subtle organic eyelid blink & rolling glistening teardrop on a macro close-up eye scene."""
    w, h = canvas.size
    # Blink curve once around local_t = 1.2s
    blink = 0.0
    if 1.05 <= local_t <= 1.27:
        blink = math.sin(((local_t - 1.05) / 0.22) * math.pi) ** 1.3

    if blink > 0.05:
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        ey = int(h * eye_y_ratio)
        lid_h = int(170 * blink)
        d.rectangle([0, ey - 165, w, ey - 165 + lid_h], fill=(238, 194, 158, int(235 * blink)))
        d.line([(0, ey - 165 + lid_h), (w, ey - 165 + lid_h)], fill=(28, 24, 28, int(245 * blink)), width=9)
        canvas.alpha_composite(ov)

    # Slow glistening teardrop rolling down cheek
    drop_p = max(0.0, min(1.0, (local_t - 0.35) / 2.2))
    if drop_p > 0.01:
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        tx = w * tear_x_ratio - math.sin(drop_p * math.pi) * 12
        ty = h * (eye_y_ratio + 0.06) + drop_p * (h * 0.19)
        r = 22
        d.polygon([(tx, ty - r * 1.7), (tx + r, ty + r * 0.2), (tx, ty + r), (tx - r, ty + r * 0.2)], fill=(125, 212, 255, 225))
        d.ellipse([tx - r * 0.95, ty - r * 0.25, tx + r * 0.95, ty + r * 1.25], fill=(125, 212, 255, 225), outline=(28, 26, 34, 210), width=4)
        d.ellipse([tx - r * 0.38, ty + r * 0.15, tx - r * 0.05, ty + r * 0.55], fill=(255, 255, 255, 225))
        canvas.alpha_composite(ov)


# ---------------------------------------------------------------------------
# HOOK BANNER (14.5% Y) & VOICE-GATED TORN-PAPER CAPTIONS (77.4% Y)
# ---------------------------------------------------------------------------
def draw_top_hook_banner(
    canvas: Image.Image,
    main_title: str,
    sub_tag: str = "",
    t: float = 0.0,
    alpha: float = 1.0,
    style: str = "tape",
):
    """Tilted yellow masking-tape or dark-navy hook pill anchored cleanly at 14.5% Y."""
    if not main_title or alpha <= 0.02:
        return
    w, h = canvas.size
    is_vert = h > w
    cy = int(h * (0.145 if is_vert else 0.11))
    sc_in = spring_pop(min(1.0, t / 0.32)) if t < 0.32 else 1.0

    f_size = int(w * (0.054 if is_vert else 0.032))
    font = load_font(f_size, style="banner")
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while f_size > 28:
        tb = dummy.textbbox((0, 0), main_title, font=font)
        if (tb[2] - tb[0]) <= int(w * 0.74):
            break
        f_size -= 3
        font = load_font(f_size, style="banner")
    tb = dummy.textbbox((0, 0), main_title, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]

    pad_x, pad_y = int(w * 0.048), int(th * 0.36)
    bw, bh = tw + pad_x * 2, th + pad_y * 2
    layer = Image.new("RGBA", (bw + 90, bh + 120), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ox, oy = 45, 58

    if style == "navy":
        ld.rounded_rectangle([ox + 5, oy + 8, ox + bw + 5, oy + bh + 8], radius=26, fill=(14, 16, 22, int(95 * alpha)))
        ld.rounded_rectangle([ox, oy, ox + bw, oy + bh], radius=26, fill=(29, 45, 68, int(246 * alpha)))
        txt_col = (252, 249, 242, int(255 * alpha))
        rot = 0.0
    else:
        rng = random.Random(101)
        pts = [(ox, oy), (ox + bw, oy)]
        for i in range(1, 7):
            pts.append((ox + bw + rng.randint(-8, 6), oy + int(bh * i / 7)))
        pts.extend([(ox + bw, oy + bh), (ox, oy + bh)])
        for i in range(6, 0, -1):
            pts.append((ox + rng.randint(-6, 8), oy + int(bh * i / 7)))
        ld.polygon([(px + 5, py + 8) for px, py in pts], fill=(20, 16, 12, int(90 * alpha)))
        ld.polygon(pts, fill=(246, 208, 66, int(246 * alpha)))
        txt_col = (24, 24, 28, int(255 * alpha))
        rot = -1.8

    ld.text((ox + (bw - tw) // 2 - tb[0], oy + (bh - th) // 2 - tb[1]), main_title, font=font, fill=txt_col)

    if sub_tag:
        sfont = load_font(int(f_size * 0.48), style="sub")
        sb = dummy.textbbox((0, 0), sub_tag, font=sfont)
        stw, sth = sb[2] - sb[0], sb[3] - sb[1]
        sbw, sbh = stw + 34, sth + 14
        sx = ox + (bw - sbw) // 2
        sy = oy - sbh + 4
        ld.rounded_rectangle([sx, sy, sx + sbw, sy + sbh], radius=8, fill=(28, 32, 42, int(245 * alpha)))
        ld.text((sx + 17 - sb[0], sy + 7 - sb[1]), sub_tag, font=sfont, fill=(252, 248, 240, int(255 * alpha)))

    if abs(rot) > 0.1:
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    if abs(sc_in - 1.0) > 0.01:
        layer = layer.resize((max(10, int(layer.width * sc_in)), max(10, int(layer.height * sc_in))), Image.Resampling.BILINEAR)

    canvas.alpha_composite(layer, dest=((w - layer.width) // 2, cy - layer.height // 2))


def draw_torn_paper_caption(
    canvas: Image.Image,
    words: List[str],
    highlight_words: List[str],
    cue_age: float = 0.25,
    cue_index: int = 0,
    y_ratio: float = 0.774,
):
    """
    Renders a single-line jagged torn-paper caption strip centered at 77.4% Y (y=1486px on 1080x1920)
    with spring pop-in, charcoal ink (#222026), and crimson power-word highlights (#C82828).
    """
    if not words:
        return
    w, h = canvas.size
    is_vert = h > w
    cy = int(h * (y_ratio if is_vert else 0.865))
    text = " ".join(words)

    max_text_w = int(w * (0.74 if is_vert else 0.70))
    f_size = int(w * (0.064 if is_vert else 0.036))
    font = load_font(f_size, style="caption")
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while f_size >= 34:
        tb = dummy.textbbox((0, 0), text, font=font)
        if (tb[2] - tb[0]) <= max_text_w:
            break
        f_size -= 3
        font = load_font(f_size, style="caption")

    tb = dummy.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pad_x = int(w * 0.052)
    pad_y = int(f_size * 0.34)
    box_w = min(int(w * 0.86), tw + pad_x * 2)
    box_h = th + pad_y * 2

    layer_w, layer_h = box_w + 70, box_h + 70
    layer = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0 = 35, 35
    x1, y1 = x0 + box_w, y0 + box_h

    masks = get_torn_masks()
    if masks:
        strip = masks[cue_index % len(masks)].resize((box_w + 24, box_h + 22), Image.Resampling.BILINEAR)
        # Drop shadow from mask alpha
        sh_a = strip.split()[3].filter(ImageFilter.GaussianBlur(radius=6.0)).point(lambda p: int(p * 0.42))
        sh = Image.new("RGBA", strip.size, (32, 24, 18, 0))
        sh.putalpha(sh_a)
        layer.alpha_composite(sh, dest=(x0 - 6, y0 - 2))
        layer.alpha_composite(strip, dest=(x0 - 12, y0 - 11))
    else:
        rng = random.Random(cue_index * 7919 + 17)
        pts = []
        for i in range(25):
            pts.append((x0 + box_w * i / 24.0, y0 + rng.uniform(-3.5, 3.5)))
        for i in range(1, 6):
            pts.append((x1 + rng.uniform(-8.0, 6.0), y0 + box_h * i / 6.0))
        for i in range(24, -1, -1):
            pts.append((x0 + box_w * i / 24.0, y1 + rng.uniform(-3.5, 3.5)))
        for i in range(5, 0, -1):
            pts.append((x0 + rng.uniform(-6.0, 8.0), y0 + box_h * i / 6.0))
        d.polygon([(px + 5, py + 8) for px, py in pts], fill=(30, 22, 16, 108))
        d.polygon(pts, fill=(250, 241, 220, 252))

    # Draw words with crimson highlights
    hl_norm = {hw.strip(".,!?—\"'").upper() for hw in highlight_words}
    sp_w = dummy.textlength(" ", font=font)
    total_w = sum(dummy.textlength(wd, font=font) for wd in words) + sp_w * max(0, len(words) - 1)
    cur_x = x0 + (box_w - total_w) * 0.5
    ty = y0 + (box_h - th) * 0.5 - tb[1]

    for wd in words:
        clean = wd.strip(".,!?—\"'").upper()
        col = (196, 38, 38, 255) if clean in hl_norm else (34, 32, 38, 255)
        d.text((cur_x, ty), wd, font=font, fill=col)
        cur_x += dummy.textlength(wd, font=font) + sp_w

    # Subtle alternating organic tilt + crisp spring pop-in
    tilt = 1.1 if (cue_index % 2 == 0) else -1.1
    layer = layer.rotate(tilt, resample=Image.BICUBIC, expand=True)
    if cue_age < 0.18:
        sc = 0.86 + 0.14 * spring_pop(cue_age / 0.18)
        layer = layer.resize((max(10, int(layer.width * sc)), max(10, int(layer.height * sc))), Image.Resampling.BILINEAR)

    canvas.alpha_composite(layer, dest=((w - layer.width) // 2, cy - layer.height // 2))


# ---------------------------------------------------------------------------
# VIDEO ENCODER, 12-FRAME QA SHEET & 4K COVER EXPORTER
# ---------------------------------------------------------------------------
class FFmpegVideoWriter:
    def __init__(self, out_mp4: str, w: int, h: int, audio_wav: str, fps: int = 30, crf: int = 19):
        os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
            "-i", audio_wav,
            "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart",
            out_mp4,
        ]
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def write_frame(self, pil_rgb: Image.Image):
        self.proc.stdin.write(pil_rgb.convert("RGB").tobytes())

    def close(self):
        if self.proc.stdin:
            self.proc.stdin.close()
        self.proc.wait()
        if self.proc.returncode != 0:
            raise RuntimeError(f"FFmpeg video encode failed (exit {self.proc.returncode})")


def mux_alternate_audio(video_mp4: str, audio_wav: str, out_mp4: str):
    """Instantly creates the second master (Full Master or SFX-Only) via stream-copy without re-encoding video."""
    cmd = [
        "ffmpeg", "-y",
        "-i", video_mp4, "-i", audio_wav,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart",
        out_mp4,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def build_qa_contact_sheet(frames: List[Tuple[str, Image.Image]], out_path: str, cols: int = 4, thumb_w: int = 360):
    """Creates a labeled 12-frame QA contact sheet for mandatory visual verification."""
    if not frames:
        return
    rows = int(math.ceil(len(frames) / float(cols)))
    fw, fh = frames[0][1].size
    thumb_h = int(round(thumb_w * (fh / float(fw))))
    pad, hdr = 14, 34
    sheet_w = cols * (thumb_w + pad) + pad
    sheet_h = rows * (thumb_h + hdr + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 22, 26))
    d = ImageDraw.Draw(sheet)
    font = load_font(20, style="sub")

    for idx, (label, img) in enumerate(frames):
        r, c = divmod(idx, cols)
        x = pad + c * (thumb_w + pad)
        y = pad + r * (thumb_h + hdr + pad)
        th = img.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(th, (x, y))
        d.rectangle([x, y + thumb_h, x + thumb_w, y + thumb_h + hdr], fill=(16, 15, 18))
        d.text((x + 8, y + thumb_h + 6), label, font=font, fill=(242, 236, 222))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.save(out_path, quality=92)
    return out_path
