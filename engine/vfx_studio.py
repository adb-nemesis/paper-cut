#!/usr/bin/env python3
# !!! LEGACY (paper-cut-story v1) — DO NOT USE FOR NEW EPISODES. Use engine/toon_*.py (see SKILL.md). !!!
"""
vfx_studio.py — Reusable 2D Paper-Cut Dynamicity & Atmospheric VFX Engine
Eliminates 'still' scenes permanently by adding tactile, hand-drawn paper-craft motion layers:
  - Drifting hand-inked crayon paper clouds across sky
  - Dynamic radial & horizontal comic speed lines + impact starbursts for comedy/action beats
  - Floating golden light motes, spotlight dust, and warm candlelight embers
  - Parallax falling winter snow flakes
  - Animated volumetric heavenly spotlight beam with pulse, rising motes & ground light ring
  - Damped impact camera shake
  - Layered paper-cutout crowd silhouettes walking smoothly in foreground/midground parallax
  - Pop-in tactile torn-paper story insert cards ("TO: ME / FROM: ME", comic bursts, exhaust puffs)
"""
import math
import random
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter

import cutout_rig as cr
import watercolor_paper_studio as wps


# ---------------------------------------------------------------------------
# 1. DAMPED IMPACT CAMERA SHAKE
# ---------------------------------------------------------------------------
def impact_shake(age: float, duration: float = 0.35, amp: float = 16.0, freq: float = 42.0) -> Tuple[float, float]:
    """Returns damped (dx, dy) pixel shake for comic chaos, honks, or landings."""
    if age < 0.0 or age > duration:
        return (0.0, 0.0)
    decay = (1.0 - age / duration) ** 1.8
    dx = math.sin(age * freq) * amp * decay
    dy = math.cos(age * freq * 1.27) * amp * 0.72 * decay
    return (dx, dy)


# ---------------------------------------------------------------------------
# 2. DRIFTING HAND-INKED PAPER CLOUDS (ALIVE SKIES!)
# ---------------------------------------------------------------------------
def draw_drifting_clouds(
    canvas: Image.Image,
    t: float,
    speed: float = 22.0,
    y_band: Tuple[int, int] = (140, 420),
    tint: Tuple[int, int, int] = (252, 250, 244),
    alpha: int = 152,
    count: int = 3,
):
    """Draws soft hand-inked paper cutout clouds drifting smoothly across the upper sky."""
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(count):
        rng = random.Random(301 + i * 71)
        base_x = rng.uniform(0, w + 360)
        cy = rng.uniform(y_band[0], y_band[1])
        sc = rng.uniform(0.75, 1.22)
        cx = ((base_x + t * speed * (0.75 + 0.35 * (i % 2))) % (w + 420)) - 210
        # 3-bump flat paper cloud with thin charcoal outline
        r1, r2, r3 = 44 * sc, 58 * sc, 40 * sc
        # Subtle cloud paper shadow
        sh_col = (55, 50, 45, int(alpha * 0.14))
        d.ellipse([cx - r1 * 1.5 + 4, cy - r1 * 0.5 + 5, cx + r1 * 1.5 + 4, cy + r1 * 0.85 + 5], fill=sh_col)
        # Main cloud puffs
        ink = (58, 52, 48, int(alpha * 0.85))
        fill = (*tint, alpha)
        for bx, by, br in [
            (cx - 46 * sc, cy + 4 * sc, r1),
            (cx,           cy - 14 * sc, r2),
            (cx + 48 * sc, cy + 6 * sc, r3),
        ]:
            d.ellipse([bx - br, by - br * 0.78, bx + br, by + br * 0.72], fill=fill, outline=ink, width=3)
        # Smooth flat interior merge so internal borders vanish
        d.ellipse([cx - 64 * sc, cy - 18 * sc, cx + 64 * sc, cy + 28 * sc], fill=fill)
        d.line([(cx - 72 * sc, cy + 28 * sc), (cx + 72 * sc, cy + 28 * sc)], fill=ink, width=3)
    canvas.alpha_composite(ov)


# ---------------------------------------------------------------------------
# 3. DYNAMIC COMIC SPEED LINES & IMPACT BURSTS (ENERGETIC COMEDY/ACTION!)
# ---------------------------------------------------------------------------
def draw_horizontal_speed_lines(
    canvas: Image.Image,
    t: float,
    direction: int = -1,
    alpha: int = 125,
    count: int = 22,
    y_min: int = 420,
    y_max: int = 1480,
):
    """Animated cartoon motion streaks rushing across the frame behind moving vehicles/chases."""
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(count):
        rng = random.Random(880 + i * 37)
        y = rng.uniform(y_min, y_max)
        length = rng.uniform(130, 340)
        spd = rng.uniform(950, 1750)
        x0 = (rng.uniform(0, w + 400) + direction * t * spd) % (w + 450) - 220
        col = (255, 252, 240, alpha) if i % 2 == 0 else (48, 42, 38, int(alpha * 0.52))
        d.line([(x0, y), (x0 + length, y)], fill=col, width=rng.choice([3, 4, 6]))
    canvas.alpha_composite(ov)


def draw_radial_action_burst(
    canvas: Image.Image,
    cx: float,
    cy: float,
    t: float,
    alpha: int = 95,
    rays: int = 24,
    inner_r: float = 280.0,
):
    """Subtle spinning anime/comic focus burst lines around an energetic gag or reaction."""
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    boil = int(math.floor(t * 10.0))
    rng = random.Random(501 + boil)
    outer_r = math.hypot(w, h) * 0.85
    for i in range(rays):
        ang = (2.0 * math.pi * i / rays) + rng.uniform(-0.04, 0.04)
        r0 = inner_r + rng.uniform(-35, 55)
        x0 = cx + math.cos(ang) * r0
        y0 = cy + math.sin(ang) * r0
        x1 = cx + math.cos(ang) * outer_r
        y1 = cy + math.sin(ang) * outer_r
        d.line([(x0, y0), (x1, y1)], fill=(42, 36, 32, alpha), width=rng.choice([3, 5, 7]))
    canvas.alpha_composite(ov)


def draw_cartoon_exhaust_puffs(
    canvas: Image.Image,
    origin_x: float,
    origin_y: float,
    t: float,
    direction: int = 1,
    count: int = 5,
):
    """Cute hand-inked puffing cartoon exhaust clouds trailing behind a moving car."""
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(count):
        ph = (t * 2.4 + i / float(count)) % 1.0
        px = origin_x + direction * ph * 220.0
        py = origin_y - ph * 65.0 + math.sin(ph * 8.0 + i) * 10.0
        r = 16.0 + ph * 34.0
        a = int((1.0 - ph) * 200)
        if a > 12:
            d.ellipse([px - r, py - r * 0.85, px + r, py + r * 0.85], fill=(246, 243, 236, a), outline=(58, 52, 48, int(a * 0.75)), width=3)
    canvas.alpha_composite(ov)


# ---------------------------------------------------------------------------
# 4. FLOATING GOLDEN MOTES, SNOW, AND HEAVENLY BEAM VFX
# ---------------------------------------------------------------------------
def draw_floating_motes(
    canvas: Image.Image,
    t: float,
    count: int = 38,
    color: Tuple[int, int, int] = (255, 236, 168),
    alpha_max: int = 170,
    x_range: Tuple[float, float] = (0.05, 0.95),
    y_range: Tuple[float, float] = (0.10, 0.88),
    drift_up: float = 28.0,
):
    """Glowing drifting atmospheric dust motes / fireflies / golden light sparkles."""
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0_b, x1_b = w * x_range[0], w * x_range[1]
    y0_b, y1_b = h * y_range[0], h * y_range[1]
    span_y = max(10.0, y1_b - y0_b)
    for i in range(count):
        rng = random.Random(1200 + i * 53)
        bx = rng.uniform(x0_b, x1_b)
        by = rng.uniform(y0_b, y1_b)
        r = rng.uniform(2.5, 8.0)
        spd = rng.uniform(0.6, 1.5)
        twinkle = 0.45 + 0.55 * math.sin(t * rng.uniform(2.2, 5.2) + i)
        px = bx + math.sin(t * 0.9 * spd + i) * 24.0
        py = y0_b + ((by - y0_b - t * drift_up * spd) % span_y)
        a = int(alpha_max * twinkle)
        if a > 10:
            # Soft outer halo + bright core
            d.ellipse([px - r * 1.9, py - r * 1.9, px + r * 1.9, py + r * 1.9], fill=(*color, int(a * 0.35)))
            d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 252, 235, a))
    canvas.alpha_composite(ov)


def draw_falling_snow(
    canvas: Image.Image,
    t: float,
    count: int = 65,
    alpha: int = 210,
    wind_x: float = 35.0,
):
    """Layered gentle winter snow drifting downward with subtle sway."""
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(count):
        rng = random.Random(2400 + i * 41)
        depth = rng.uniform(0.45, 1.25)
        r = 3.0 + depth * 5.2
        bx = rng.uniform(-60, w + 60)
        by = rng.uniform(0, h)
        vy = (75.0 + depth * 95.0)
        px = (bx + t * wind_x * depth + math.sin(t * 1.8 + i) * 22.0) % (w + 120) - 60
        py = (by + t * vy) % (h + 40) - 20
        a = int(alpha * min(1.0, 0.55 + depth * 0.4))
        d.ellipse([px - r, py - r, px + r, py + r], fill=(250, 252, 255, a))
    canvas.alpha_composite(ov)


def draw_heavenly_beam_vfx(
    canvas: Image.Image,
    t: float,
    intensity: float = 1.0,
    landing_ring_p: float = -1.0,
    ground_y: float = 1342.0,
):
    """Animated volumetric heavenly light beam with pulsing cone, rising luminous motes & landing glow ring."""
    if intensity <= 0.02:
        return
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pulse = 0.88 + 0.12 * math.sin(t * 2.8)
    cx = w * 0.50

    # Layered soft glowing cones (outer warm mist + crisp inner beam)
    for half_top, half_bot, a_base in [(115, 290, 34), (65, 195, 48), (32, 118, 42)]:
        poly = [(cx - half_top, 0), (cx + half_top, 0), (cx + half_bot, ground_y + 15), (cx - half_bot, ground_y + 15)]
        d.polygon(poly, fill=(255, 248, 204, int(a_base * intensity * pulse)))

    # Glowing ground pool ellipse
    for rx, ry, a_base in [(260, 48, 46), (175, 32, 64)]:
        d.ellipse([cx - rx, ground_y - ry, cx + rx, ground_y + ry], fill=(255, 248, 206, int(a_base * intensity * pulse)))

    # Expanding soft ring ripple right when character lands on the sidewalk!
    if 0.0 <= landing_ring_p <= 1.0:
        ring_r = 65 + landing_ring_p * 260
        ring_a = int((1.0 - landing_ring_p) ** 1.4 * 175)
        if ring_a > 8:
            d.ellipse([cx - ring_r, ground_y - ring_r * 0.22, cx + ring_r, ground_y + ring_r * 0.22], outline=(255, 250, 224, ring_a), width=6)

    ov = ov.filter(ImageFilter.GaussianBlur(radius=6.0))
    canvas.alpha_composite(ov)

    # Rising luminous stardust inside the beam cone!
    draw_floating_motes(
        canvas, t=t, count=26, color=(255, 250, 208),
        alpha_max=int(185 * intensity), x_range=(0.35, 0.65), y_range=(0.05, 0.72), drift_up=46.0,
    )


# ---------------------------------------------------------------------------
# 5. TACTILE POP-IN STORY INSERT CARD (E.G., "TO: ME / FROM: ME" CHRISTMAS CARD!)
# ---------------------------------------------------------------------------
def draw_story_note_card(
    canvas: Image.Image,
    line1: str,
    line2: str,
    cx: float,
    cy: float,
    age: float,
    angle: float = -5.5,
):
    """Pops a crisp physical hand-crafted note card into the shot with red heart & paper shadow."""
    if age < 0.0:
        return
    sc = 0.25 + 0.75 * cr.spring_pop(min(1.0, age / 0.28))
    bw, bh = 360, 215
    layer = Image.new("RGBA", (bw + 64, bh + 64), (0, 0, 0, 0))
    ox, oy = 32, 32

    # Cast shadow
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([ox + 8, oy + 12, ox + bw + 8, oy + bh + 12], radius=14, fill=(18, 12, 8, 155))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=7.0))
    layer.alpha_composite(sh)

    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([ox, oy, ox + bw, oy + bh], radius=12, fill=(252, 246, 232, 255), outline=(56, 46, 40, 255), width=4)
    # Festive red stripe header
    d.rectangle([ox + 16, oy + 16, ox + bw - 16, oy + 26], fill=(214, 48, 48, 240))
    f1 = wps.load_font(44, style="caption")
    f2 = wps.load_font(44, style="caption")
    tb1 = d.textbbox((0, 0), line1, font=f1)
    tb2 = d.textbbox((0, 0), line2, font=f2)
    d.text((ox + (bw - (tb1[2] - tb1[0])) // 2 - tb1[0], oy + 46 - tb1[1]), line1, font=f1, fill=(32, 28, 26, 255))
    d.text((ox + (bw - (tb2[2] - tb2[0])) // 2 - tb2[0], oy + 114 - tb2[1]), line2, font=f2, fill=(214, 34, 34, 255))

    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    nw, nh = max(8, int(round(layer.width * sc))), max(8, int(round(layer.height * sc)))
    layer = layer.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.alpha_composite(layer, dest=(int(round(cx - nw * 0.5)), int(round(cy - nh * 0.5))))


# ---------------------------------------------------------------------------
# 6. WALKING CROWD PARALLAX (MAKES STREET SCENES FEEL ALIVE!)
# ---------------------------------------------------------------------------
def draw_walking_crowd(
    canvas: Image.Image,
    walkers: List[Image.Image],
    t: float,
    specs: List[Tuple[int, float, float, float, float, bool, float]],
):
    """
    Renders smoothly walking paper-cutout pedestrians in foreground/background parallax!
    specs: list of (walker_idx, start_x, speed_x, y, scale, flip_x, alpha)
    """
    if not walkers:
        return
    for wi, sx, vx, y, sc, fx, al in specs:
        im = walkers[wi % len(walkers)]
        x = sx + vx * t
        bob = -abs(math.sin(t * 6.5 + wi * 1.4)) * 12.0 * sc
        tilt = math.sin(t * 6.5 + wi * 1.4) * 3.0
        cr.draw_ground_shadow(canvas, x=x, y=y, rx=68 * sc, alpha=al * 0.7)
        cr.composite_pivoted_part(
            canvas, im, (0.50, 1.00), (x, y + bob),
            angle_deg=tilt, scale_x=sc, scale_y=sc, flip_x=fx, alpha=al,
            paper_shadow=True, shadow_alpha=0.20,
        )


# ---------------------------------------------------------------------------
# 7. ARCANE LIGHTNING, FORGE EMBERS, STEAM PLUMES, TIME PORTAL & RAIN VFX
# ---------------------------------------------------------------------------
def draw_arcane_lightning(
    canvas: Image.Image,
    start_xy: Tuple[float, float],
    end_xy: Tuple[float, float],
    t: float,
    color: Tuple[int, int, int] = (72, 248, 138),
    bolts: int = 3,
    alpha: int = 230,
    jitter: float = 34.0,
):
    """Crackling hand-drawn magic lightning arcs with glowing halo + crisp white core."""
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    dg = ImageDraw.Draw(glow)
    step_seed = int(math.floor(t * 14.0))
    x0, y0 = start_xy
    x1, y1 = end_xy
    dx, dy = x1 - x0, y1 - y0
    dist = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / dist, dx / dist

    for b in range(bolts):
        rng = random.Random(7100 + step_seed * 29 + b * 17)
        segs = 9
        pts = [(x0, y0)]
        for s in range(1, segs):
            frac = s / float(segs)
            off = rng.uniform(-jitter, jitter) * math.sin(frac * math.pi)
            pts.append((x0 + dx * frac + nx * off, y0 + dy * frac + ny * off))
        pts.append((x1, y1))
        dg.line(pts, fill=(*color, int(alpha * 0.55)), width=16)
        d.line(pts, fill=(*color, alpha), width=6)
        d.line(pts, fill=(242, 255, 245, alpha), width=2)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=8.0))
    canvas.alpha_composite(glow)
    canvas.alpha_composite(ov)


def draw_fire_embers(
    canvas: Image.Image,
    t: float,
    count: int = 44,
    y_range: Tuple[float, float] = (0.20, 0.92),
    alpha_max: int = 215,
):
    """Rising hot glowing orange-gold forge sparks and furnace embers."""
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    y0_b, y1_b = h * y_range[0], h * y_range[1]
    span_y = max(20.0, y1_b - y0_b)
    for i in range(count):
        rng = random.Random(3900 + i * 67)
        bx = rng.uniform(w * 0.08, w * 0.92)
        by = rng.uniform(y0_b, y1_b)
        spd = rng.uniform(85.0, 195.0)
        r = rng.uniform(2.5, 7.5)
        px = bx + math.sin(t * 2.8 + i) * 32.0
        py = y0_b + ((by - y0_b - t * spd) % span_y)
        life = max(0.0, min(1.0, (py - y0_b) / span_y))
        a = int(alpha_max * (0.35 + 0.65 * life))
        if a > 12:
            d.ellipse([px - r * 2.1, py - r * 2.1, px + r * 2.1, py + r * 2.1], fill=(255, 118, 28, int(a * 0.42)))
            d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 232, 138, a))
    canvas.alpha_composite(ov)


def draw_steam_plumes(
    canvas: Image.Image,
    origin_x: float,
    origin_y: float,
    t: float,
    count: int = 8,
    spread_x: float = 170.0,
    rise_y: float = 280.0,
    alpha_max: int = 175,
):
    """Rising hand-drawn hissing white steam puffs (for hot iron forge or cartoon gags)."""
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(count):
        rng = random.Random(5200 + i * 31)
        ph = (t * 0.85 + i / float(count)) % 1.0
        px = origin_x + rng.uniform(-spread_x, spread_x) * (0.25 + 0.75 * ph) + math.sin(ph * 6.0 + i) * 18.0
        py = origin_y - ph * rise_y
        r = 26.0 + ph * 62.0
        a = int(alpha_max * math.sin(ph * math.pi))
        if a > 10:
            d.ellipse([px - r, py - r * 0.82, px + r, py + r * 0.82], fill=(246, 246, 248, a))
    ov = ov.filter(ImageFilter.GaussianBlur(radius=6.0))
    canvas.alpha_composite(ov)


def draw_time_portal_rings(
    canvas: Image.Image,
    cx: float,
    cy: float,
    t: float,
    rings: int = 6,
    color: Tuple[int, int, int] = (92, 198, 255),
    alpha: int = 175,
):
    """Spinning layered cosmic time-tunnel rings + glowing cyan-gold stardust."""
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(rings):
        ph = (t * 0.75 + i / float(rings)) % 1.0
        r = 45.0 + ph * 480.0
        a = int(alpha * math.sin(ph * math.pi))
        if a > 8:
            d.ellipse([cx - r, cy - r * 0.85, cx + r, cy + r * 0.85], outline=(*color, a), width=7)
            d.ellipse([cx - r * 0.94, cy - r * 0.80, cx + r * 0.94, cy + r * 0.80], outline=(255, 246, 195, int(a * 0.6)), width=3)
    ov = ov.filter(ImageFilter.GaussianBlur(radius=2.5))
    canvas.alpha_composite(ov)
    draw_floating_motes(canvas, t=t, count=26, color=color, alpha_max=170, drift_up=24.0)


def draw_rain_streaks(
    canvas: Image.Image,
    t: float,
    count: int = 90,
    wind_x: float = -65.0,
    alpha: int = 135,
    ground_y: float = 1360.0,
):
    """Moody hand-inked diagonal rain streaks + tiny sidewalk puddle splash ripples."""
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(count):
        rng = random.Random(6300 + i * 47)
        bx = rng.uniform(-100, w + 180)
        by = rng.uniform(0, h)
        spd = rng.uniform(950.0, 1450.0)
        ln = rng.uniform(32.0, 68.0)
        px = (bx + t * wind_x * 3.5) % (w + 260) - 100
        py = (by + t * spd) % (h + 80) - 40
        dx = wind_x * 0.28
        d.line([(px, py), (px + dx, py + ln)], fill=(210, 228, 245, alpha), width=2)
    # Subtle raindrop puddle ripples along the ground
    for j in range(9):
        ph = (t * 2.1 + j * 0.19) % 1.0
        rng = random.Random(6700 + j * 13)
        rx_c = rng.uniform(w * 0.10, w * 0.90)
        ry_c = ground_y + rng.uniform(-12, 48)
        rr = 6.0 + ph * 26.0
        ra = int((1.0 - ph) * alpha * 0.85)
        if ra > 8:
            d.ellipse([rx_c - rr, ry_c - rr * 0.25, rx_c + rr, ry_c + rr * 0.25], outline=(220, 236, 250, ra), width=2)
    canvas.alpha_composite(ov)

