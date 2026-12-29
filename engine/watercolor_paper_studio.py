#!/usr/bin/env python3
"""
watercolor_paper_studio.py (V4 — Authentic NamanRenders 1LMe8lTgAsM Heavy Paper Emboss + Word-by-Word Karaoke Captions)
Upgrades over V3:
  1. 3x chunkier, deeper tactile 3D cold-press watercolor paper relief bump map (coarse cotton dimples
     + medium grain + directional top-left lighting) + warm sepia/indigo vignette + radial glow —
     matching frame_hi_01.png, frame_hi_02.png, and frame_hi_03.png!
  2. TRUE word-by-word karaoke red highlighting on compact boiling white torn-paper caption strips
     (exact ref_seq_00s.jpg effect: EVERY word lights up #E51A1A red live as spoken, ZERO flicker!).
  3. Crisp comic speech pop callouts ("SHINCHAN!", "MOM!") matching contact_24.jpg Panel 12!
  4. Borderless chroma keying with clean green-spill removal & optional subtle 2.5D paper drop-shadow.
"""
import math
import os
import random
import re
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

STUDIO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(STUDIO_ROOT, "assets")

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}
_EMBOSS_CACHE: Dict[Tuple[int, int], Tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
_SHEET_CACHE: Dict[Tuple[str, int, int, int], List[Image.Image]] = {}


# ---------------------------------------------------------------------------
# FONTS & EASING
# ---------------------------------------------------------------------------
def load_font(size: int, style: str = "caption") -> ImageFont.FreeTypeFont:
    key = (style, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    fdir = os.path.join(ASSETS_DIR, "fonts")
    order = (
        ["Anton-Regular.ttf", "BarlowCondensed-ExtraBold.ttf", "BebasNeue-Regular.ttf"]
        if style in ("caption", "banner", "comic")
        else ["BarlowCondensed-Bold.ttf", "Anton-Regular.ttf"]
    )
    for fn in order:
        p = os.path.join(fdir, fn)
        if os.path.exists(p):
            f = ImageFont.truetype(p, size)
            _FONT_CACHE[key] = f
            return f
    return ImageFont.load_default()


def ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def spring_pop(u: float) -> float:
    u = max(0.0, min(1.0, u))
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    return 1.0 - math.exp(-7.5 * u) * math.cos(11.0 * u)


# ---------------------------------------------------------------------------
# 1. HEAVY 3D COLD-PRESS WATERCOLOR PAPER EMBOSS + WARM VIGNETTE (EXACT 1LMe8lTgAsM!)
# ---------------------------------------------------------------------------
def _get_watercolor_emboss_maps(w: int, h: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Generates a genuinely chunky, physical cold-press watercolor paper relief map matching
    frame_hi_01.png & frame_hi_03.png (large organic cotton paper dimples + tooth + sepia vignette).
    """
    key = (w, h)
    if key in _EMBOSS_CACHE:
        return _EMBOSS_CACHE[key]

    rng = np.random.default_rng(1080)
    # Chunkier multi-octave cold-press paper dimples (large ~12px pebbles + medium ~5px tooth + fine fiber)
    h_pebble = cv2.resize(
        rng.normal(0.0, 1.0, (max(8, h // 11), max(8, w // 11))).astype(np.float32),
        (w, h),
        interpolation=cv2.INTER_CUBIC,
    )
    h_coarse = cv2.resize(
        rng.normal(0.0, 1.0, (max(8, h // 5), max(8, w // 5))).astype(np.float32),
        (w, h),
        interpolation=cv2.INTER_CUBIC,
    )
    h_mid = cv2.resize(
        rng.normal(0.0, 1.0, (max(8, h // 2), max(8, w // 2))).astype(np.float32),
        (w, h),
        interpolation=cv2.INTER_LINEAR,
    )
    # Subtle horizontal + vertical handmade cotton deckle weave
    weave_x = cv2.resize(rng.normal(0.0, 0.35, (max(8, h // 3), max(8, w // 24))).astype(np.float32), (w, h))
    weave_y = cv2.resize(rng.normal(0.0, 0.35, (max(8, h // 24), max(8, w // 3))).astype(np.float32), (w, h))

    height = 0.44 * h_pebble + 0.34 * h_coarse + 0.14 * h_mid + 0.04 * weave_x + 0.04 * weave_y
    height = cv2.GaussianBlur(height, (3, 3), 0.9)

    # Strong directional top-left embossing light (gives real tactile 3D paper-grain shadows & highlights!)
    gx = cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=3)
    relief = -(gx * 0.74 + gy * 0.67)
    std = float(np.std(relief)) + 1e-6
    relief = np.clip(relief / (std * 2.4), -1.0, 1.0)

    # Subtle matte cotton paper tooth (low-contrast cream fiber variation)
    tooth = np.clip(height / (float(np.std(height)) * 3.0 + 1e-6), -1.0, 1.0)

    # Signature 1LMe8lTgAsM deep burnt-sepia outer corner vignette!
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rad = np.sqrt(((xx - w * 0.5) / (w * 0.50)) ** 2 + ((yy - h * 0.47) / (h * 0.52)) ** 2)
    vig_base = np.clip((rad - 0.46) / 0.74, 0.0, 1.0) ** 1.75

    _EMBOSS_CACHE[key] = (relief, tooth, vig_base)
    return relief, tooth, vig_base


# LEGACY v1 heavy emboss finish — DO NOT USE for new episodes (use toon_finish.finish). Captions/hook tape in this file ARE current.
def apply_watercolor_paper_finish(
    img_rgb: Image.Image,
    mood: str = "daylight",
    emboss_strength: float = 0.21,
    vignette_strength: Optional[float] = None,
    sun_bloom: Optional[Tuple[float, float, float, float]] = None,
    paper_boil_phase: int = 0,
) -> Image.Image:
    """
    Applies heavy tactile 1LMe8lTgAsM cold-press watercolor paper relief + matte paper warmth
    + optional radial spotlight + deep sepia/indigo outer vignette OVER the full composited frame!
    """
    arr = np.asarray(img_rgb.convert("RGB"), dtype=np.float32) / 255.0
    h, w = arr.shape[:2]
    relief, tooth, vig_base = _get_watercolor_emboss_maps(w, h)

    # Optional subtle stop-motion paper micro-shift (only 0..2px on boil frames if enabled)
    if paper_boil_phase:
        sx = (paper_boil_phase * 7) % 13
        sy = (paper_boil_phase * 11) % 13
        relief = np.roll(np.roll(relief, sy, axis=0), sx, axis=1)
        tooth = np.roll(np.roll(tooth, sy, axis=0), sx, axis=1)

    # 1. Strong tactile 3D directional paper emboss (multiplicative + bright paper-ridge highlight)
    bump = 1.0 + relief * emboss_strength + tooth * (emboss_strength * 0.18)
    out = arr * bump[:, :, None] + np.maximum(0.0, relief)[:, :, None] * (emboss_strength * 0.09)

    # 2. Optional warm sunlight / hallway lamp radial bloom
    if sun_bloom is not None:
        cx_r, cy_r, rad_r, inten = sun_bloom
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        dist = np.sqrt(((xx - w * cx_r) / (w * rad_r)) ** 2 + ((yy - h * cy_r) / (w * rad_r)) ** 2)
        glow = np.clip(1.0 - dist, 0.0, 1.0) ** 1.9 * inten
        warm_col = np.array([1.0, 0.94, 0.72], dtype=np.float32)
        out = out + glow[:, :, None] * warm_col[None, None, :] * (1.0 - out * 0.42)

    # 3. Signature NamanRenders warm sepia / midnight burnt edge vignette!
    if vignette_strength is None:
        vignette_strength = {
            "daylight": 0.46,
            "indoor": 0.50,
            "dusk": 0.52,
            "night": 0.58,
            "spotlight": 0.62,
        }.get(mood, 0.48)

    vig_tint = (
        np.array([0.08, 0.09, 0.18], dtype=np.float32)
        if mood in ("night", "dusk")
        else np.array([0.20, 0.14, 0.07], dtype=np.float32)
    )
    v_alpha = np.clip(vig_base * vignette_strength, 0.0, 0.80)[:, :, None]
    out = out * (1.0 - v_alpha) + vig_tint[None, None, :] * v_alpha * 0.30

    return Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), mode="RGB")


# ---------------------------------------------------------------------------
# 2. CLEAN BORDERLESS CHROMA-KEYING (ZERO WHITE STICKER RIM!)
# ---------------------------------------------------------------------------
def chroma_key_clean(pil_img: Image.Image, green_tol: int = 52) -> Image.Image:
    """
    Extracts hand-inked crayon-paper character parts cleanly from solid #00FF00 green
    with ZERO white sticker rim, zero enclosed green holes, and clean green-spill removal.
    """
    rgba = pil_img.convert("RGBA")
    arr = np.array(rgba, dtype=np.uint8)
    h, w = arr.shape[:2]
    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)

    green_excess = g - np.maximum(r, b)
    is_green_bg = (green_excess > green_tol) & (g > 105)

    corners = np.array([arr[2, 2, :3], arr[2, w - 3, :3], arr[h - 3, 2, :3], arr[h - 3, w - 3, :3]], dtype=np.float32)
    bg_ref = np.median(corners, axis=0)
    dist = np.linalg.norm(arr[:, :, :3].astype(np.float32) - bg_ref[None, None, :], axis=2)
    near_bg = ((dist < 76.0) | is_green_bg).astype(np.uint8)

    ff_mask = np.zeros((h + 2, w + 2), np.uint8)
    work = near_bg.copy()
    for sx, sy in [
        (0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1),
        (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2),
    ]:
        if work[sy, sx] == 1:
            cv2.floodFill(work, ff_mask, (sx, sy), 2)

    enclosed_green = (g > 140) & (r < 118) & (b < 118) & (green_excess > 45)
    bg_mask = (work == 2) | enclosed_green

    alpha = np.where(bg_mask, 0, 255).astype(np.uint8)
    num_lbl, labels, stats, _ = cv2.connectedComponentsWithStats(alpha, connectivity=8)
    if num_lbl > 2:
        max_area = int(np.max(stats[1:, cv2.CC_STAT_AREA]))
        for lbl in range(1, num_lbl):
            if stats[lbl, cv2.CC_STAT_AREA] < max(35, int(max_area * 0.005)):
                alpha[labels == lbl] = 0

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    alpha = cv2.erode(alpha, kernel, iterations=1)
    alpha_soft = cv2.GaussianBlur(alpha, (3, 3), 0.55)

    inner = cv2.erode(alpha, np.ones((9, 9), np.uint8), iterations=1)
    edge = (alpha_soft > 0) & (inner == 0)
    max_rb = np.maximum(r, b)
    despilled_g = np.where(edge & (g > max_rb), max_rb, g)
    arr[:, :, 1] = np.clip(despilled_g, 0, 255).astype(np.uint8)
    arr[:, :, 3] = alpha_soft
    return Image.fromarray(arr, mode="RGBA")


def extract_subcomponents(pil_rgba: Image.Image, min_area_frac: float = 0.02) -> List[Image.Image]:
    """Splits a single chroma-keyed quadrant containing 2-3 spaced parts into separate cropped RGBA cutouts sorted left->right."""
    arr = np.array(pil_rgba, dtype=np.uint8)
    mask = (arr[:, :, 3] > 40).astype(np.uint8)
    # Dilate slightly so thin disconnected strokes of the same prop/arm stay unified
    dil = cv2.dilate(mask, np.ones((15, 15), np.uint8), iterations=1)
    num_lbl, labels, stats, _ = cv2.connectedComponentsWithStats(dil, connectivity=8)
    total_fg = int(np.sum(mask))
    if total_fg < 100 or num_lbl <= 1:
        bbox = pil_rgba.split()[3].getbbox()
        return [pil_rgba.crop(bbox)] if bbox else [pil_rgba]

    parts = []
    for lbl in range(1, num_lbl):
        area = int(stats[lbl, cv2.CC_STAT_AREA])
        if area < max(400, int(total_fg * min_area_frac)):
            continue
        x, y, bw, bh, _ = stats[lbl]
        comp_mask = (labels[y : y + bh, x : x + bw] == lbl)
        sub = arr[y : y + bh, x : x + bw].copy()
        sub[:, :, 3] = np.where(comp_mask, sub[:, :, 3], 0)
        sub_img = Image.fromarray(sub, mode="RGBA")
        bb = sub_img.split()[3].getbbox()
        if bb:
            sub_img = sub_img.crop(bb)
        parts.append((x + bw * 0.5, y + bh * 0.5, sub_img))

    parts.sort(key=lambda it: (round(it[0] / 80.0), it[1]))
    return [p[2] for p in parts]


def chroma_key_magenta(pil_img: Image.Image, mag_tol: int = 50) -> Image.Image:
    """
    Extracts hand-inked crayon-paper character parts cleanly from solid #FF00FF magenta
    (ideal for characters wearing green clothing/cloaks like Dr. Doom!) with zero pink rim.
    """
    rgba = pil_img.convert("RGBA")
    arr = np.array(rgba, dtype=np.uint8)
    h, w = arr.shape[:2]
    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)

    mag_excess = np.minimum(r, b) - g
    is_mag_bg = (mag_excess > mag_tol) & (r > 130) & (b > 130)

    corners = np.array([arr[2, 2, :3], arr[2, w - 3, :3], arr[h - 3, 2, :3], arr[h - 3, w - 3, :3]], dtype=np.float32)
    bg_ref = np.median(corners, axis=0)
    dist = np.linalg.norm(arr[:, :, :3].astype(np.float32) - bg_ref[None, None, :], axis=2)
    near_bg = ((dist < 78.0) | is_mag_bg).astype(np.uint8)

    ff_mask = np.zeros((h + 2, w + 2), np.uint8)
    work = near_bg.copy()
    for sx, sy in [
        (0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1),
        (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2),
    ]:
        if work[sy, sx] == 1:
            cv2.floodFill(work, ff_mask, (sx, sy), 2)

    enclosed_mag = (r > 155) & (b > 155) & (g < 115) & (mag_excess > 48)
    bg_mask = (work == 2) | enclosed_mag

    alpha = np.where(bg_mask, 0, 255).astype(np.uint8)
    num_lbl, labels, stats, _ = cv2.connectedComponentsWithStats(alpha, connectivity=8)
    if num_lbl > 2:
        max_area = int(np.max(stats[1:, cv2.CC_STAT_AREA]))
        for lbl in range(1, num_lbl):
            if stats[lbl, cv2.CC_STAT_AREA] < max(35, int(max_area * 0.005)):
                alpha[labels == lbl] = 0

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    alpha = cv2.erode(alpha, kernel, iterations=1)
    alpha_soft = cv2.GaussianBlur(alpha, (3, 3), 0.55)

    # Despill magenta edges cleanly toward neutral/green channel
    inner = cv2.erode(alpha, np.ones((9, 9), np.uint8), iterations=1)
    edge = (alpha_soft > 0) & (inner == 0)
    despill = edge & (r > g + 25) & (b > g + 25)
    cap = np.clip(g + 16, 0, 255)
    arr[:, :, 0] = np.where(despill, np.minimum(r, cap), r).astype(np.uint8)
    arr[:, :, 2] = np.where(despill, np.minimum(b, cap), b).astype(np.uint8)
    arr[:, :, 3] = alpha_soft
    return Image.fromarray(arr, mode="RGBA")


def chroma_key_blue(pil_img: Image.Image, blue_tol: int = 50) -> Image.Image:
    """
    Extracts hand-inked crayon-paper character parts cleanly from solid #0000FF chroma blue
    (ideal for green-cloaked characters like Dr. Doom!) with zero blue rim.
    """
    rgba = pil_img.convert("RGBA")
    arr = np.array(rgba, dtype=np.uint8)
    h, w = arr.shape[:2]
    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)

    blue_excess = b - np.maximum(r, g)
    is_blue_bg = (blue_excess > blue_tol) & (b > 115)

    corners = np.array([arr[2, 2, :3], arr[2, w - 3, :3], arr[h - 3, 2, :3], arr[h - 3, w - 3, :3]], dtype=np.float32)
    bg_ref = np.median(corners, axis=0)
    dist = np.linalg.norm(arr[:, :, :3].astype(np.float32) - bg_ref[None, None, :], axis=2)
    near_bg = ((dist < 78.0) | is_blue_bg).astype(np.uint8)

    ff_mask = np.zeros((h + 2, w + 2), np.uint8)
    work = near_bg.copy()
    for sx, sy in [
        (0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1),
        (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2),
    ]:
        if work[sy, sx] == 1:
            cv2.floodFill(work, ff_mask, (sx, sy), 2)

    enclosed_blue = (b > 145) & (r < 115) & (g < 115) & (blue_excess > 48)
    bg_mask = (work == 2) | enclosed_blue

    alpha = np.where(bg_mask, 0, 255).astype(np.uint8)
    num_lbl, labels, stats, _ = cv2.connectedComponentsWithStats(alpha, connectivity=8)
    if num_lbl > 2:
        max_area = int(np.max(stats[1:, cv2.CC_STAT_AREA]))
        for lbl in range(1, num_lbl):
            if stats[lbl, cv2.CC_STAT_AREA] < max(35, int(max_area * 0.005)):
                alpha[labels == lbl] = 0

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    alpha = cv2.erode(alpha, kernel, iterations=1)
    alpha_soft = cv2.GaussianBlur(alpha, (3, 3), 0.55)

    inner = cv2.erode(alpha, np.ones((9, 9), np.uint8), iterations=1)
    edge = (alpha_soft > 0) & (inner == 0)
    max_rg = np.maximum(r, g)
    despilled_b = np.where(edge & (b > max_rg), max_rg, b)
    arr[:, :, 2] = np.clip(despilled_b, 0, 255).astype(np.uint8)
    arr[:, :, 3] = alpha_soft
    return Image.fromarray(arr, mode="RGBA")


def slice_quadrants_clean(
    sheet_path: str,
    rows: int = 2,
    cols: int = 2,
    pad_frac: float = 0.025,
    key_color: str = "green",
) -> List[Image.Image]:
    """Slices a 2x2 puppet kit sheet and chroma-keys each quadrant cleanly without resizing distortion."""
    img = Image.open(sheet_path).convert("RGBA")
    sw, sh = img.size
    cw, ch = sw / float(cols), sh / float(rows)
    out: List[Image.Image] = []
    key_fn = (
        chroma_key_magenta if key_color == "magenta"
        else (chroma_key_blue if key_color == "blue" else chroma_key_clean)
    )
    for r in range(rows):
        for c in range(cols):
            mx, my = int(cw * pad_frac), int(ch * pad_frac)
            x0, y0 = int(round(c * cw)) + mx, int(round(r * ch)) + my
            x1, y1 = int(round((c + 1) * cw)) - mx, int(round((r + 1) * ch)) - my
            keyed = key_fn(img.crop((x0, y0, x1, y1)))
            bb = keyed.split()[3].getbbox()
            if bb:
                keyed = keyed.crop(bb)
            out.append(keyed)
    return out


# ---------------------------------------------------------------------------
# 3. EXACT 1LMe8lTgAsM WORD-BY-WORD KARAOKE TORN-PAPER CAPTIONS + HOOK TAPE + COMIC POP
# ---------------------------------------------------------------------------
def build_karaoke_cues(raw_words: List[Dict], max_words_per_strip: int = 3) -> List[Dict]:
    """
    Converts Whisper word-level timestamps into crisp NamanRenders 2-3 word torn-paper caption strips
    where EVERY single word tracks its exact (start, end) for LIVE word-by-word red karaoke highlight!
    Automatically merges hyphenated Whisper tokens (e.g., 'Shin' + '-Chan' -> 'SHINCHAN',
    'five' + '-year' + '-old' -> 'FIVE-YEAR-OLD').
    """
    merged: List[Dict] = []
    for w in raw_words:
        txt = str(w["word"]).strip()
        if not txt:
            continue
        st, en = float(w["start"]), float(w["end"])
        if merged and txt.startswith("-"):
            prev = merged[-1]
            # Merge 'Shin' + '-Chan' -> 'Shinchan', keep hyphen on 'five-year-old' / '32-year'
            if prev["text"].lower() == "shin" and txt.lower().startswith("-chan"):
                prev["text"] = "SHINCHAN" + txt[5:]
            else:
                prev["text"] = prev["text"] + txt
            prev["end"] = max(prev["end"], en)
        else:
            merged.append({"text": txt, "start": st, "end": en})

    # Normalize clean uppercase display text
    for m in merged:
        m["text"] = m["text"].upper()

    cues: List[Dict] = []
    buf: List[Dict] = []
    for item in merged:
        # Flush before big sentence pause (>0.42s) or if buffer full / too wide
        if buf:
            gap = item["start"] - buf[-1]["end"]
            last_tok = buf[-1]["text"]
            is_title_abbr = last_tok in ("MR.", "MRS.", "MS.", "DR.", "ST.", "JR.", "SR.")
            prev_ends_sent = (last_tok[-1] in ".?!") and not is_title_abbr
            prev_clause = (last_tok[-1] == ",") and (gap > 0.16)
            cur_chars = sum(len(x["text"]) for x in buf) + len(item["text"])
            if prev_ends_sent or prev_clause or gap > 0.36 or len(buf) >= max_words_per_strip or cur_chars > 17:
                cues.append({
                    "start": buf[0]["start"],
                    "end": buf[-1]["end"],
                    "items": buf,
                })
                buf = []
        buf.append(item)
    if buf:
        cues.append({"start": buf[0]["start"], "end": buf[-1]["end"], "items": buf})

    # Extend each cue smoothly up to next cue (capped at +0.26s) so captions NEVER blink out mid-sentence!
    for i, c in enumerate(cues):
        nxt_start = cues[i + 1]["start"] if i + 1 < len(cues) else c["end"] + 0.35
        c["display_end"] = min(nxt_start - 0.01, c["end"] + 0.28)
    return cues


def draw_naman_hook_tape(
    canvas: Image.Image,
    text: str,
    t: float = 0.0,
    alpha: float = 1.0,
):
    """Exact 1LMe8lTgAsM bright yellow tilted masking-tape hook bar at 11.2% Y."""
    if not text or alpha <= 0.02:
        return
    w, h = canvas.size
    cy = int(h * 0.112)
    sc_in = spring_pop(min(1.0, t / 0.26)) if t < 0.26 else 1.0

    f_size = int(w * 0.056)
    font = load_font(f_size, style="banner")
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while f_size > 28:
        tb = dummy.textbbox((0, 0), text, font=font)
        if (tb[2] - tb[0]) <= int(w * 0.78):
            break
        f_size -= 3
        font = load_font(f_size, style="banner")
    tb = dummy.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]

    pad_x, pad_y = int(w * 0.044), int(th * 0.34)
    bw, bh = tw + pad_x * 2, th + pad_y * 2
    layer = Image.new("RGBA", (bw + 64, bh + 64), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ox, oy = 32, 32

    rng = random.Random(77)
    pts = [(ox, oy), (ox + bw, oy)]
    for i in range(1, 7):
        pts.append((ox + bw + rng.randint(-7, 5), oy + int(bh * i / 7)))
    pts.extend([(ox + bw, oy + bh), (ox, oy + bh)])
    for i in range(6, 0, -1):
        pts.append((ox + rng.randint(-5, 7), oy + int(bh * i / 7)))

    ld.polygon([(px + 4, py + 7) for px, py in pts], fill=(24, 18, 12, int(92 * alpha)))
    ld.polygon(pts, fill=(249, 217, 68, int(250 * alpha)))
    ld.text((ox + (bw - tw) // 2 - tb[0], oy + (bh - th) // 2 - tb[1]), text, font=font, fill=(18, 16, 20, int(255 * alpha)))

    layer = layer.rotate(-1.2, resample=Image.BICUBIC, expand=True)
    if abs(sc_in - 1.0) > 0.01:
        layer = layer.resize((max(10, int(layer.width * sc_in)), max(10, int(layer.height * sc_in))), Image.Resampling.BILINEAR)
    canvas.alpha_composite(layer, dest=((w - layer.width) // 2, cy - layer.height // 2))


def draw_karaoke_naman_caption(
    canvas: Image.Image,
    items: List[Dict],
    t: float,
    cue_start: float,
    cue_index: int = 0,
    y_ratio: float = 0.748,
):
    """
    EXACT 1LMe8lTgAsM (ref_seq_00s.jpg) torn-paper karaoke caption strip:
      - Compact pure-white jagged physical torn-paper rectangle with subtle 8fps handmade boil
      - Crisp dark blurred drop shadow
      - Bold black Anton uppercase words where the CURRENTLY SPOKEN WORD lights up #E51A1A red live!
      - Punchy spring scale pop-in on strip onset, NEVER flickers out mid-sentence!
    """
    if not items:
        return
    w, h = canvas.size
    cy = int(h * y_ratio)
    words = [it["text"] for it in items]
    text = " ".join(words)

    # Determine the active spoken word index right now at timestamp t!
    active_wi = 0
    for idx, it in enumerate(items):
        if t >= it["start"] - 0.03:
            active_wi = idx

    max_text_w = int(w * 0.72)
    f_size = int(w * 0.068)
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
    pad_x = int(w * 0.038)
    pad_y = int(f_size * 0.26)
    box_w = min(int(w * 0.85), tw + pad_x * 2)
    box_h = th + pad_y * 2

    lw_c, lh_c = box_w + 64, box_h + 64
    layer = Image.new("RGBA", (lw_c, lh_c), (0, 0, 0, 0))
    x0, y0 = 32, 32
    x1, y1 = x0 + box_w, y0 + box_h

    # Subtle 8fps physical stop-motion torn-paper edge boil (feels genuinely tactile!)
    boil_step = int(math.floor(t * 8.0)) % 3
    rng = random.Random(cue_index * 4999 + boil_step * 97 + 31)
    pts = []
    n_top = max(16, box_w // 17)
    for i in range(n_top + 1):
        pts.append((x0 + box_w * i / float(n_top), y0 + rng.uniform(-4.2, 4.2)))
    n_side = max(7, box_h // 13)
    for i in range(1, n_side):
        pts.append((x1 + rng.uniform(-7.5, 6.0), y0 + box_h * i / float(n_side)))
    for i in range(n_top, -1, -1):
        pts.append((x0 + box_w * i / float(n_top), y1 + rng.uniform(-4.2, 4.2)))
    for i in range(n_side - 1, 0, -1):
        pts.append((x0 + rng.uniform(-6.0, 7.5), y0 + box_h * i / float(n_side)))

    # Crisp deep paper drop shadow matching frame_hi_01.png!
    sh = Image.new("RGBA", (lw_c, lh_c), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.polygon([(px + 6, py + 11) for px, py in pts], fill=(14, 10, 6, 165))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=6.5))
    layer.alpha_composite(sh)

    d = ImageDraw.Draw(layer)
    d.polygon(pts, fill=(251, 249, 243, 255))

    sp_w = dummy.textlength(" ", font=font)
    total_w = sum(dummy.textlength(wd, font=font) for wd in words) + sp_w * max(0, len(words) - 1)
    cur_x = x0 + (box_w - total_w) * 0.5
    ty = y0 + (box_h - th) * 0.5 - tb[1]

    for wi, wd in enumerate(words):
        col = (229, 22, 22, 255) if wi == active_wi else (16, 16, 18, 255)
        d.text((cur_x, ty), wd, font=font, fill=col)
        cur_x += dummy.textlength(wd, font=font) + sp_w

    cue_age = max(0.0, t - cue_start)
    if cue_age < 0.16:
        sc = 0.80 + 0.20 * spring_pop(cue_age / 0.16)
        layer = layer.resize((max(10, int(layer.width * sc)), max(10, int(layer.height * sc))), Image.Resampling.BILINEAR)

    canvas.alpha_composite(layer, dest=((w - layer.width) // 2, cy - layer.height // 2))


# ---------------------------------------------------------------------------
# v3 captions + hook tape (opt-in via Director(look="v3")). Calibrated against @iamnamang frames:
#   - torn strip is STABLE per cue (no 8 fps edge buzz), slight per-cue tilt, real paper tooth
#   - sits at ~75.6% Y, soft drop shadow, scale+fade pop on entry
#   - hook = textured masking tape with optional small red category tag ("SPOILER: DOOMSDAY")
# ---------------------------------------------------------------------------
_PAPER_TILE: Dict[Tuple[int, int], np.ndarray] = {}


def _paper_tile(w: int, h: int, seed: int = 5) -> np.ndarray:
    key = (w, h, seed)
    if key not in _PAPER_TILE:
        rng = np.random.default_rng(seed)
        a = cv2.resize(rng.normal(0, 1, (max(4, h // 3), max(4, w // 3))).astype(np.float32), (w, h))
        b = cv2.resize(rng.normal(0, 1, (max(4, h // 9), max(4, w // 9))).astype(np.float32), (w, h))
        n = 0.6 * a + 0.4 * b
        gx = cv2.Sobel(n, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(n, cv2.CV_32F, 0, 1, ksize=3)
        rel = -(gx + gy)
        _PAPER_TILE[key] = np.clip(rel / (np.std(rel) * 3 + 1e-6), -1, 1).astype(np.float32)
    return _PAPER_TILE[key]


def _torn_poly(x0, y0, box_w, box_h, rng, amp_tb=3.4, amp_lr=6.5):
    x1, y1 = x0 + box_w, y0 + box_h
    pts = []
    n_top = max(18, box_w // 14)
    for i in range(n_top + 1):
        pts.append((x0 + box_w * i / float(n_top), y0 + rng.uniform(-amp_tb, amp_tb)))
    n_side = max(7, box_h // 10)
    for i in range(1, n_side):
        pts.append((x1 + rng.uniform(-amp_lr, amp_lr * 0.8), y0 + box_h * i / float(n_side)))
    for i in range(n_top, -1, -1):
        pts.append((x0 + box_w * i / float(n_top), y1 + rng.uniform(-amp_tb, amp_tb)))
    for i in range(n_side - 1, 0, -1):
        pts.append((x0 + rng.uniform(-amp_lr * 0.8, amp_lr), y0 + box_h * i / float(n_side)))
    return pts


def _texture_paper_layer(layer: Image.Image, mask_poly, base=(250, 247, 240), strength=10.0, seed=5):
    arr = np.asarray(layer).astype(np.float32)
    m = Image.new("L", layer.size, 0)
    ImageDraw.Draw(m).polygon(mask_poly, fill=255)
    m = np.asarray(m).astype(np.float32) / 255.0
    tile = _paper_tile(layer.width, layer.height, seed)
    for c in range(3):
        arr[:, :, c] = np.where(m > 0, base[c] + tile * strength, arr[:, :, c])
    arr[:, :, 3] = np.maximum(arr[:, :, 3], m * 255)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def draw_karaoke_caption_v3(
    canvas: Image.Image,
    items: List[Dict],
    t: float,
    cue_start: float,
    cue_index: int = 0,
    y_ratio: float = 0.756,
):
    if not items:
        return
    w, h = canvas.size
    cy = int(h * y_ratio)
    words = [it["text"] for it in items]
    text = " ".join(words)
    active_wi = 0
    for idx, it in enumerate(items):
        if t >= it["start"] - 0.03:
            active_wi = idx
    single = len(words) == 1
    max_text_w = int(w * 0.70)
    f_size = int(w * (0.080 if single else 0.070))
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
    pad_x, pad_y = int(w * 0.036), int(f_size * 0.30)
    box_w, box_h = min(int(w * 0.86), tw + pad_x * 2), th + pad_y * 2
    lw_c, lh_c = box_w + 80, box_h + 80
    x0, y0 = 40, 36
    rng = random.Random(cue_index * 7919 + 13)          # stable per cue: no edge buzz
    pts = _torn_poly(x0, y0, box_w, box_h, rng)
    layer = Image.new("RGBA", (lw_c, lh_c), (0, 0, 0, 0))
    sh = Image.new("RGBA", (lw_c, lh_c), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(px + 5, py + 9) for px, py in pts], fill=(20, 12, 6, 150))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=7)))
    paper = Image.new("RGBA", (lw_c, lh_c), (0, 0, 0, 0))
    ImageDraw.Draw(paper).polygon(pts, fill=(252, 250, 245, 255))
    layer.alpha_composite(paper)
    d = ImageDraw.Draw(layer)
    # clean subtle paper rim (no gritty bumpy noise)
    d.line(pts + [pts[0]], fill=(224, 218, 208, 140), width=2)
    sp_w = dummy.textlength(" ", font=font)
    total_w = sum(dummy.textlength(wd, font=font) for wd in words) + sp_w * max(0, len(words) - 1)
    cur_x = x0 + (box_w - total_w) * 0.5
    ty = y0 + (box_h - th) * 0.5 - tb[1]
    for wi, wd in enumerate(words):
        col = (226, 24, 24, 255) if wi == active_wi else (18, 16, 18, 255)
        d.text((cur_x, ty), wd, font=font, fill=col)
        cur_x += dummy.textlength(wd, font=font) + sp_w
    tilt = rng.uniform(-1.4, 1.4)
    layer = layer.rotate(tilt, resample=Image.BICUBIC, expand=True)
    age = max(0.0, t - cue_start)
    if age < 0.10:
        u = age / 0.10
        sc = 0.80 + 0.20 * spring_pop(u)
        layer = layer.resize((max(10, int(layer.width * sc)), max(10, int(layer.height * sc))), Image.Resampling.BILINEAR)
        a = np.asarray(layer).copy()
        a[:, :, 3] = (a[:, :, 3].astype(np.float32) * min(1.0, 0.45 + u)).astype(np.uint8)
        layer = Image.fromarray(a, "RGBA")
    canvas.alpha_composite(layer, dest=((w - layer.width) // 2, cy - layer.height // 2))


def draw_hook_tape_v3(canvas: Image.Image, text: str, t: float = 0.0, alpha: float = 1.0, tag: str = ""):
    if not text or alpha <= 0.02:
        return
    w, h = canvas.size
    cy = int(h * 0.118)
    sc_in = spring_pop(min(1.0, t / 0.26)) if t < 0.26 else 1.0
    f_size = int(w * 0.060)
    font = load_font(f_size, style="banner")
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while f_size > 28:
        tb = dummy.textbbox((0, 0), text, font=font)
        if (tb[2] - tb[0]) <= int(w * 0.74):
            break
        f_size -= 3
        font = load_font(f_size, style="banner")
    tb = dummy.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pad_x, pad_y = int(w * 0.040), int(th * 0.42)
    bw, bh = tw + pad_x * 2, th + pad_y * 2
    tag_h = 0
    tfont = None
    if tag:
        tfont = load_font(int(w * 0.024), style="banner")
        ttb = dummy.textbbox((0, 0), tag, font=tfont)
        tag_w, tag_h = (ttb[2] - ttb[0]) + 28, (ttb[3] - ttb[1]) + 16
    layer = Image.new("RGBA", (bw + 80, bh + tag_h + 90), (0, 0, 0, 0))
    ox, oy = 40, 40 + tag_h
    rng = random.Random(77)
    pts = _torn_poly(ox, oy, bw, bh, rng, amp_tb=1.6, amp_lr=7.0)
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(px + 4, py + 7) for px, py in pts], fill=(24, 16, 8, int(110 * alpha)))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    tape = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(tape).polygon(pts, fill=(249, 217, 68, 252))
    layer.alpha_composite(tape)
    d = ImageDraw.Draw(layer)
    d.text((ox + (bw - tw) // 2 - tb[0], oy + (bh - th) // 2 - tb[1]), text, font=font, fill=(20, 16, 18, 255))
    if tag and tfont is not None:
        tx0 = ox + (bw - tag_w) // 2
        ty0 = oy - tag_h + 6
        d.rectangle((tx0, ty0, tx0 + tag_w, ty0 + tag_h - 4), fill=(206, 38, 34, 255))
        ttb = dummy.textbbox((0, 0), tag, font=tfont)
        d.text((tx0 + 14 - ttb[0], ty0 + 6 - ttb[1]), tag, font=tfont, fill=(255, 246, 232, 255))
    if alpha < 0.999:
        a = np.asarray(layer).copy()
        a[:, :, 3] = (a[:, :, 3].astype(np.float32) * alpha).astype(np.uint8)
        layer = Image.fromarray(a, "RGBA")
    layer = layer.rotate(-1.6, resample=Image.BICUBIC, expand=True)
    if abs(sc_in - 1.0) > 0.01:
        layer = layer.resize((max(10, int(layer.width * sc_in)), max(10, int(layer.height * sc_in))), Image.Resampling.BILINEAR)
    canvas.alpha_composite(layer, dest=((w - layer.width) // 2, cy - layer.height // 2))


def draw_speech_bubble(canvas: Image.Image, text: str, cx: float, cy: float, age: float, duration: float = 1.2,
                       tail=(-40, 70)):
    """Small white comic speech bubble with tail ('CHHEE!', 'Daddy?') - pops in, holds, fades."""
    if age < 0.0 or age > duration:
        return
    fade = 1.0 if age < duration - 0.2 else max(0.0, (duration - age) / 0.2)
    sc = 0.4 + 0.6 * spring_pop(min(1.0, age / 0.2))
    font = load_font(68, style="comic")
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tb = dummy.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    bw, bh = tw + 56, th + 40
    pad = 30 + max(abs(tail[0]), abs(tail[1]))
    layer = Image.new("RGBA", (bw + pad * 2, bh + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0 = pad, pad
    a8 = int(255 * fade)
    cxl, cyl = x0 + bw / 2, y0 + bh / 2
    tip = (cxl + tail[0], cyl + bh / 2 + tail[1] - 20)
    d.polygon([(cxl - 22, cyl + bh / 2 - 6), (cxl + 14, cyl + bh / 2 - 6), tip], fill=(40, 28, 22, a8))
    d.ellipse((x0 - 4, y0 - 4, x0 + bw + 4, y0 + bh + 4), fill=(40, 28, 22, a8))
    d.polygon([(cxl - 16, cyl + bh / 2 - 8), (cxl + 8, cyl + bh / 2 - 8), (tip[0] + 3, tip[1] - 8)], fill=(255, 252, 244, a8))
    d.ellipse((x0, y0, x0 + bw, y0 + bh), fill=(255, 252, 244, a8))
    d.text((x0 + (bw - tw) / 2 - tb[0], y0 + (bh - th) / 2 - tb[1]), text, font=font, fill=(206, 34, 30, a8))
    nw, nh = max(8, int(layer.width * sc)), max(8, int(layer.height * sc))
    layer = layer.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas.alpha_composite(layer, dest=(int(cx - nw / 2), int(cy - nh / 2)))


def draw_naman_caption(
    canvas: Image.Image,
    words: List[str],
    highlight_words: List[str],
    cue_age: float = 0.25,
    cue_index: int = 0,
    y_ratio: float = 0.748,
):
    """Static-highlight wrapper (used for 4K cover poster)."""
    hl_set = {hw.strip(".,!?").upper() for hw in highlight_words}
    items = [{"text": wd.upper(), "start": 0.0 if wd.strip(".,!?").upper() in hl_set else 99.0} for wd in words]
    # Find index of highlighted word cleanly
    hl_idx = 0
    for i, wd in enumerate(words):
        if wd.strip(".,!?").upper() in hl_set:
            hl_idx = i
            break
    items = [{"text": wd.upper(), "start": 0.0 if i <= hl_idx else 99.0} for i, wd in enumerate(words)]
    draw_karaoke_naman_caption(canvas, items, t=0.5, cue_start=0.5 - cue_age, cue_index=cue_index, y_ratio=y_ratio)


def draw_comic_callout(
    canvas: Image.Image,
    text: str,
    cx: float,
    cy: float,
    age: float,
    duration: float = 1.4,
    angle: float = -4.0,
):
    """Exact 1LMe8lTgAsM Panel 12 ('DORAEMON!') bold white-outlined comic shout text pop!"""
    if age < 0.0 or age > duration:
        return
    fade_out = 1.0 if age < duration - 0.25 else max(0.0, (duration - age) / 0.25)
    sc = (0.35 + 0.65 * spring_pop(min(1.0, age / 0.22)))
    font = load_font(76, style="comic")
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tb = dummy.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pad = 28
    layer = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tx, ty = pad - tb[0], pad - tb[1]
    # Crisp thick dark outline + cream-white bold fill matching 'DORAEMON!' pop
    a_int = int(255 * fade_out)
    for ox in range(-5, 6):
        for oy in range(-5, 6):
            if ox * ox + oy * oy <= 28:
                d.text((tx + ox, ty + oy), text, font=font, fill=(28, 22, 18, a_int))
    d.text((tx, ty), text, font=font, fill=(255, 250, 232, a_int))
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    nw = max(8, int(round(layer.width * sc)))
    nh = max(8, int(round(layer.height * sc)))
    layer = layer.resize((nw, nh), Image.Resampling.BILINEAR)
    canvas.alpha_composite(layer, dest=(int(round(cx - nw * 0.5)), int(round(cy - nh * 0.5))))
