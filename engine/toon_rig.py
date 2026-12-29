#!/usr/bin/env python3
"""
toon_rig.py — Word-synced 2D cutout puppet core (NamanRenders-style acting).

Key ideas (matching the reference 1LMe8lTgAsM):
  * HOLD-AND-SNAP acting: characters hold a key pose, then snap/ease into the next
    pose over ~4-6 frames, keys anchored to narration WORDS (Whisper timestamps).
  * Characters animate on STEPPED 12 fps (anime "on twos/threes"), camera stays smooth 30 fps.
  * Idle life is subtle: blink schedule, tiny breathing, mouth flaps only when talking.
  * Everything is crisp vector (cairo) so camera zooms stay sharp.
"""
from __future__ import annotations

import ctypes
import math
import os
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

for _cand in ("/opt/homebrew/opt/cairo/lib/libcairo.2.dylib", "/usr/local/opt/cairo/lib/libcairo.2.dylib"):
    if os.path.exists(_cand):
        try:
            ctypes.CDLL(_cand)
            break
        except OSError:
            pass
try:
    import cairo  # type: ignore
except ImportError:  # pragma: no cover
    import cairocffi as cairo  # type: ignore

STEP_FPS = 12.0
INK = (0.16, 0.11, 0.10)          # warm dark-brown cartoon ink (reference outlines are brown-black)
LW = 3.6                           # base outline width at scale 1


# ---------------------------------------------------------------------------
# colour + math helpers
# ---------------------------------------------------------------------------
def hexc(s: str) -> Tuple[float, float, float]:
    s = s.lstrip("#")
    return (int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0)


def mix(a, b, u: float):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else hi if v > hi else v


def ease_in_out(u: float) -> float:
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ease_out_back(u: float, k: float = 1.6) -> float:
    u = clamp(u) - 1.0
    return 1 + (k + 1) * u ** 3 + k * u ** 2


def ease_out_cubic(u: float) -> float:
    u = clamp(u)
    return 1 - (1 - u) ** 3


def step_time(t: float, fps: float = STEP_FPS) -> float:
    return math.floor(t * fps + 1e-6) / fps


def hash01(*vals) -> float:
    h = 2166136261
    for v in vals:
        for ch in str(v):
            h = (h ^ ord(ch)) * 16777619 & 0xFFFFFFFF
    return (h % 100000) / 100000.0


# ---------------------------------------------------------------------------
# cairo drawing primitives
# ---------------------------------------------------------------------------
def ellipse(ctx, cx, cy, rx, ry, rot: float = 0.0):
    ctx.save()
    ctx.translate(cx, cy)
    if rot:
        ctx.rotate(rot)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def fill_ink(ctx, fill, lw: float = LW, ink=INK, alpha: float = 1.0):
    """Fill current path then outline it."""
    ctx.set_source_rgba(fill[0], fill[1], fill[2], alpha)
    ctx.fill_preserve()
    if lw > 0:
        ctx.set_source_rgba(ink[0], ink[1], ink[2], alpha)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    else:
        ctx.new_path()


def fill_only(ctx, fill, alpha: float = 1.0):
    ctx.set_source_rgba(fill[0], fill[1], fill[2], alpha)
    ctx.fill()


def stroke(ctx, lw: float = LW, col=INK, alpha: float = 1.0, cap=None):
    ctx.set_source_rgba(col[0], col[1], col[2], alpha)
    ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cap if cap is not None else cairo.LINE_CAP_ROUND)
    ctx.stroke()


def line(ctx, x1, y1, x2, y2, lw=LW, col=INK, alpha=1.0):
    ctx.move_to(x1, y1)
    ctx.line_to(x2, y2)
    stroke(ctx, lw, col, alpha)


def polyline(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)


def smooth_path(ctx, pts, closed: bool = False):
    """Catmull-Rom through pts -> cubic beziers."""
    n = len(pts)
    if n < 2:
        return
    P = list(pts)
    if closed:
        P = [pts[-1]] + list(pts) + [pts[0], pts[1]]
    else:
        P = [pts[0]] + list(pts) + [pts[-1]]
    ctx.move_to(*P[1])
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    if closed:
        ctx.close_path()


def tube(ctx, pts, width: float, fill, lw: float = LW, ink=INK):
    """Seamless outlined limb: thick ink stroke then fill stroke (joints merge cleanly)."""
    polyline(ctx, pts)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(width + 2 * lw)
    ctx.stroke()
    polyline(ctx, pts)
    ctx.set_source_rgb(*fill)
    ctx.set_line_width(width)
    ctx.stroke()


def teardrop(ctx, x, y, r, alpha=0.95):
    ctx.move_to(x, y - r * 2.1)
    ctx.curve_to(x + r * 0.9, y - r * 0.9, x + r, y - r * 0.2, x + r, y)
    ctx.arc(x, y, r, 0, math.pi)
    ctx.curve_to(x - r, y - r * 0.2, x - r * 0.9, y - r * 0.9, x, y - r * 2.1)
    ctx.close_path()
    fill_ink(ctx, hexc("#8FD3F5"), lw=2.4, ink=hexc("#3D86B8"), alpha=alpha)
    ellipse(ctx, x - r * 0.35, y - r * 0.2, r * 0.22, r * 0.32)
    fill_only(ctx, (1, 1, 1), alpha * 0.9)


def tear_stream(ctx, x, y0, y1, w, t, alpha=1.0):
    """Anime waterfall tear stream (reference 00:37): light-blue band with flowing white dashes."""
    if y1 <= y0 + 2 or alpha <= 0.01:
        return
    ctx.save()
    # band
    ctx.move_to(x - w * 0.5, y0)
    ctx.line_to(x + w * 0.5, y0)
    ctx.line_to(x + w * 0.62, y1)
    ctx.arc(x, y1, w * 0.62, 0, math.pi)
    ctx.close_path()
    fill_ink(ctx, hexc("#9AD8F7"), lw=2.4, ink=hexc("#4A93C4"), alpha=alpha)
    # flowing highlights
    ph = (t * 2.2) % 1.0
    seg = 34.0
    yy = y0 + ph * seg - seg
    while yy < y1 - 8:
        a, b = max(y0 + 3, yy), min(y1 - 6, yy + seg * 0.45)
        if b > a:
            line(ctx, x - w * 0.12, a, x - w * 0.12, b, lw=max(2.0, w * 0.18), col=(1, 1, 1), alpha=alpha * 0.85)
        yy += seg
    ctx.restore()


def blush(ctx, cx, cy, rx, ry, alpha=1.0):
    if alpha <= 0.01:
        return
    ellipse(ctx, cx, cy, rx, ry)
    fill_only(ctx, hexc("#F59AA6"), 0.55 * alpha)
    for k in (-1, 0, 1):
        line(ctx, cx + k * rx * 0.45 - rx * 0.12, cy + ry * 0.45, cx + k * rx * 0.45 + rx * 0.12, cy - ry * 0.45,
             lw=2.0, col=hexc("#D9566B"), alpha=0.8 * alpha)


def sweat_drop(ctx, x, y, r, alpha=1.0):
    if alpha <= 0.01:
        return
    teardrop(ctx, x, y, r, alpha)


# ---------------------------------------------------------------------------
# pose blending
# ---------------------------------------------------------------------------
def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def blend_value(a, b, u: float, snap: float = 0.5):
    if a is None or b is None:
        return b if u >= snap else a
    if _is_num(a) and _is_num(b):
        return a + (b - a) * u
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b) and all(_is_num(x) for x in a + b):
        return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))
    return b if u >= snap else a


SNAP_EARLY = {"mouth", "eyes", "hand_l", "hand_r"}  # expressions read best when they pop early


def blend_state(a: Dict[str, Any], b: Dict[str, Any], u: float) -> Dict[str, Any]:
    out = dict(a)
    for k, vb in b.items():
        if k not in a:
            out[k] = vb
            continue
        va = a.get(k)
        out[k] = blend_value(va, vb, u, snap=0.3 if k in SNAP_EARLY else 0.5)
    return out


# ---------------------------------------------------------------------------
# 2-bone IK (local character coords, y down)
# ---------------------------------------------------------------------------
def ik_two_bone(shoulder: Tuple[float, float], target: Tuple[float, float], l1: float, l2: float,
                side: int, bend: int = 1) -> Tuple[float, float]:
    """Returns (sh, el) in the rig convention: angle from straight-down, outward-positive.
    side=-1 for screen-left limb, +1 for screen-right limb. bend chooses elbow direction."""
    dx, dy = target[0] - shoulder[0], target[1] - shoulder[1]
    d = max(1e-3, min(l1 + l2 - 1e-3, math.hypot(dx, dy)))
    base = math.atan2(dx * side, dy)  # outward-positive angle from down
    cos_a = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
    a1 = math.acos(cos_a)
    cos_b = clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1)
    b = math.pi - math.acos(cos_b)
    sh = base + a1 * bend
    fore = sh - b * bend
    return math.degrees(sh), math.degrees(fore - sh)


def limb_dir(angle_deg: float, side: int) -> Tuple[float, float]:
    a = math.radians(angle_deg)
    return (math.sin(a) * side, math.cos(a))


# ---------------------------------------------------------------------------
# acting track
# ---------------------------------------------------------------------------
@dataclass
class Key:
    t: float                                   # absolute time (s), resolved from word index by Director
    pose: Optional[str] = None
    expr: Optional[str] = None
    o: Dict[str, Any] = field(default_factory=dict)  # per-key overrides (x, y, head_turn, pupil_x, ...)
    dur: float = 0.2                           # transition duration into this key
    ease: str = "inout"                        # inout | back | linear | cubic
    gait: Optional[str] = None                 # 'walk' -> walk cycle while travelling into this key


class ActorTrack:
    def __init__(self, char, keys: Sequence[Key], z: int = 0, seed: int = 1,
                 talk: Sequence[Tuple[float, float]] = (), visible: Tuple[float, float] = (-1e9, 1e9),
                 stepped: bool = True):
        self.char = char
        self.keys = sorted(keys, key=lambda k: k.t)
        self.z = z
        self.seed = seed
        self.talk = list(talk)
        self.visible = visible
        self.stepped = stepped
        self._full: List[Dict[str, Any]] = []
        base = dict(char.defaults)
        for k in self.keys:
            st = dict(base)
            if k.pose:
                st.update(char.poses[k.pose])
            if k.expr:
                st.update(char.exprs[k.expr])
            st.update(k.o)
            self._full.append(st)
            base = st  # keys inherit everything from the previous key

    def _ease(self, k: Key, u: float) -> float:
        if k.ease == "back":
            return ease_out_back(u)
        if k.ease == "linear":
            return clamp(u)
        if k.ease == "cubic":
            return ease_out_cubic(u)
        return ease_in_out(u)

    def state_at(self, t_raw: float, env: Optional[Callable[[float], float]] = None,
                 smooth: bool = False, alive: float = 0.0) -> Dict[str, Any]:
        t = t_raw if (smooth or not self.stepped) else step_time(t_raw)
        ks = self.keys
        idx = 0
        for i, k in enumerate(ks):
            if t >= k.t:
                idx = i
        st = dict(self._full[idx])
        walking = None
        k = ks[idx]
        if idx > 0 and k.t <= t < k.t + k.dur and k.ease != "dissolve":
            u = (t - k.t) / max(1e-3, k.dur)
            st = blend_state(self._full[idx - 1], self._full[idx], self._ease(k, u))
            if k.gait == "walk":
                walking = u
            elif alive > 0.01 and k.ease in ("back", "cubic") and k.dur <= 0.35:
                # Lively cutout pop arc on snap/back keys (subtle vertical bounce + micro tilt)
                arc = math.sin(clamp(u) * math.pi)
                st["bob"] = st.get("bob", 0.0) - arc * (12.0 if k.ease == "back" else 6.0) * alive
        # ---- idle life ----
        ph = self.seed * 1.7
        st["breath"] = math.sin(2 * math.pi * (0.45 if alive > 0.01 else 0.33) * t + ph)
        if alive > 0.01 and st.get("lie", 0) <= 0.5:
            # Continuous subtle 30fps cutout life so characters never read as dead frozen statues
            sway = math.sin(2 * math.pi * 0.42 * t + ph)
            nod = math.sin(2 * math.pi * 0.84 * t + ph * 1.3)
            st["bob"] = st.get("bob", 0.0) + sway * 3.2 * alive
            st["head_tilt"] = st.get("head_tilt", 0.0) + nod * 1.35 * alive
            st["lean"] = st.get("lean", 0.0) + sway * 0.9 * alive
        # blink schedule
        blink = 1.0
        if st.get("eyes", "open") == "open" and st.get("can_blink", True):
            period_t = t + hash01(self.seed, "b") * 3.0
            cyc = 2.6 + hash01(self.seed, int(period_t / 2.6)) * 1.4 if alive > 0.01 else (
                3.1 + hash01(self.seed, int(period_t / 3.1)) * 1.6
            )
            local = period_t % cyc
            if local < 1.0 / STEP_FPS:
                blink = 0.35
            elif local < 2.0 / STEP_FPS:
                blink = 0.0
            elif local < 3.0 / STEP_FPS:
                blink = 0.5
        st["eye_open"] = st.get("eye_open", 1.0) * blink
        # talking mouth flaps from VO envelope
        talking = any(a <= t_raw <= b for a, b in self.talk)
        if talking and env is not None:
            st["talk"] = clamp(env(t) * 1.0)
            if alive > 0.01:
                st["head_tilt"] = st.get("head_tilt", 0.0) + st["talk"] * 2.2 * math.sin(t * 14.0) * alive
                st["bob"] = st.get("bob", 0.0) - st["talk"] * 3.5 * alive
        else:
            st["talk"] = 0.0
        # walk cycle
        if walking is not None:
            cyc = walking * max(1.0, abs(st.get("walk_steps") or 4))
            sw = math.sin(cyc * math.pi * 2)
            if alive > 0.01:
                st["leg_l_hip"] = st.get("leg_l_hip", 0) + sw * 27
                st["leg_r_hip"] = st.get("leg_r_hip", 0) - sw * 27
                st["leg_l_knee"] = st.get("leg_l_knee", 0) + max(0, sw) * 24
                st["leg_r_knee"] = st.get("leg_r_knee", 0) + max(0, -sw) * 24
                st["arm_l_sh"] = st.get("arm_l_sh", 0) - sw * 22
                st["arm_r_sh"] = st.get("arm_r_sh", 0) + sw * 22
                st["bob"] = st.get("bob", 0) - abs(sw) * 16
            else:
                st["leg_l_hip"] = st.get("leg_l_hip", 0) + sw * 22
                st["leg_r_hip"] = st.get("leg_r_hip", 0) - sw * 22
                st["leg_l_knee"] = st.get("leg_l_knee", 0) + max(0, sw) * 20
                st["leg_r_knee"] = st.get("leg_r_knee", 0) + max(0, -sw) * 20
                st["arm_l_sh"] = st.get("arm_l_sh", 0) - sw * 16
                st["arm_r_sh"] = st.get("arm_r_sh", 0) + sw * 16
                st["bob"] = st.get("bob", 0) - abs(sw) * 10
        # sob shake
        if st.get("sob", 0) > 0.01:
            if alive > 0.01:
                st["bob"] = st.get("bob", 0) + math.sin(t * 2 * math.pi * 3.2) * 6 * st["sob"]
                st["head_tilt"] = st.get("head_tilt", 0) + math.sin(t * 2 * math.pi * 3.2 + 1) * 2.0 * st["sob"]
            else:
                st["bob"] = st.get("bob", 0) + math.sin(t * 2 * math.pi * 3.0) * 5 * st["sob"]
                st["head_tilt"] = st.get("head_tilt", 0) + math.sin(t * 2 * math.pi * 3.0 + 1) * 1.5 * st["sob"]
        st["t"] = t
        return st

    # ---- v3 helpers -------------------------------------------------------
    def _dissolve(self, t_raw: float, smooth: bool = False):
        """(prev_state_idx, u) when inside a Key(ease='dissolve') window, else None."""
        t = t_raw if (smooth or not self.stepped) else step_time(t_raw)
        idx = 0
        for i, k in enumerate(self.keys):
            if t >= k.t:
                idx = i
        k = self.keys[idx]
        if idx > 0 and k.ease == "dissolve" and k.t <= t < k.t + k.dur:
            return idx, clamp((t - k.t) / max(1e-3, k.dur))
        return None

    def _char_height(self) -> float:
        return abs(getattr(self.char, "neck", (0, -480))[1]) * 1.45

    def draw_shadow(self, ctx, st: Dict[str, Any]):
        """Soft oval contact shadow on the floor under the feet (reference: every actor/prop is grounded)."""
        s = st.get("s", 1.0)
        base = getattr(self.char, "shadow_rx", None) or max(70.0, abs(self.char.shoulder[0]) * 1.65)
        rx = base * s * (2.3 if st.get("lie", 0) > 0.5 else 1.0) * (1.15 if st.get("sit", 0) > 0.5 else 1.0)
        lift = max(0.0, -st.get("bob", 0.0)) * s
        k = max(0.45, 1.0 - lift / 240.0)
        rx *= k
        ry = rx * 0.20
        a = 0.30 * st.get("alpha", 1.0) * k
        x, y = st["x"], st["y"] + 4 * s
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(rx, ry)
        g = cairo.RadialGradient(0, 0, 0.0, 0, 0, 1.0)
        g.add_color_stop_rgba(0.0, 0.16, 0.09, 0.06, a)
        g.add_color_stop_rgba(0.6, 0.16, 0.09, 0.06, a * 0.75)
        g.add_color_stop_rgba(1.0, 0.16, 0.09, 0.06, 0.0)
        ctx.set_source(g)
        ctx.arc(0, 0, 1.0, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()

    def _draw_shaded(self, ctx, st: Dict[str, Any], shade: float):
        """Draw the character with a soft key-light pass clipped to its own pixels (OPERATOR_ATOP)."""
        if shade <= 0.01:
            self.char.draw(ctx, st)
            return
        s = st.get("s", 1.0)
        hgt = self._char_height() * s
        x, y = st["x"], st["y"]
        ctx.push_group()
        self.char.draw(ctx, st)
        ctx.set_operator(cairo.OPERATOR_ATOP)
        # key light from screen top-left (window side): warm highlight up top, cool-warm shade at the feet
        g = cairo.LinearGradient(x - hgt * 0.35, y - hgt, x + hgt * 0.25, y)
        g.add_color_stop_rgba(0.0, 1.0, 0.93, 0.78, 0.10 * shade)
        g.add_color_stop_rgba(0.45, 1.0, 0.93, 0.78, 0.0)
        g.add_color_stop_rgba(0.62, 0.22, 0.12, 0.16, 0.0)
        g.add_color_stop_rgba(1.0, 0.22, 0.12, 0.16, 0.20 * shade)
        ctx.set_source(g)
        ctx.paint()
        ctx.pop_group_to_source()
        ctx.paint()

    def draw(self, ctx, t: float, env=None, shadow: bool = False, shade: float = 0.0,
             smooth: bool = False, alive: float = 0.0):
        if not (self.visible[0] <= t < self.visible[1]):
            return
        st = self.state_at(t, env, smooth=smooth, alive=alive)
        if st.get("alpha", 1.0) <= 0.01:
            return
        if shadow and st.get("shadow", True):
            self.draw_shadow(ctx, st)
        dz = self._dissolve(t, smooth=smooth)
        if dz is None:
            self._draw_shaded(ctx, st, shade)
            return
        # pose cross-dissolve (reference uses ~0.2 s dissolves for big stance changes: stand -> kneel)
        idx, u = dz
        prev = dict(self._full[idx - 1])
        for kk in ("breath", "eye_open", "talk", "t"):
            if kk in st:
                prev[kk] = st[kk]
        new = dict(self._full[idx])
        for kk in ("breath", "eye_open", "talk", "t"):
            if kk in st:
                new[kk] = st[kk]
        for state, a in ((prev, 1.0 - u), (new, u)):
            ctx.push_group()
            self._draw_shaded(ctx, state, shade)
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(a)
