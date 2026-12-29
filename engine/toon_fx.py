#!/usr/bin/env python3
"""
toon_fx.py — SHARED acting helpers + minimal story VFX (locked look; reuse, don't re-invent per episode).

Everything here was proven in the gold-standard episode 006. Episodes import from this module so
effects look identical across episodes. Add new helpers here (not in episode files) once they are
reusable, then run engine/toon_regress.py.
"""
from __future__ import annotations

import math
import random
from typing import Callable, Optional, Sequence, Tuple

import watercolor_paper_studio as wps
from toon_cast import draw_chabudai, draw_dorayaki, draw_plate, draw_time_tv
from toon_rig import Key, cairo, clamp, ease_out_back, ellipse, fill_ink, hexc, line, stroke


# ---------------------------------------------------------------------------
# acting key helpers
# ---------------------------------------------------------------------------
def K(t, pose=None, expr=None, dur=0.18, ease="inout", gait=None, **o) -> Key:
    """Shorthand key. Timing vocabulary: hits dur=0.08 ease='cubic'; pops ease='back';
    emotional shifts dur=0.18-0.35; walks gait='walk' ease='linear' dur>=1.0."""
    return Key(t, pose=pose, expr=expr, o=o, dur=dur, ease=ease, gait=gait)


def beat_pumps(times: Sequence[float], ready: str = "rps_ready", pump: str = "rps_pump", hold: float = 0.17):
    """Rhythmic beat (fist pumps, counting, chewing): pump on each word, settle back after `hold`."""
    ks = []
    for tt in times:
        ks.append(K(tt, pump, dur=0.08, ease="cubic"))
        ks.append(K(tt + hold, ready, dur=0.10))
    return ks


rps_pumps = beat_pumps  # backwards-compatible name used by episode 006


def look(head_turn: float, pupil_x: float, pupil_y: float = 0.0) -> dict:
    """Gaze dict in SCREEN terms (+x = screen right). Always aim eyes at what the character attends to."""
    return dict(head_turn=head_turn, pupil_x=pupil_x, pupil_y=pupil_y)


# ---------------------------------------------------------------------------
# set dressing props (z between actors and foreground)
# ---------------------------------------------------------------------------
def table_prop(pos: Tuple[float, float] = (540, 1392), item: Optional[Callable] = None,
               item_until: float = 1e9, item_from: float = -1e9, plate: bool = True):
    """Low round table (chabudai) + plate + optional item drawn on the plate while item_from<=t<item_until.
    Seat characters at baseline y≈1500 so the table top hides their legs and laps."""
    item = item if item is not None else (lambda ctx: draw_dorayaki(ctx, 1.2))

    def fn(ctx, t):
        ctx.save()
        ctx.translate(*pos)
        draw_chabudai(ctx, 1.0)
        ctx.translate(0, -12)
        if plate:
            draw_plate(ctx, 0.9)
        if item_from <= t < item_until:
            ctx.translate(0, -14)
            item(ctx)
        ctx.restore()
    return fn


# ---------------------------------------------------------------------------
# minimal VFX (use ONLY where the story calls for it)
# ---------------------------------------------------------------------------
def sparkle(x, y, t0, size=26, dur=0.6, col=(1.0, 0.95, 0.6)):
    """Three 4-point stars popping. Never place on a face."""
    def fn(ctx, t):
        age = t - t0
        if not (0 <= age < dur):
            return
        u = age / dur
        s = size * math.sin(u * math.pi)
        for dx, dy, sc in ((0, 0, 1.0), (-38, 22, 0.55), (34, -26, 0.6)):
            cx, cy, r = x + dx, y + dy, s * sc
            ctx.move_to(cx, cy - r)
            ctx.curve_to(cx, cy, cx, cy, cx + r * 0.75, cy)
            ctx.curve_to(cx, cy, cx, cy, cx, cy + r)
            ctx.curve_to(cx, cy, cx, cy, cx - r * 0.75, cy)
            ctx.curve_to(cx, cy, cx, cy, cx, cy - r)
            ctx.close_path()
            fill_ink(ctx, col, lw=2.2, alpha=1 - u * 0.3)
    return fn


def crumbs(x, y, t0, dur=0.55, n=10, seed=5, col="#B4652A"):
    """Ballistic crumbs/debris when something breaks. Origin = the breaking hands, not the face."""
    rnd = random.Random(seed)
    parts = [(rnd.uniform(-1, 1) * 220, -rnd.uniform(120, 320), rnd.uniform(4, 8)) for _ in range(n)]

    def fn(ctx, t):
        age = t - t0
        if not (0 <= age < dur):
            return
        for vx, vy, r in parts:
            ellipse(ctx, x + vx * age, y + vy * age + 900 * age * age, r, r)
            fill_ink(ctx, hexc(col), lw=1.6, alpha=1 - age / dur)
    return fn


def tv_glow(pos_fn, t_on, strength=0.55, col=(0.75, 0.9, 1.0)):
    """Flickering screen light (gadget/TV/phone) cast over the scene from pos_fn(t)."""
    def fn(ctx, t):
        if t < t_on:
            return
        a = clamp((t - t_on) / 0.4) * strength * (0.92 + 0.08 * math.sin(t * 23))
        x, y = pos_fn(t)
        g = cairo.RadialGradient(x, y, 20, x, y, 520)
        g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
        g.add_color_stop_rgba(1, col[0], col[1], col[2], 0.0)
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
    return fn


def warm_sun(strength=0.35, center=(560, 560)):
    """Warm window light for day/sunset scenes (0.26-0.32 typical)."""
    def fn(ctx, t):
        g = cairo.RadialGradient(center[0], center[1], 40, center[0], center[1], 1300)
        g.add_color_stop_rgba(0, 1.0, 0.78, 0.45, strength)
        g.add_color_stop_rgba(1, 1.0, 0.78, 0.45, 0.0)
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
    return fn


def exclaim(x, y, t0, dur=0.9, size=1.0):
    """Hand-drawn red '!' shock mark beside a head (stage space) for freeze/realization beats."""
    def fn(ctx, t):
        age = t - t0
        if not (0 < age < dur):
            return
        k = max(0.02, min(1.0, age / 0.1) * size)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(0.18)
        ctx.scale(k, k)
        ctx.move_to(-14, -90)
        ctx.line_to(14, -90)
        ctx.line_to(7, -10)
        ctx.line_to(-7, -10)
        ctx.close_path()
        fill_ink(ctx, hexc("#E6312B"), lw=4.0)
        ellipse(ctx, 0, 14, 11, 11)
        fill_ink(ctx, hexc("#E6312B"), lw=4.0)
        ctx.restore()
    return fn


def callout(text, cx, cy, t0, dur=1.1, angle=-6):
    """Comic shout word (screen space, max 1-2 per episode: 'ROCK!', 'DORAEMON!')."""
    def fn(rgba, t):
        wps.draw_comic_callout(rgba, text, cx=cx, cy=cy, age=t - t0, duration=dur, angle=angle)
    return fn


# ---------------------------------------------------------------------------
# memory screen: a gadget/TV whose screen shows a tiny acted character (flashback lead-in)
# ---------------------------------------------------------------------------
class MemoryTV:
    """Registers PROPS[name_off] / PROPS[name_on]; the 'on' screen shows `char` in pose/expr.
    Add `(0, tv.clock)` to the shot's props so the tiny screen character animates."""

    def __init__(self, props: dict, char, pose: str = "sit", expr: str = "wail", scale: float = 0.17,
                 name_off: str = "time_tv", name_on: str = "time_tv_on"):
        self.char, self.pose, self.expr, self.scale = char, pose, expr, scale
        self.t = 0.0
        props[name_off] = lambda ctx: draw_time_tv(ctx, 0.9, glow=0.15)
        props[name_on] = lambda ctx: draw_time_tv(ctx, 0.9, glow=1.0, screen_fn=self._screen)

    def clock(self, ctx, t):
        self.t = t

    def _screen(self, ctx, x, y, ww, hh):
        g = cairo.LinearGradient(0, y, 0, y + hh)
        g.add_color_stop_rgb(0, 0.98, 0.86, 0.62)
        g.add_color_stop_rgb(1, 0.86, 0.66, 0.42)
        ctx.rectangle(x, y, ww, hh)
        ctx.set_source(g)
        ctx.fill()
        c = self.char
        st = dict(c.defaults)
        st.update(c.poses[self.pose])
        st.update(c.exprs[self.expr])
        st.update(x=x + ww / 2, y=y + hh - 6, s=self.scale, t=self.t, breath=0.0, eye_open=1.0)
        c.draw(ctx, st)


# ---------------------------------------------------------------------------
# additional minimal story VFX (Tom & Jerry, Mr. Bean, Dr. Doom)
# ---------------------------------------------------------------------------
def rain_overlay(strength: float = 0.45, count: int = 44, seed: int = 7):
    """Subtle diagonal cartoon rain streaks for rainy night scenes."""
    rnd = random.Random(seed)
    drops = [(rnd.uniform(0, 1200), rnd.uniform(0, 1920), rnd.uniform(42, 74), rnd.uniform(1100, 1650))
             for _ in range(count)]

    def fn(ctx, t):
        ctx.save()
        for x0, y0, L, spd in drops:
            y = (y0 + t * spd) % 2040 - 60
            x = (x0 - t * spd * 0.24) % 1200 - 60
            ctx.move_to(x, y)
            ctx.line_to(x - L * 0.24, y + L)
            ctx.set_source_rgba(0.75, 0.88, 1.0, strength)
            ctx.set_line_width(2.6)
            ctx.stroke()
        ctx.restore()
    return fn


def snow_overlay(count: int = 34, seed: int = 11):
    """Gentle drifting cartoon snowflakes (Latveria winter scenes)."""
    rnd = random.Random(seed)
    flakes = [(rnd.uniform(0, 1080), rnd.uniform(0, 1920), rnd.uniform(3.5, 8.0),
               rnd.uniform(75, 165), rnd.uniform(0, 6.28)) for _ in range(count)]

    def fn(ctx, t):
        ctx.save()
        for x0, y0, r, spd, ph in flakes:
            y = (y0 + t * spd) % 1980 - 30
            x = (x0 + math.sin(t * 1.8 + ph) * 36) % 1080
            ellipse(ctx, x, y, r, r)
            ctx.set_source_rgba(1.0, 1.0, 1.0, 0.85)
            ctx.fill()
        ctx.restore()
    return fn


def bump_stars(x, y, t0, dur: float = 1.6):
    """Classic 3 cartoon yellow stars orbiting above a bumped head."""
    def fn(ctx, t):
        age = t - t0
        if not (0 <= age < dur):
            return
        a = min(1.0, age / 0.15) * min(1.0, (dur - age) / 0.25)
        for k in range(3):
            ang = age * 4.5 + k * (2 * math.pi / 3)
            sx = x + math.cos(ang) * 74
            sy = y + math.sin(ang) * 20
            r = 16
            ctx.move_to(sx, sy - r)
            ctx.curve_to(sx, sy, sx, sy, sx + r * 0.78, sy)
            ctx.curve_to(sx, sy, sx, sy, sx, sy + r)
            ctx.curve_to(sx, sy, sx, sy, sx - r * 0.78, sy)
            ctx.curve_to(sx, sy, sx, sy, sx, sy - r)
            ctx.close_path()
            fill_ink(ctx, hexc("#FCD638"), lw=2.2, alpha=a)
    return fn


def light_beam(x: float = 540, top_w: float = 120, bot_w: float = 360, t_on: float = 0.0, t_off: float = 1e9):
    """Iconic heavenly spotlight beam dropping Mr. Bean onto the London street."""
    def fn(ctx, t):
        if not (t_on <= t <= t_off):
            return
        fade = clamp((t - t_on) / 0.4) * clamp((t_off - t) / 0.4)
        ctx.save()
        ctx.move_to(x - top_w / 2, -20)
        ctx.line_to(x + top_w / 2, -20)
        ctx.line_to(x + bot_w / 2, 1520)
        ctx.line_to(x - bot_w / 2, 1520)
        ctx.close_path()
        g = cairo.LinearGradient(0, 0, 0, 1520)
        g.add_color_stop_rgba(0.0, 0.92, 0.96, 1.0, 0.78 * fade)
        g.add_color_stop_rgba(0.85, 0.86, 0.94, 1.0, 0.42 * fade)
        g.add_color_stop_rgba(1.0, 0.86, 0.94, 1.0, 0.0)
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(g)
        ctx.fill()
        ellipse(ctx, x, 1500, bot_w * 0.48, 46)
        ctx.set_source_rgba(0.92, 0.96, 1.0, 0.48 * fade)
        ctx.fill()
        ctx.restore()
    return fn


def candle_glow(x: float, y: float, t_on: float = -1e9, t_off: float = 1e9, strength: float = 0.48):
    """Warm flickering golden glow around a lit birthday candle."""
    def fn(ctx, t):
        if not (t_on <= t < t_off):
            return
        flk = 0.92 + 0.08 * math.sin(t * 19.0)
        g = cairo.RadialGradient(x, y, 16, x, y, 520)
        g.add_color_stop_rgba(0.0, 1.0, 0.84, 0.42, strength * flk)
        g.add_color_stop_rgba(1.0, 1.0, 0.72, 0.28, 0.0)
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
    return fn


def green_lightning(x0, y0, x1, y1, t0, dur: float = 0.65, seed: int = 3):
    """Crisp cartoon emerald lightning arc (Dr. Doom power beat)."""
    def fn(ctx, t):
        age = t - t0
        if not (0 <= age < dur):
            return
        rnd = random.Random(seed + int(t * 12))
        pts = [(x0, y0)]
        for k in range(1, 6):
            u = k / 6.0
            pts.append((x0 + (x1 - x0) * u + rnd.uniform(-42, 42), y0 + (y1 - y0) * u + rnd.uniform(-34, 34)))
        pts.append((x1, y1))
        a = min(1.0, (dur - age) / 0.15)
        ctx.save()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(0.28, 0.92, 0.48, 0.55 * a)
        ctx.set_line_width(22)
        ctx.stroke_preserve()
        ctx.set_source_rgba(0.90, 1.0, 0.92, 0.96 * a)
        ctx.set_line_width(7)
        ctx.stroke()
        ctx.restore()
    return fn


def flash_boom(t0, dur: float = 0.55, col=(0.82, 1.0, 0.84)):
    """Explosion flash fading cleanly out (Victor's lab accident)."""
    def fn(ctx, t):
        age = t - t0
        if not (0 <= age < dur):
            return
        a = (1.0 - age / dur) ** 1.4
        ctx.save()
        ctx.set_source_rgba(col[0], col[1], col[2], min(0.95, a))
        ctx.paint()
        ctx.restore()
    return fn


def steam_puff(x, y, t0, dur: float = 1.2, seed: int = 9):
    """Rising white steam puffs when pressing the hot iron mask onto skin."""
    rnd = random.Random(seed)
    puffs = [(rnd.uniform(-55, 55), rnd.uniform(0, 0.35), rnd.uniform(18, 34)) for _ in range(7)]

    def fn(ctx, t):
        age = t - t0
        if not (0 <= age < dur):
            return
        for dx, delay, r in puffs:
            la = age - delay
            if la <= 0:
                continue
            u = clamp(la / (dur - delay))
            px = x + dx * (1 + u * 0.6)
            py = y - u * 180
            ellipse(ctx, px, py, r * (0.6 + u * 0.8), r * (0.6 + u * 0.8))
            ctx.set_source_rgba(0.96, 0.96, 0.98, (1 - u) * 0.72)
            ctx.fill()
    return fn


# ===========================================================================
# v3 "Naman-grade" micro-FX + staging helpers (all drawn in STAGE space unless noted)
# Verified against real @iamnamang frames: PiP memory cards, nameplates/signs, citation tags,
# doorbell sound arcs, shock ticks, airplane crossing the sky, floor litter, foreground occluders.
# ===========================================================================
import numpy as _np
from PIL import Image as _Image, ImageDraw as _ImageDraw

_TXT_CACHE: dict = {}


def _text_surface(text: str, size: int, col=(30, 22, 18), style: str = "caption"):
    """Render text with our TTF fonts via PIL -> cairo surface (cached)."""
    key = (text, size, col, style)
    if key in _TXT_CACHE:
        return _TXT_CACHE[key]
    font = wps.load_font(size, style=style)
    d = _ImageDraw.Draw(_Image.new("RGBA", (4, 4)))
    tb = d.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0] + 8, tb[3] - tb[1] + 8
    im = _Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    _ImageDraw.Draw(im).text((4 - tb[0], 4 - tb[1]), text, font=font, fill=tuple(col) + (255,))
    a = _np.asarray(im).astype(_np.float32)
    al = a[:, :, 3:4] / 255.0
    bgra = _np.concatenate([a[:, :, [2, 1, 0]] * al, a[:, :, 3:4]], axis=2).astype(_np.uint8)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, tw, th)
    dst = _np.frombuffer(surf.get_data(), dtype=_np.uint8).reshape(th, surf.get_stride() // 4, 4)
    dst[:, :tw] = bgra
    surf.mark_dirty()
    _TXT_CACHE[key] = (surf, tw, th)
    return _TXT_CACHE[key]


def draw_text(ctx, text, cx, cy, size=40, col=(30, 22, 18), style="caption", rot=0.0):
    surf, tw, th = _text_surface(text, size, col, style)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(rot))
    ctx.set_source_surface(surf, -tw / 2, -th / 2)
    ctx.paint()
    ctx.restore()


def _pop(age: float, dur: float = 0.22) -> float:
    return ease_out_back(clamp(age / dur)) if age < dur else 1.0


def sign_plate(text, x, y, w=150, h=46, col="#F6EED8", ink_col=(40, 30, 24), size=26, rot=0.0,
               t_from=-1e9, t_to=1e9):
    """Diegetic in-world nameplate / label ('KAZAMA', 'WARD 3', 'CLASS'). Use as a bg_layer or prop."""
    def fn(ctx, t):
        if not (t_from <= t < t_to):
            return
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(math.radians(rot))
        ctx.rectangle(-w / 2 + 4, -h / 2 + 5, w, h)
        ctx.set_source_rgba(0, 0, 0, 0.18)
        ctx.fill()
        ctx.rectangle(-w / 2, -h / 2, w, h)
        fill_ink(ctx, hexc(col), lw=3.0)
        ctx.restore()
        draw_text(ctx, text, x, y, size=size, col=ink_col, rot=rot)
    return fn


def citation_tag(text, x=210, y=330, t0=0.0, dur=99.0, size=28):
    """Small yellow source tag pinned top-left ('IRON MAN #17 · 2013'). STAGE space; add to overlays."""
    def fn(ctx, t):
        age = t - t0
        if not (0 <= age < dur):
            return
        k = max(0.02, _pop(age))
        surf, tw, th = _text_surface(text, size, (24, 18, 14), "banner")
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(k, k)
        ctx.rotate(math.radians(-2))
        ctx.rectangle(-tw / 2 - 14, -th / 2 - 6, tw + 28, th + 12)
        fill_ink(ctx, hexc("#F7D646"), lw=2.6)
        ctx.set_source_surface(surf, -tw / 2, -th / 2)
        ctx.paint()
        ctx.restore()
    return fn


def polaroid_card(content, cx, cy, t0, t1, w=430, h=380, tilt=-6.0, caption="", sepia=True):
    """Picture-in-picture memory/flashback card that pops over the live scene (reference: callback cards).
    content(ctx, x, y, w, h, t) draws inside the photo window (use mini_scene(...))."""
    def fn(ctx, t):
        age = t - t0
        if not (0 <= age < t1 - t0):
            return
        out = clamp((t1 - t) / 0.18)
        k = max(0.02, _pop(age)) * (0.7 + 0.3 * out)
        bob = math.sin(age * 2.2) * 4
        ctx.save()
        ctx.translate(cx, cy + bob)
        ctx.rotate(math.radians(tilt))
        ctx.scale(k, k)
        pw, ph = w + 36, h + (90 if caption else 40)
        ctx.rectangle(-pw / 2 + 10, -ph / 2 + 14, pw, ph)
        ctx.set_source_rgba(0.1, 0.06, 0.04, 0.28 * out)
        ctx.fill()
        ctx.rectangle(-pw / 2, -ph / 2, pw, ph)
        fill_ink(ctx, (0.99, 0.98, 0.95), lw=3.0, alpha=out)
        x0, y0 = -w / 2, -ph / 2 + 18
        ctx.save()
        ctx.rectangle(x0, y0, w, h)
        ctx.clip()
        ctx.push_group()
        content(ctx, x0, y0, w, h, t)
        if sepia:
            ctx.set_operator(cairo.OPERATOR_ATOP)
            ctx.set_source_rgba(0.85, 0.66, 0.40, 0.30)
            ctx.paint()
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(out)
        ctx.restore()
        ctx.rectangle(x0, y0, w, h)
        stroke(ctx, lw=2.4, alpha=out)
        # tape strip
        ctx.save()
        ctx.rotate(math.radians(4))
        ctx.rectangle(-60, -ph / 2 - 18, 120, 36)
        ctx.set_source_rgba(0.96, 0.88, 0.55, 0.85 * out)
        ctx.fill()
        ctx.restore()
        ctx.restore()
        if caption:
            draw_text(ctx, caption, cx, cy + bob + ph / 2 * k - 34 * k, size=int(30 * k) or 1, col=(60, 44, 36), rot=tilt)
    return fn


def mini_scene(char, pose="stand", expr="happy", bg=("#F9E2B4", "#E8B884"), scale=0.42, dx=0.0, extra=None, **o):
    """Content fn for polaroid_card: gradient backdrop (bg=None to skip) + a tiny acted character in it."""
    def content(ctx, x, y, w, h, t):
        if bg:
            g = cairo.LinearGradient(0, y, 0, y + h)
            g.add_color_stop_rgb(0, *hexc(bg[0]))
            g.add_color_stop_rgb(1, *hexc(bg[1]))
            ctx.rectangle(x, y, w, h)
            ctx.set_source(g)
            ctx.fill()
        if extra:
            extra(ctx, x, y, w, h, t)
        st = dict(char.defaults)
        if pose:
            st.update(char.poses[pose])
        if expr:
            st.update(char.exprs[expr])
        st.update(dict(x=x + w / 2 + dx, y=y + h - 14, s=scale, t=t, breath=0.0, eye_open=1.0))
        st.update(o)
        char.draw(ctx, st)
    return content


def shock_ticks(x, y, t0, dur=0.7, r=70, n=7, col="#2A1E18"):
    """Hand-drawn radial shock ticks above a head (realisation beat)."""
    def fn(ctx, t):
        age = t - t0
        if not (0 <= age < dur):
            return
        k = _pop(age, 0.12)
        a = clamp((dur - age) / 0.2)
        for i in range(n):
            ang = math.pi * (1.1 + 0.8 * i / (n - 1))
            r0, r1 = r * k, (r + 34 + (8 if i % 2 else 0)) * k
            line(ctx, x + math.cos(ang) * r0, y + math.sin(ang) * r0, x + math.cos(ang) * r1,
                 y + math.sin(ang) * r1, lw=5.0, col=hexc(col), alpha=a)
    return fn


def sound_rings(x, y, t0, dur=0.9, n=3, side=1, col="#3A2A22"):
    """Doorbell / knock / phone sound-wave arcs emanating to one side."""
    def fn(ctx, t):
        age = t - t0
        if not (0 <= age < dur):
            return
        for i in range(n):
            u = (age * 2.2 - i * 0.22)
            if not (0 <= u <= 1):
                continue
            rr = 18 + u * 46
            ctx.new_sub_path()
            a0 = -0.7 if side > 0 else math.pi - 0.7
            ctx.arc(x, y, rr, a0, a0 + 1.4)
            stroke(ctx, lw=4.0, col=hexc(col), alpha=1 - u)
    return fn


def drop_bounce(draw_prop, x, y_from, y_to, t0, dur=0.55, rot_from=-30, rot_to=0, t_end=1e9):
    """Prop falls, bounces once, settles (with contact shadow). draw_prop(ctx) at origin. Stays until t_end."""
    def fn(ctx, t):
        if t < t0 or t >= t_end:
            return
        u = clamp((t - t0) / dur)
        if u < 0.6:
            v = (u / 0.6) ** 2
            yy = y_from + (y_to - y_from) * v
        else:
            b = (u - 0.6) / 0.4
            yy = y_to - math.sin(b * math.pi) * (y_to - y_from) * 0.12
        rot = rot_from + (rot_to - rot_from) * ease_out_back(u)
        sk = 0.5 + 0.5 * clamp(1 - (y_to - yy) / 300)
        ctx.save()
        ctx.translate(x, y_to + 8)
        ctx.scale(60 * sk, 12 * sk)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.set_source_rgba(0.15, 0.09, 0.06, 0.25)
        ctx.fill()
        ctx.restore()
        ctx.save()
        ctx.translate(x, yy)
        ctx.rotate(math.radians(rot))
        draw_prop(ctx)
        ctx.restore()
    return fn


def plane_cross(y=360, t0=0.0, dur=3.0, x_from=-120, x_to=1200, s=1.0):
    """Tiny airplane + contrail crossing the sky (bg_layer; reference: 'dad is abroad' beat)."""
    def fn(ctx, t):
        u = (t - t0) / dur
        if not (0 <= u <= 1):
            return
        x = x_from + (x_to - x_from) * u
        yy = y - u * 40
        sgn = 1 if x_to > x_from else -1
        g = cairo.LinearGradient(x, yy, x - sgn * 380, yy + 20)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.85)
        g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
        ctx.move_to(x - sgn * 20 * s, yy + 4)
        ctx.line_to(x - sgn * 380 * s, yy + 24)
        ctx.set_source(g)
        ctx.set_line_width(7 * s)
        ctx.stroke()
        ctx.save()
        ctx.translate(x, yy)
        ctx.scale(sgn * s, s)
        ellipse(ctx, 0, 0, 34, 9)
        fill_ink(ctx, (0.97, 0.97, 0.98), lw=2.4)
        ctx.move_to(-4, 0)
        ctx.line_to(-16, 22)
        ctx.line_to(2, 22)
        ctx.line_to(12, 0)
        ctx.close_path()
        fill_ink(ctx, hexc("#D94A3C"), lw=2.2)
        ctx.move_to(-30, -2)
        ctx.line_to(-38, -18)
        ctx.line_to(-26, -18)
        ctx.line_to(-20, -4)
        ctx.close_path()
        fill_ink(ctx, hexc("#D94A3C"), lw=2.2)
        ctx.restore()
    return fn


def floor_litter(region=(60, 1180, 1020, 1880), n=10, seed=4, kind="paper", tod="day"):
    """Static scattered floor details (paper scraps / pebbles / leaves / toy blocks). Reference floors are
    never empty: tiny props make the set feel lived-in. Add as a bg_layer."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = region
    items = [(rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(-40, 40), rnd.uniform(0.8, 1.25), rnd.random())
             for _ in range(n)]
    dim = 0.55 if tod == "night" else 1.0

    def fn(ctx, t):
        for x, y, rot, s, r in items:
            ctx.save()
            ctx.translate(x, y)
            ctx.rotate(math.radians(rot))
            sc = s * (0.6 + 0.6 * (y - y0) / max(1, y1 - y0))   # perspective: nearer = bigger
            ctx.scale(sc, sc)
            if kind == "paper":
                ctx.rectangle(-22, -9, 44, 18)
                fill_ink(ctx, tuple(c * dim for c in (0.97, 0.95, 0.90)), lw=1.8)
                line(ctx, -14, -2, 12, -2, lw=1.4, col=(0.6, 0.55, 0.5), alpha=0.6)
            elif kind == "pebble":
                ellipse(ctx, 0, 0, 12, 7)
                fill_ink(ctx, tuple(c * dim for c in (0.62, 0.58, 0.55)), lw=1.8)
            elif kind == "leaf":
                ellipse(ctx, 0, 0, 14, 6)
                fill_ink(ctx, tuple(c * dim for c in ((0.42, 0.66, 0.30) if r > 0.4 else (0.80, 0.56, 0.22))), lw=1.8)
            elif kind == "toys":
                ctx.rectangle(-12, -12, 24, 24)
                cols = [(0.90, 0.30, 0.30), (0.30, 0.55, 0.90), (0.95, 0.80, 0.25), (0.40, 0.75, 0.40)]
                fill_ink(ctx, tuple(c * dim for c in cols[int(r * 4) % 4]), lw=2.0)
            ctx.restore()
    return fn


def sun_disk(x=820, y=330, r=70, strength=0.55, col=(1.0, 0.92, 0.62)):
    """Glowing sun with big soft halo (reference outdoor/sunset plates). bg_layer, before actors."""
    def fn(ctx, t):
        g = cairo.RadialGradient(x, y, r * 0.8, x, y, r * 6)
        g.add_color_stop_rgba(0, col[0], col[1], col[2], strength)
        g.add_color_stop_rgba(1, col[0], col[1], col[2], 0.0)
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
        ellipse(ctx, x, y, r, r)
        ctx.set_source_rgba(1.0, 0.97, 0.85, 0.95)
        ctx.fill()
    return fn


def light_shafts(x0=330, x1=790, y0=300, length=1500, slant=380, strength=0.16, n=4):
    """Soft diagonal sunbeams spilling from a window across the room (overlay)."""
    def fn(ctx, t):
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        for i in range(n):
            a = x0 + (x1 - x0) * i / max(1, n - 1)
            wdt = (x1 - x0) / n * 0.55
            ctx.move_to(a, y0)
            ctx.line_to(a + wdt, y0)
            ctx.line_to(a + wdt + slant, y0 + length)
            ctx.line_to(a + slant - wdt * 0.6, y0 + length)
            ctx.close_path()
            g = cairo.LinearGradient(0, y0, 0, y0 + length)
            flick = 0.85 + 0.15 * math.sin(t * 0.9 + i)
            g.add_color_stop_rgba(0, 1.0, 0.92, 0.70, strength * flick)
            g.add_color_stop_rgba(1, 1.0, 0.92, 0.70, 0.0)
            ctx.set_source(g)
            ctx.fill()
        ctx.restore()
    return fn


# ---- foreground occluders (use as Shot.fg_layers=[(parallax, fn)], parallax 1.15-1.4) ----
def fg_doorframe(side="left", x=None, col="#8A5A34", tod="day", w=150, t_from=-1e9, t_to=1e9):
    """Peeking-through-a-doorway framing: thick door jamb + wall edge in the foreground."""
    dim = 0.55 if tod == "night" else 1.0
    c = tuple(v * dim for v in hexc(col))
    wall = tuple(v * dim for v in hexc("#EAD7B0"))

    def fn(ctx, t):
        if not (t_from <= t < t_to):
            return
        xx = x if x is not None else (0 if side == "left" else 1080 - w)
        wx = xx - 260 if side == "left" else xx + w
        ctx.rectangle(wx, -200, 260 + 4, 2400)
        fill_ink(ctx, wall, lw=4.0)
        ctx.rectangle(xx, -200, w, 2400)
        fill_ink(ctx, c, lw=4.0)
        ex = xx + (w - 26 if side == "left" else 26)
        line(ctx, ex, -200, ex, 2400, lw=3.0, col=tuple(v * 0.7 for v in c))
    return fn


def fg_plant(x=90, y=1930, s=1.6, tod="day"):
    """Big foreground potted plant / bush corner (out-of-focus depth cue)."""
    rnd = random.Random(int(x))
    leaf = hexc("#4E9E3A") if tod != "night" else hexc("#2F5A45")
    leaves = [(rnd.uniform(-1.3, 1.3), rnd.uniform(150, 260)) for _ in range(9)]

    def fn(ctx, t):
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(s, s)
        for a0, L in leaves:
            a = -math.pi / 2 + a0 + 0.03 * math.sin(t * 1.3 + a0 * 3)
            ellipse(ctx, math.cos(a) * L * 0.55, math.sin(a) * L * 0.55, L * 0.5, 30, rot=a)
            fill_ink(ctx, leaf, lw=4.0)
        ctx.restore()
    return fn


def fg_railing(y=1640, tod="day", col="#8A5A34"):
    """Foreground stair/balcony railing crossing the frame (peeking-over framing)."""
    dim = 0.55 if tod == "night" else 1.0
    c = tuple(v * dim for v in hexc(col))

    def fn(ctx, t):
        ctx.rectangle(-300, y, 1700, 34)
        fill_ink(ctx, c, lw=4.0)
        for bx in range(-260, 1400, 120):
            ctx.rectangle(bx, y + 34, 26, 400)
            fill_ink(ctx, c, lw=3.6)
    return fn


def speech_bubble(text, cx, cy, t0, dur=1.2, tail=(-40, 70)):
    """Small white comic speech bubble (screen_fx) for one in-world line ('CHHEE!', 'Daddy?')."""
    def fn(rgba, t):
        wps.draw_speech_bubble(rgba, text, cx, cy, t - t0, duration=dur, tail=tail)
    return fn


def ambient_dust(n=16, seed=3, strength=0.5, region=(0, 200, 1080, 1500)):
    """Very slow floating light motes inside light shafts (keeps held shots alive; use sparingly)."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = region
    motes = [(rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(2, 4.5), rnd.uniform(0, 6.28)) for _ in range(n)]

    def fn(ctx, t):
        for x, y, r, ph in motes:
            xx = x + math.sin(t * 0.4 + ph) * 26
            yy = y - (t * 14 + ph * 40) % (y1 - y0) * 0.2
            ellipse(ctx, xx, yy, r, r)
            ctx.set_source_rgba(1.0, 0.96, 0.82, strength * (0.6 + 0.4 * math.sin(t * 1.7 + ph)))
            ctx.fill()
    return fn


def reveal_flash(t0: float, dur: float = 0.28, col=(1.0, 1.0, 1.0), peak: float = 0.92):
    """Snappy peak-and-fade white/colored flash that masks a physical reveal (mask pull, shatter, portal)."""
    def fn(ctx, t):
        age = t - t0
        if not (0.0 <= age < dur):
            return
        rise = dur * 0.28
        if age < rise:
            a = peak * (age / max(1e-4, rise))
        else:
            u = (age - rise) / max(1e-4, dur - rise)
            a = peak * ((1.0 - u) ** 1.6)
        ctx.save()
        ctx.set_source_rgba(col[0], col[1], col[2], clamp(a))
        ctx.paint()
        ctx.restore()
    return fn


def storm_lightning(times: Sequence[float], dur: float = 0.22, seed: int = 19):
    """Sky lightning bolts + brief soft sky flash synced to storm beats (bg_layer or overlay)."""
    ts = list(times)

    def fn(ctx, t):
        for idx, t0 in enumerate(ts):
            age = t - t0
            if not (0.0 <= age < dur):
                continue
            u = age / dur
            a = (1.0 - u) ** 1.2
            rnd = random.Random(seed + idx * 31)
            x = rnd.uniform(180, 900)
            pts = [(x, -20.0)]
            y = -20.0
            for step in range(6):
                y += rnd.uniform(110, 175)
                x += rnd.uniform(-75, 75)
                pts.append((x, y))
            ctx.save()
            # subtle bright sky flash
            ctx.set_source_rgba(0.92, 0.94, 1.0, 0.22 * a)
            ctx.rectangle(0, 0, 1080, 1090)
            ctx.fill()
            ctx.move_to(*pts[0])
            for p in pts[1:]:
                ctx.line_to(*p)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(0.84, 0.88, 1.0, 0.55 * a)
            ctx.set_line_width(18)
            ctx.stroke_preserve()
            ctx.set_source_rgba(1.0, 1.0, 1.0, 0.98 * a)
            ctx.set_line_width(6)
            ctx.stroke()
            ctx.restore()
    return fn


def glass_shards(x: float, y: float, t0: float, dur: float = 0.72, n: int = 16, seed: int = 7):
    """Reflective angular glass shards bursting outward on mirror shatter."""
    rnd = random.Random(seed)
    shards = [
        (rnd.uniform(-420, 420), rnd.uniform(-460, 120), rnd.uniform(12, 30),
         rnd.uniform(0, 6.28), rnd.uniform(-9, 9))
        for _ in range(n)
    ]

    def fn(ctx, t):
        age = t - t0
        if not (0.0 <= age < dur):
            return
        u = age / dur
        a = clamp((1.0 - u) * 1.4)
        for vx, vy, sz, r0, vr in shards:
            px = x + vx * age
            py = y + vy * age + 980 * age * age
            ctx.save()
            ctx.translate(px, py)
            ctx.rotate(r0 + vr * age)
            ctx.move_to(-sz * 0.6, -sz * 0.4)
            ctx.line_to(sz * 0.7, -sz * 0.1)
            ctx.line_to(sz * 0.1, sz * 0.65)
            ctx.close_path()
            fill_ink(ctx, (0.86, 0.95, 1.0), lw=2.0, alpha=0.88 * a)
            ctx.restore()
    return fn


def portal_vortex(cx: float, cy: float, t0: float, dur: float = 6.0, r_max: float = 225.0,
                  col_outer: str = "#22C462", col_inner: str = "#B8FFE0"):
    """Smooth 30fps swirling multiverse portal opening and spinning behind actors."""
    co = hexc(col_outer)
    ci = hexc(col_inner)

    def fn(ctx, t):
        age = t - t0
        if not (0.0 <= age < dur):
            return
        open_k = ease_out_back(clamp(age / 0.35)) if age < 0.35 else 1.0
        r = r_max * open_k * (0.97 + 0.03 * math.sin(age * 6.0))
        ctx.save()
        ctx.translate(cx, cy)
        # outer radial aura
        g = cairo.RadialGradient(0, 0, r * 0.2, 0, 0, r * 1.6)
        g.add_color_stop_rgba(0.0, ci[0], ci[1], ci[2], 0.85)
        g.add_color_stop_rgba(0.55, co[0], co[1], co[2], 0.55)
        g.add_color_stop_rgba(1.0, co[0], co[1], co[2], 0.0)
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(g)
        ctx.arc(0, 0, r * 1.6, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_operator(cairo.OPERATOR_OVER)
        # dark swirling core
        ellipse(ctx, 0, 0, r * 0.88, r * 0.88)
        fill_ink(ctx, (0.08, 0.24, 0.22), lw=4.0, ink=co)
        # rotating spiral rings
        for ring in range(4):
            rr = r * (0.30 + 0.18 * ring)
            ang0 = age * (3.8 - ring * 0.6) + ring * 1.5
            ctx.new_sub_path()
            ctx.arc(0, 0, rr, ang0, ang0 + 4.3)
            stroke(ctx, lw=8.0 - ring * 1.2, col=ci if ring % 2 == 0 else co, alpha=0.88)
        # crackling sparks orbiting rim
        for k in range(8):
            a = age * 4.5 + k * (math.pi / 4.0)
            sx = math.cos(a) * (r * 0.98)
            sy = math.sin(a) * (r * 0.98)
            ellipse(ctx, sx, sy, 8, 8)
            fill_ink(ctx, (1.0, 0.98, 0.82), lw=1.8, ink=co)
        ctx.restore()
    return fn


def unroll_banner(lines: Sequence[str], x: float, y: float, w: float = 340, h: float = 460,
                  t0: float = 0.0, word_times: Optional[Sequence[float]] = None, dur: float = 0.34,
                  bg: str = "#228B44", border: str = "#DFB23B", text_col=(255, 248, 224)):
    """Animated hanging scroll/banner that smoothly unrolls downward while lines pop in sequentially."""
    wt = list(word_times) if word_times else [t0 + dur * (0.5 + 0.45 * i) for i in range(len(lines))]

    def fn(ctx, t):
        if t < t0 - 0.5:
            return
        u = clamp((t - t0) / max(1e-3, dur))
        cur_h = 26.0 + (h - 26.0) * (1.0 - (1.0 - u) ** 3)
        ctx.save()
        # hanging rod
        ctx.rectangle(x - w * 0.56, y - 16, w * 1.12, 22)
        fill_ink(ctx, hexc(border), lw=3.0)
        # unrolling cloth body
        ctx.rectangle(x - w * 0.5, y + 4, w, cur_h)
        fill_ink(ctx, hexc(bg), lw=3.6)
        ctx.rectangle(x - w * 0.5 + 14, y + 14, w - 28, max(4.0, cur_h - 20))
        stroke(ctx, lw=3.0, col=hexc(border), alpha=0.85)
        ctx.restore()
        # sequential text pops
        if lines and u > 0.35:
            step_y = min(92.0, (h - 70) / max(1, len(lines)))
            for i, ln in enumerate(lines):
                ti = wt[min(i, len(wt) - 1)]
                if t >= ti:
                    pop_k = _pop(t - ti, 0.16)
                    sz = max(12, int(52 * pop_k))
                    draw_text(ctx, ln, x, y + 72 + i * step_y, size=sz, col=text_col, style="banner")
    return fn


def anger_vein(x: float, y: float, t0: float, dur: float = 1.2, size: float = 1.0):
    """Pulsing cartoon red anger-vein mark popping beside a frustrated character's head."""
    def fn(ctx, t):
        age = t - t0
        if not (0.0 <= age < dur):
            return
        k = max(0.02, _pop(age, 0.14)) * size * (1.0 + 0.08 * math.sin(age * 20.0))
        a = clamp((dur - age) / 0.18)
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(k, k)
        for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            ctx.move_to(dx * 24, dy * 6)
            ctx.curve_to(dx * 8, dy * 8, dx * 8, dy * 8, dx * 6, dy * 24)
            stroke(ctx, lw=5.5, col=hexc("#E2322A"), alpha=a)
        ctx.restore()
    return fn
