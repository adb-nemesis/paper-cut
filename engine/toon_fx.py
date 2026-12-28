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
from toon_rig import Key, cairo, clamp, ellipse, fill_ink, hexc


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
