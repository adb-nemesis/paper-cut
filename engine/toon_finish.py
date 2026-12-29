#!/usr/bin/env python3
"""
toon_finish.py — LIGHT reference-matched picture finish.

The reference look is: clean cel art + soft warm bloom/haze + brown corner vignette +
a barely-there paper grain. (NOT the old heavy 0.20 emboss that made characters look
printed into wallpaper.)
"""
from __future__ import annotations

import os
from typing import Dict

import cv2
import numpy as np

_TEX: Dict[tuple, np.ndarray] = {}
_VIG: Dict[tuple, np.ndarray] = {}
TEX_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "textures",
                        "paper_grain_warm_4k.png")


def _grain(w: int, h: int) -> np.ndarray:
    key = (w, h)
    if key not in _TEX:
        g = None
        if os.path.exists(TEX_PATH):
            im = cv2.imread(TEX_PATH, cv2.IMREAD_GRAYSCALE)
            if im is not None:
                im = cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255.0
                hp = im - cv2.GaussianBlur(im, (0, 0), 2.5)
                g = hp / (np.std(hp) + 1e-6)
        if g is None:
            rng = np.random.default_rng(7)
            n = rng.normal(0, 1, (h // 2, w // 2)).astype(np.float32)
            g = cv2.resize(cv2.GaussianBlur(n, (0, 0), 0.8), (w, h))
            g /= np.std(g) + 1e-6
        _TEX[key] = g.astype(np.float32)
    return _TEX[key]


def _vignette(w: int, h: int) -> np.ndarray:
    key = (w, h)
    if key not in _VIG:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (x / w - 0.5) * 2.0
        ny = (y / h - 0.5) * 2.0
        d = np.sqrt((nx * 0.95) ** 2 + (ny * 0.82) ** 2)
        v = np.clip((d - 0.55) / 0.75, 0, 1) ** 1.6
        top = np.clip((0.10 - y / h) / 0.10, 0, 1) ** 1.5 * 0.45
        _VIG[key] = np.clip(v + top, 0, 1).astype(np.float32)
    return _VIG[key]


_WARP: Dict[tuple, tuple] = {}


def _wobble_maps(w: int, h: int, amp: float):
    """Static smooth displacement so vector lines read hand-inked (not CAD-perfect)."""
    key = (w, h, amp)
    if key not in _WARP:
        rng = np.random.default_rng(21)
        s = max(1, w // 270)
        nx = cv2.GaussianBlur(rng.normal(0, 1, (h // s, w // s)).astype(np.float32), (0, 0), 6)
        ny = cv2.GaussianBlur(rng.normal(0, 1, (h // s, w // s)).astype(np.float32), (0, 0), 6)
        nx = cv2.resize(nx / (np.std(nx) + 1e-6), (w, h)) * amp * (w / 1080)
        ny = cv2.resize(ny / (np.std(ny) + 1e-6), (w, h)) * amp * (w / 1080)
        gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        _WARP[key] = (gx + nx, gy + ny)
    return _WARP[key]


def finish(rgb: np.ndarray, tod: str = "day", flashback: float = 0.0, t: float = 0.0,
           bloom: float = 0.34, haze: float = 0.12, vignette: float = 0.34, grain: float = 0.03,
           wobble: float = 1.3, soften: float = 0.55) -> np.ndarray:
    h, w = rgb.shape[:2]
    if wobble > 0:
        mx, my = _wobble_maps(w, h, wobble)
        rgb = cv2.remap(rgb, mx, my, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img = rgb.astype(np.float32) / 255.0
    if soften > 0:
        img = cv2.GaussianBlur(img, (0, 0), soften * (w / 1080))
    small = cv2.resize(img, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    # soft warm bloom on highlights (the reference's dreamy glow)
    hi = np.clip((small - 0.58) / 0.42, 0, 1) * small
    bl = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 10), (w, h), interpolation=cv2.INTER_LINEAR)
    warm = np.array([1.0, 0.93, 0.80], np.float32) if tod != "night" else np.array([0.85, 0.9, 1.0], np.float32)
    img = 1.0 - (1.0 - img) * (1.0 - np.clip(bl * warm * bloom, 0, 1))
    # haze
    hz = cv2.resize(cv2.GaussianBlur(small, (0, 0), 5), (w, h), interpolation=cv2.INTER_LINEAR)
    img = img * (1 - haze) + hz * haze
    # flashback: warm sepia memory + soft edges + gentle flicker
    if flashback > 0.01:
        gray = img @ np.array([0.30, 0.59, 0.11], np.float32)
        sep = np.stack([gray * 1.08, gray * 0.95, gray * 0.76], axis=2)
        img = img * (1 - 0.62 * flashback) + np.clip(sep, 0, 1) * 0.62 * flashback
        img *= 1.0 + 0.018 * np.sin(t * 37.0) * flashback
    # brown vignette
    v = _vignette(w, h)[:, :, None]
    tint = np.array([0.36, 0.22, 0.12], np.float32) if tod != "night" else np.array([0.14, 0.12, 0.26], np.float32)
    vs = vignette + 0.18 * flashback
    img = img * (1 - v * vs) + tint * (v * vs) * 0.35
    # barely-there paper tooth
    img *= 1.0 + _grain(w, h)[:, :, None] * grain
    return np.clip(img * 255.0 + 0.5, 0, 255).astype(np.uint8)


# ===========================================================================
# v3 "Naman-grade" finish (opt-in via Director(look="v3")). Calibrated side-by-side against
# @iamnamang 1LMe8lTgAsM @12s (same night room as our 006): embossed cold-press paper over
# EVERYTHING (screen-fixed, never boils), watercolor mottling, lifted pastel tone, warm haze.
# ===========================================================================
_RELIEF: Dict[tuple, tuple] = {}
PAPER_CELL = 6.0   # cold-press dimple size in stage px (calibrated vs real reference frame: hp-median 11.0 vs 10.1)


def _paper_v3(w: int, h: int):
    key = (w, h, PAPER_CELL)
    if key in _RELIEF:
        return _RELIEF[key]
    rng = np.random.default_rng(1337)
    s = w / 1080.0

    def octave(cell: float) -> np.ndarray:
        gh, gw = max(8, int(h / (cell * s))), max(8, int(w / (cell * s)))
        return cv2.resize(rng.normal(0, 1, (gh, gw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)

    # cold-press dimples (~9 px pebbles) + tooth + fibre, lit from top-left -> relief in [-1, 1]
    height = 0.55 * octave(PAPER_CELL) + 0.30 * octave(PAPER_CELL / 2) + 0.15 * octave(2.0)
    height = cv2.GaussianBlur(height, (0, 0), 0.8 * s)
    gx = cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=3)
    relief = -(gx * 0.72 + gy * 0.69)
    relief = np.clip(relief / (np.std(relief) * 2.6 + 1e-6), -1, 1).astype(np.float32)
    # low-frequency watercolor wash mottling (pigment pooling), per-channel so it tints slightly
    mott = cv2.GaussianBlur(octave(60.0), (0, 0), 18 * s)
    mott = (mott / (np.std(mott) * 3.0 + 1e-6)).astype(np.float32)[:, :, None]
    # pigment granulation: tiny dark specks that collect in the dimples
    gran = np.clip(-height / (np.std(height) * 2.2 + 1e-6), 0, 1).astype(np.float32) ** 2
    # vignette: corners + a heavier floor-edge burn (reference darkens bottom ~15%)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = (xx / w - 0.5) * 2, (yy / h - 0.46) * 2
    vig = np.clip((np.sqrt((nx * 0.92) ** 2 + (ny * 0.80) ** 2) - 0.50) / 0.80, 0, 1) ** 1.5
    vig = np.clip(vig + np.clip((yy / h - 0.86) / 0.14, 0, 1) ** 2 * 0.35, 0, 1).astype(np.float32)
    _RELIEF[key] = (relief, mott, gran, vig)
    return _RELIEF[key]


def finish_v3(rgb: np.ndarray, tod: str = "day", flashback: float = 0.0, t: float = 0.0,
              paper: float = 0.30, mottle: float = 0.035, lift: float = 0.025, sat: float = 0.98,
              bloom: float = 0.30, haze: float = 0.07, vignette: float = 0.42, wobble: float = 1.3,
              soften: float = 0.3) -> np.ndarray:
    h, w = rgb.shape[:2]
    if wobble > 0:
        mx, my = _wobble_maps(w, h, wobble)
        rgb = cv2.remap(rgb, mx, my, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img = rgb.astype(np.float32) / 255.0
    if soften > 0:
        img = cv2.GaussianBlur(img, (0, 0), soften * (w / 1080))
    night = tod == "night"
    relief, mott, gran, vig = _paper_v3(w, h)
    # 1) tone: lifted pastel blacks + gentle desaturation + warm (or lilac at night) cast
    lum = img @ np.array([0.30, 0.59, 0.11], np.float32)
    img = lum[:, :, None] + (img - lum[:, :, None]) * sat
    cast = np.array([0.86, 0.80, 0.94], np.float32) if night else np.array([1.0, 0.90, 0.76], np.float32)
    img = img * (1 - lift) + cast * lift
    # 2) bloom + haze
    small = cv2.resize(img, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    hi = np.clip((small - 0.55) / 0.45, 0, 1) * small
    bl = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 11), (w, h), interpolation=cv2.INTER_LINEAR)
    warm = np.array([0.88, 0.90, 1.0], np.float32) if night else np.array([1.0, 0.92, 0.78], np.float32)
    img = 1.0 - (1.0 - img) * (1.0 - np.clip(bl * warm * bloom, 0, 1))
    hz = cv2.resize(cv2.GaussianBlur(small, (0, 0), 6), (w, h), interpolation=cv2.INTER_LINEAR)
    img = img * (1 - haze) + hz * haze
    # 3) flashback sepia
    if flashback > 0.01:
        gray = img @ np.array([0.30, 0.59, 0.11], np.float32)
        sep = np.stack([gray * 1.08, gray * 0.95, gray * 0.76], axis=2)
        img = img * (1 - 0.62 * flashback) + np.clip(sep, 0, 1) * 0.62 * flashback
        img *= 1.0 + 0.018 * np.sin(t * 37.0) * flashback
    # 4) watercolor mottling + granulation
    img *= 1.0 + mott * mottle
    img *= 1.0 - gran[:, :, None] * (paper * 0.35)
    # 5) embossed cold-press paper (multiplicative shade + highlight on ridges), strongest in mid-tones
    mid = 0.55 + 0.45 * (1.0 - np.abs(img.mean(axis=2, keepdims=True) - 0.55) / 0.55)
    img = img * (1.0 + relief[:, :, None] * paper * mid) + np.maximum(relief, 0)[:, :, None] * paper * 0.18
    # 6) vignette
    tint = np.array([0.30, 0.22, 0.30], np.float32) if night else np.array([0.38, 0.22, 0.10], np.float32)
    vs = vignette + 0.18 * flashback
    v = vig[:, :, None] * vs
    img = img * (1 - v) + tint * v * 0.30
    return np.clip(img * 255.0 + 0.5, 0, 255).astype(np.uint8)
