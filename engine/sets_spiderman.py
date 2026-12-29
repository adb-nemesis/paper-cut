#!/usr/bin/env python3
"""
engine/sets_spiderman.py — Vibrant high-contrast clean-cel NYC sets for Episode 012
("Why Spider-Man Never Stops Talking Mid-Fight").

Registered via toon_sets.register_set on import:
  1. ny_street_fight(tod="sunset"|"night"|"day", rubble=True):
     Iconic NYC street with dramatic skyline, glowing skyscraper windows, cracked left brick
     building wall, overturned/dented yellow NYC taxi in left-midground (where ScaredKid hides),
     and open asphalt street floor from y=1090..1920.
  2. ny_alley(tod="night"|"sunset"|"day"):
     Atmospheric rainy NYC brick alleyway flanked by tall fire-escape buildings, green metal
     dumpster on the left, ONE warm glowing amber streetlamp casting a dramatic golden light
     cone down onto wet cobblestones (y=1090..1920).
"""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageFilter

from toon_rig import INK, cairo, ellipse, fill_ink, fill_only, hexc, line, mix, stroke
from toon_sets import register_set

W, H = 1080, 1920


def _vgrad(ctx, x, y, w, h, c0, c1):
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgb(0, *c0)
    g.add_color_stop_rgb(1, *c1)
    ctx.rectangle(x, y, w, h)
    ctx.set_source(g)
    ctx.fill()


def _draw_cloud(ctx, cx: float, cy: float, s: float, col, alpha: float = 0.65):
    """Multi-puff stylized clean-cel cloud bank (flat-bottomed painterly silhouette)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    ctx.move_to(-155, 22)
    ctx.curve_to(-162, -16, -120, -40, -82, -26)
    ctx.curve_to(-66, -64, -8, -74, 24, -40)
    ctx.curve_to(54, -66, 114, -52, 120, -14)
    ctx.curve_to(156, -14, 170, 12, 152, 22)
    ctx.close_path()
    fill_only(ctx, col, alpha)
    ctx.restore()


def _fg_to_pil(surf) -> Image.Image:
    surf.flush()
    a = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(H, W, 4)
    rgba = np.concatenate([a[:, :, [2, 1, 0]], a[:, :, 3:4]], axis=2).copy()
    al = rgba[:, :, 3:4].astype(np.float32) / 255.0
    rgba[:, :, :3] = np.clip(rgba[:, :, :3].astype(np.float32) / np.maximum(al, 1e-3), 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA").filter(ImageFilter.GaussianBlur(9))


# ---------------------------------------------------------------------------
# 1. NY_STREET_FIGHT (Sunset fiery NYC skyline / stormy indigo night + yellow taxi!)
# ---------------------------------------------------------------------------
def draw_ny_street_fight(ctx, tod: str = "sunset", rubble: bool = True):
    night = tod == "night"
    sun = tod == "sunset"
    ink = hexc("#181526") if night else INK

    # --- DRAMATIC NYC SKY ---
    if sun:
        g = cairo.LinearGradient(0, 0, 0, 1090)
        g.add_color_stop_rgb(0.0, *hexc("#4D2766"))
        g.add_color_stop_rgb(0.36, *hexc("#C44A54"))
        g.add_color_stop_rgb(0.72, *hexc("#F48E48"))
        g.add_color_stop_rgb(1.0, *hexc("#FCE08C"))
        ctx.rectangle(0, 0, W, 1090)
        ctx.set_source(g)
        ctx.fill()
        _draw_cloud(ctx, 240, 235, 1.15, hexc("#FFB46E"), 0.45)
        _draw_cloud(ctx, 790, 190, 1.25, hexc("#F99B62"), 0.42)
        _draw_cloud(ctx, 520, 355, 1.35, hexc("#FFD286"), 0.36)
    elif night:
        g = cairo.LinearGradient(0, 0, 0, 1090)
        g.add_color_stop_rgb(0.0, *hexc("#141F4A"))
        g.add_color_stop_rgb(0.55, *hexc("#273D78"))
        g.add_color_stop_rgb(1.0, *hexc("#435E9E"))
        ctx.rectangle(0, 0, W, 1090)
        ctx.set_source(g)
        ctx.fill()
        # luminous stormy night clouds + moon framed cleanly between the two iconic NYC spires!
        _draw_cloud(ctx, 210, 245, 1.2, hexc("#354C86"), 0.52)
        _draw_cloud(ctx, 845, 225, 1.2, hexc("#354C86"), 0.48)
        mx, my = 548, 200
        gm = cairo.RadialGradient(mx, my, 24, mx, my, 185)
        gm.add_color_stop_rgba(0, 0.96, 0.97, 1.0, 0.48)
        gm.add_color_stop_rgba(1, 0.96, 0.97, 1.0, 0.0)
        ctx.set_source(gm)
        ellipse(ctx, mx, my, 185, 185)
        ctx.fill()
        ellipse(ctx, mx, my, 46, 46)
        fill_only(ctx, hexc("#FFF6D8"), 0.96)
        rnd_s = random.Random(7)
        for _ in range(14):
            ellipse(ctx, rnd_s.uniform(60, W - 60), rnd_s.uniform(45, 290), 2.2, 2.2)
            fill_only(ctx, (1, 1, 0.92), 0.72)
    else:
        _vgrad(ctx, 0, 0, W, 1090, hexc("#65B4EA"), hexc("#D8F0FC"))
        _draw_cloud(ctx, 260, 225, 1.1, (1, 1, 1), 0.85)
        _draw_cloud(ctx, 760, 195, 1.2, (1, 1, 1), 0.82)

    # --- ICONIC FAR NYC SKYLINE (Empire State & Chrysler-style spires!) ---
    far_col = hexc("#2B345D") if night else hexc("#6A3A64") if sun else hexc("#7A98BC")
    mid_col = hexc("#222B50") if night else hexc("#4A2D54") if sun else hexc("#5B789E")
    win_lit = hexc("#FFE37A") if night else hexc("#FFF099") if sun else hexc("#DCEFFB")
    win_dim = hexc("#3B4A78") if night else hexc("#7A4A6E") if sun else hexc("#A8C8E4")

    far_towers = [
        (180, 500, 130, 590),
        (335, 360, 125, 730),
        (485, 470, 135, 620),
        (650, 405, 120, 685),
        (790, 515, 145, 575),
    ]
    for tx, ty, tw, th in far_towers:
        ctx.rectangle(tx, ty, tw, th)
        fill_ink(ctx, far_col, lw=2.6, ink=ink)
    # Empire State tiered crown + spire
    ctx.rectangle(360, 315, 75, 45)
    fill_ink(ctx, far_col, lw=2.4, ink=ink)
    ctx.rectangle(380, 282, 35, 33)
    fill_ink(ctx, far_col, lw=2.4, ink=ink)
    line(ctx, 397.5, 282, 397.5, 212, lw=4.0, col=far_col)
    # Chrysler art-deco crown + spire
    ctx.move_to(658, 405)
    ctx.curve_to(674, 345, 710, 290, 710, 265)
    ctx.curve_to(710, 290, 746, 345, 762, 405)
    ctx.close_path()
    fill_ink(ctx, far_col, lw=2.6, ink=ink)
    line(ctx, 710, 265, 710, 224, lw=3.6, col=far_col)

    # Midground NYC skyscrapers with crisp glowing windows!
    rnd = random.Random(42)
    mid_towers = [
        (240, 620, 138, 470),
        (420, 565, 152, 525),
        (605, 600, 148, 490),
        (755, 640, 135, 450),
    ]
    for tx, ty, tw, th in mid_towers:
        ctx.rectangle(tx, ty, tw, th)
        fill_ink(ctx, mid_col, lw=3.0, ink=ink)
        if tx == 240:
            ctx.rectangle(tx + 34, ty - 42, 44, 34)
            fill_ink(ctx, mid_col, lw=2.4, ink=ink)
            ctx.move_to(tx + 28, ty - 42)
            ctx.line_to(tx + 56, ty - 64)
            ctx.line_to(tx + 84, ty - 42)
            ctx.close_path()
            fill_ink(ctx, mid_col, lw=2.4, ink=ink)
            line(ctx, tx + 42, ty - 8, tx + 42, ty, lw=3.0, col=ink)
            line(ctx, tx + 70, ty - 8, tx + 70, ty, lw=3.0, col=ink)
        for wy in range(ty + 28, 1045, 44):
            for wx in range(tx + 18, tx + tw - 26, 30):
                lit = rnd.random() < (0.62 if night else 0.58 if sun else 0.25)
                ctx.rectangle(wx, wy, 17, 24)
                fill_only(ctx, win_lit if lit else win_dim, 0.92 if lit else 0.55)

    # --- LEFT CRACKED BRICK BUILDING WALL (where villain slams Spider-Man!) ---
    brick = hexc("#5B4058") if night else hexc("#BA5444") if sun else hexc("#C46652")
    brick_d = hexc("#442F44") if night else hexc("#943F34") if sun else hexc("#9E4D3E")
    stone = hexc("#4E4A66") if night else hexc("#9E7A6A") if sun else hexc("#B6A698")
    ctx.rectangle(-10, 355, 260, 735)
    fill_ink(ctx, brick, lw=3.4, ink=ink)
    ctx.rectangle(-10, 338, 278, 28)
    fill_ink(ctx, stone, lw=3.2, ink=ink)
    for bx, by in ((28, 435), (142, 495), (56, 610), (166, 695), (34, 785), (120, 865)):
        ctx.rectangle(bx, by, 48, 20)
        fill_ink(ctx, brick_d, lw=2.0, ink=ink)
    for wy in (410, 610):
        ctx.rectangle(58, wy, 118, 134)
        fill_ink(ctx, hexc("#FFE37E") if (night or sun) else hexc("#CFE8F8"), lw=3.0, ink=ink)
        line(ctx, 117, wy, 117, wy + 134, lw=3.4, col=ink)
        line(ctx, 58, wy + 68, 176, wy + 68, lw=3.4, col=ink)
        ctx.rectangle(48, wy + 134, 138, 14)
        fill_ink(ctx, stone, lw=2.6, ink=ink)

    # Authentic comic-book JAGGED SMASHED BRICK IMPACT CRATER & MASONRY CRACKS!
    if rubble:
        cx, cy = 192, 835
        # angular chipped brick crater recess (not a spider-like oval!)
        ctx.move_to(cx - 26, cy - 36)
        ctx.line_to(cx + 12, cy - 42)
        ctx.line_to(cx + 42, cy - 18)
        ctx.line_to(cx + 34, cy + 28)
        ctx.line_to(cx - 6, cy + 40)
        ctx.line_to(cx - 38, cy + 12)
        ctx.close_path()
        fill_ink(ctx, mix(brick_d, ink, 0.48), lw=3.0, ink=ink)
        # jagged masonry cracks stepping along brick courses
        for pts in (
            [(cx - 26, cy - 36), (cx - 54, cy - 52), (cx - 72, cy - 46), (cx - 98, cy - 68)],
            [(cx - 38, cy + 12), (cx - 68, cy + 18), (cx - 86, cy + 36)],
            [(cx + 12, cy - 42), (cx + 26, cy - 72), (cx + 44, cy - 82)],
            [(cx - 6, cy + 40), (cx + 8, cy + 68), (cx - 12, cy + 92)],
        ):
            ctx.move_to(*pts[0])
            for p in pts[1:]:
                ctx.line_to(*p)
            stroke(ctx, lw=3.0, col=ink)
        # exposed broken brick ledges around crater rim
        for bx, by in ((cx - 34, cy - 12), (cx + 4, cy - 22), (cx - 16, cy + 14)):
            ctx.rectangle(bx, by, 26, 12)
            fill_ink(ctx, brick_d, lw=2.0, ink=ink)

    # --- RIGHT NYC BUILDING EDGE + GLOWING CLASSIC STREETLAMP ---
    r_brick = hexc("#4A3D5C") if night else hexc("#9E4D4A") if sun else hexc("#AE6A5A")
    ctx.rectangle(880, 425, 210, 665)
    fill_ink(ctx, r_brick, lw=3.4, ink=ink)
    ctx.rectangle(866, 408, 224, 26)
    fill_ink(ctx, stone, lw=3.0, ink=ink)
    for wy in (485, 685):
        ctx.rectangle(918, wy, 108, 126)
        fill_ink(ctx, hexc("#FFE07A") if night else hexc("#FFD288") if sun else hexc("#D6ECFA"), lw=3.0, ink=ink)
        line(ctx, 972, wy, 972, wy + 126, lw=3.0, col=ink)
        line(ctx, 918, wy + 62, 1026, wy + 62, lw=3.0, col=ink)

    lx = 842
    pole_col = hexc("#25363B") if night else hexc("#2F4846")
    ctx.rectangle(lx - 9, 445, 18, 648)
    fill_ink(ctx, pole_col, lw=3.0, ink=ink)
    ctx.move_to(lx, 455)
    ctx.curve_to(lx - 10, 395, lx - 78, 395, lx - 108, 426)
    stroke(ctx, lw=12.0, col=ink)
    ctx.move_to(lx, 455)
    ctx.curve_to(lx - 10, 395, lx - 78, 395, lx - 108, 426)
    stroke(ctx, lw=7.0, col=pole_col)
    ellipse(ctx, lx - 112, 434, 24, 10)
    fill_ink(ctx, pole_col, lw=2.6, ink=ink)
    ellipse(ctx, lx - 112, 442, 14, 9)
    fill_ink(ctx, hexc("#FFF6B8"), lw=2.0, ink=ink)
    if night or sun:
        gl = cairo.RadialGradient(lx - 112, 446, 12, lx - 112, 446, 250)
        gl.add_color_stop_rgba(0, 1.0, 0.88, 0.45, 0.52 if night else 0.25)
        gl.add_color_stop_rgba(1, 1.0, 0.88, 0.45, 0.0)
        ctx.set_source(gl)
        ellipse(ctx, lx - 112, 446, 250, 250)
        ctx.fill()

    # --- OPEN SIDEWALK + CURB + PERSPECTIVE NYC ASPHALT FLOOR (y=1090..1920) ---
    sidewalk = hexc("#5E617C") if night else hexc("#B69C8E") if sun else hexc("#C8C2B8")
    curb = hexc("#464960") if night else hexc("#8F7568") if sun else hexc("#A49E94")
    road0 = hexc("#3D4462") if night else hexc("#64556E") if sun else hexc("#7B808A")
    road1 = hexc("#282D44") if night else hexc("#43384C") if sun else hexc("#5A5F6A")
    ctx.rectangle(0, 1090, W, 94)
    fill_only(ctx, sidewalk)
    ctx.rectangle(-10, 1180, W + 20, 24)
    fill_ink(ctx, curb, lw=3.2, ink=ink)
    _vgrad(ctx, 0, 1204, W, H - 1204, road0, road1)

    vp_x = 540
    for off in (-18, 18):
        x0 = vp_x + off * 1.15
        x1 = vp_x + off * 3.1
        line(ctx, x0, 1212, x1, H, lw=9.0, col=hexc("#E8B838") if not night else hexc("#B8983C"), alpha=0.72)
    for sx in range(80, W, 190):
        line(ctx, sx, 1090, sx - 28, 1180, lw=2.2, col=ink, alpha=0.35)
    if rubble:
        for pts in (
            [(285, 1235), (340, 1265), (395, 1255), (445, 1290)],
            [(720, 1245), (675, 1278), (705, 1305)],
        ):
            ctx.move_to(*pts[0])
            for p in pts[1:]:
                ctx.line_to(*p)
            stroke(ctx, lw=2.8, col=ink, alpha=0.55)

    # --- SMASHED / TILTED ICONIC YELLOW NYC TAXI ON LEFT-MIDGROUND (where ScaredKid hides!) ---
    ctx.save()
    ctx.translate(185, 1092)
    ctx.rotate(math.radians(-6.5))
    taxi_y = hexc("#D8A82A") if night else hexc("#F6C426")
    glass = hexc("#4A648C") if night else hexc("#7AA4C6")
    tire = hexc("#26242C")

    ellipse(ctx, 10, 26, 175, 22)
    fill_only(ctx, hexc("#14121E"), 0.35)

    ctx.move_to(-158, 12)
    ctx.line_to(-162, -52)
    ctx.line_to(-108, -62)
    ctx.line_to(-66, -124)
    ctx.line_to(56, -124)
    ctx.line_to(98, -66)
    ctx.line_to(144, -64)
    ctx.line_to(164, -36)
    ctx.line_to(156, 12)
    ctx.close_path()
    fill_ink(ctx, taxi_y, lw=3.6, ink=ink)

    ctx.move_to(-92, -64)
    ctx.line_to(-58, -112)
    ctx.line_to(-4, -112)
    ctx.line_to(-4, -64)
    ctx.close_path()
    fill_ink(ctx, glass, lw=2.8, ink=ink)
    ctx.move_to(8, -64)
    ctx.line_to(8, -112)
    ctx.line_to(50, -112)
    ctx.line_to(84, -64)
    ctx.close_path()
    fill_ink(ctx, glass, lw=2.8, ink=ink)
    line(ctx, 48, -94, 24, -76, lw=2.2, col=(1, 1, 1), alpha=0.85)
    line(ctx, 48, -94, 68, -72, lw=2.2, col=(1, 1, 1), alpha=0.85)

    for i in range(12):
        cx_s = -142 + i * 24
        ctx.rectangle(cx_s, -38, 12, 10)
        fill_only(ctx, ink if i % 2 == 0 else (1, 1, 1))
        ctx.rectangle(cx_s + 12, -28, 12, 10)
        fill_only(ctx, ink if i % 2 == 0 else (1, 1, 1))

    ctx.rectangle(-28, -148, 56, 24)
    fill_ink(ctx, hexc("#FFF094"), lw=2.8, ink=ink)
    line(ctx, -16, -136, 16, -136, lw=3.2, col=ink)

    ellipse(ctx, 152, -22, 10, 14)
    fill_ink(ctx, hexc("#FFF6B4"), lw=2.4, ink=ink)
    ctx.rectangle(-166, -2, 34, 16)
    fill_ink(ctx, hexc("#A8B0BC"), lw=2.6, ink=ink)
    ctx.rectangle(132, -2, 36, 16)
    fill_ink(ctx, hexc("#A8B0BC"), lw=2.6, ink=ink)

    for sx, sy, sr in ((132, -88, 14), (146, -112, 19), (130, -138, 15)):
        ellipse(ctx, sx, sy, sr, sr * 0.78)
        fill_only(ctx, (1, 1, 1), 0.48)

    for wx, wy, wr in ((-94, 14, 34), (96, 18, 34)):
        ellipse(ctx, wx, wy, wr, wr)
        fill_ink(ctx, tire, lw=3.4, ink=ink)
        ellipse(ctx, wx, wy, 14, 14)
        fill_ink(ctx, hexc("#AEB6C2"), lw=2.4, ink=ink)
    ctx.restore()

    if rubble:
        rubble_pieces = [
            (360, 1138, 28, 16, brick, 0.2),
            (398, 1152, 20, 13, stone, -0.35),
            (25, 1154, 32, 18, stone, 0.15),
            (72, 1166, 22, 14, brick, -0.25),
            (920, 1142, 30, 16, stone, -0.18),
            (968, 1158, 24, 14, brick, 0.3),
        ]
        for rx, ry, rw, rh, rc, rot in rubble_pieces:
            ctx.save()
            ctx.translate(rx, ry)
            ctx.rotate(rot)
            ctx.move_to(-rw, rh * 0.5)
            ctx.line_to(-rw * 0.65, -rh)
            ctx.line_to(rw * 0.4, -rh * 0.8)
            ctx.line_to(rw, rh * 0.4)
            ctx.close_path()
            fill_ink(ctx, rc, lw=2.8, ink=ink)
            ctx.restore()


def fg_ny_street_fight(tod: str = "sunset") -> Image.Image:
    night = tod == "night"
    ink = hexc("#181526") if night else INK
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    hyd = hexc("#7E242E") if night else hexc("#C83438")
    ctx.rectangle(16, 1755, 86, 175)
    fill_ink(ctx, hyd, lw=4, ink=ink)
    ellipse(ctx, 59, 1755, 48, 26)
    fill_ink(ctx, hyd, lw=4, ink=ink)
    ctx.rectangle(-8, 1795, 134, 34)
    fill_ink(ctx, hyd, lw=4, ink=ink)
    cone = hexc("#9E4B28") if night else hexc("#EC6D28")
    ctx.move_to(935, 1930)
    ctx.line_to(992, 1735)
    ctx.line_to(1022, 1735)
    ctx.line_to(1080, 1930)
    ctx.close_path()
    fill_ink(ctx, cone, lw=4, ink=ink)
    ctx.rectangle(962, 1805, 92, 26)
    fill_only(ctx, (1, 1, 1), 0.85)
    return _fg_to_pil(surf)


# ---------------------------------------------------------------------------
# 2. NY_ALLEY (Atmospheric rainy NYC brick alley + ONE warm golden streetlamp + dumpster!)
# ---------------------------------------------------------------------------
def draw_ny_alley(ctx, tod: str = "night"):
    night = tod == "night"
    sun = tod == "sunset"
    ink = hexc("#141322") if night else INK

    if night:
        _vgrad(ctx, 0, 0, W, 1090, hexc("#152354"), hexc("#355290"))
        _draw_cloud(ctx, 470, 170, 1.15, hexc("#283E74"), 0.58)
        _draw_cloud(ctx, 640, 265, 1.1, hexc("#2E4680"), 0.45)
    elif sun:
        _vgrad(ctx, 0, 0, W, 1090, hexc("#5B346C"), hexc("#F29B58"))
        _draw_cloud(ctx, 540, 210, 1.15, hexc("#FFB46E"), 0.45)
    else:
        _vgrad(ctx, 0, 0, W, 1090, hexc("#6BB6EA"), hexc("#D6EEFC"))
        _draw_cloud(ctx, 530, 190, 1.1, (1, 1, 1), 0.8)

    # Distant background NYC apartment silhouette + classic wooden water tower at alley mouth!
    far_b = hexc("#222F5C") if night else hexc("#5C3E58") if sun else hexc("#6E88A8")
    ctx.rectangle(260, 590, 560, 500)
    fill_ink(ctx, far_b, lw=3.0, ink=ink)
    ctx.rectangle(465, 485, 86, 68)
    fill_ink(ctx, hexc("#2D3A64") if night else hexc("#6A4B4E"), lw=2.8, ink=ink)
    ctx.move_to(455, 485)
    ctx.line_to(508, 442)
    ctx.line_to(561, 485)
    ctx.close_path()
    fill_ink(ctx, hexc("#243056") if night else hexc("#563C40"), lw=2.8, ink=ink)
    for lx_t in (480, 508, 536):
        line(ctx, lx_t, 553, lx_t, 590, lw=4.0, col=ink)
    for wy in (650, 770):
        for wx in (350, 490, 635):
            ctx.rectangle(wx, wy, 56, 72)
            lit = (wx + wy) % 3 != 0
            fill_ink(ctx, hexc("#F2C96B") if (night and lit) else hexc("#354572") if night else hexc("#DCECF8"),
                     lw=2.4, ink=ink)
    ctx.rectangle(270, 915, 540, 175)
    fill_ink(ctx, hexc("#1F2848") if night else hexc("#4A4458"), lw=2.8, ink=ink)
    for fx in range(295, 800, 34):
        line(ctx, fx, 915, fx, 1090, lw=2.6, col=ink, alpha=0.65)

    # --- TALL FLANKING NYC BRICK ALLEY WALLS ---
    brick_l = hexc("#583C54") if night else hexc("#AF5546") if sun else hexc("#B86250")
    brick_r = hexc("#4E354C") if night else hexc("#9E4B3E") if sun else hexc("#A65646")
    brick_d = hexc("#3E283C") if night else hexc("#863B32") if sun else hexc("#8E4438")
    iron = hexc("#1C2032") if night else hexc("#2E303C")

    ctx.move_to(-10, -10)
    ctx.line_to(295, 65)
    ctx.line_to(295, 1090)
    ctx.line_to(-10, 1090)
    ctx.close_path()
    fill_ink(ctx, brick_l, lw=3.6, ink=ink)

    ctx.move_to(W + 10, -10)
    ctx.line_to(785, 65)
    ctx.line_to(785, 1090)
    ctx.line_to(W + 10, 1090)
    ctx.close_path()
    fill_ink(ctx, brick_r, lw=3.6, ink=ink)

    for bx, by in ((32, 220), (145, 310), (48, 495), (168, 635), (42, 760),
                   (835, 240), (945, 360), (855, 535), (960, 680), (840, 835)):
        ctx.rectangle(bx, by, 54, 22)
        fill_ink(ctx, brick_d, lw=2.0, ink=ink)

    for wx, wy, lit in ((72, 260, False), (72, 540, True), (856, 260, True), (856, 560, False)):
        ctx.rectangle(wx, wy, 134, 152)
        fill_ink(ctx, hexc("#F8D476") if lit else hexc("#2D3A60") if night else hexc("#A8C8E0"), lw=3.0, ink=ink)
        line(ctx, wx + 67, wy, wx + 67, wy + 152, lw=3.2, col=ink)
        line(ctx, wx, wy + 76, wx + 134, wy + 76, lw=3.2, col=ink)
        ctx.rectangle(wx - 10, wy + 152, 154, 14)
        fill_ink(ctx, hexc("#3D364C") if night else hexc("#8E7A6E"), lw=2.6, ink=ink)

    # Wrought-iron NYC FIRE ESCAPES!
    for side_x, dir_s in ((295, -1), (785, 1)):
        for fy in (415, 705):
            bx0 = side_x if dir_s > 0 else side_x - 245
            ctx.rectangle(bx0, fy, 245, 16)
            fill_ink(ctx, iron, lw=2.8, ink=ink)
            line(ctx, bx0, fy - 48, bx0 + 245, fy - 48, lw=4.2, col=iron)
            for rx in range(int(bx0) + 18, int(bx0) + 245, 28):
                line(ctx, rx, fy - 48, rx, fy, lw=2.8, col=iron)
        x_top = side_x + dir_s * 65
        x_bot = side_x + dir_s * 185
        line(ctx, x_top, 430, x_bot, 705, lw=6.5, col=iron)
        line(ctx, x_top + dir_s * 24, 430, x_bot + dir_s * 24, 705, lw=6.5, col=iron)
        for k in range(7):
            u = (k + 0.5) / 7.0
            rx0 = x_top + (x_bot - x_top) * u
            ry0 = 430 + (705 - 430) * u
            line(ctx, rx0, ry0, rx0 + dir_s * 24, ry0, lw=3.2, col=iron)

    # --- GREEN METAL NYC DUMPSTER ON THE LEFT (where ScaredKid hides!) ---
    dx0, dy0, dw, dh = 18, 868, 288, 238
    dump_g = hexc("#2A6B52") if night else hexc("#398566")
    dump_d = hexc("#1D4E3C") if night else hexc("#29664E")
    lid_col = hexc("#252936")
    ctx.rectangle(dx0, dy0, dw, dh)
    fill_ink(ctx, dump_g, lw=3.6, ink=ink)
    ctx.move_to(dx0 - 12, dy0)
    ctx.line_to(dx0 + 18, dy0 - 34)
    ctx.line_to(dx0 + dw + 6, dy0 - 20)
    ctx.line_to(dx0 + dw + 10, dy0)
    ctx.close_path()
    fill_ink(ctx, lid_col, lw=3.4, ink=ink)
    for rx in (dx0 + 54, dx0 + 114, dx0 + 174, dx0 + 234):
        line(ctx, rx, dy0 + 14, rx, dy0 + dh - 14, lw=3.4, col=dump_d)
    ctx.rectangle(dx0 + 22, dy0 + 96, 86, 44)
    fill_ink(ctx, dump_d, lw=2.8, ink=ink)
    ctx.rectangle(dx0 - 6, dy0 + dh - 18, dw + 12, 18)
    fill_ink(ctx, dump_d, lw=3.0, ink=ink)

    # --- WET COBBLESTONE ALLEY FLOOR (y=1090..1920) ---
    cob0 = hexc("#364266") if night else hexc("#7A686E") if sun else hexc("#8E929E")
    cob1 = hexc("#222A44") if night else hexc("#54464E") if sun else hexc("#6B707C")
    _vgrad(ctx, 0, 1090, W, H - 1090, cob0, cob1)

    vp = (540, 520)
    ys = [1090, 1150, 1225, 1320, 1435, 1575, 1740, H + 10]
    for r in range(len(ys) - 1):
        y0, y1 = ys[r], ys[r + 1]
        line(ctx, 0, y0, W, y0, lw=2.0, col=ink, alpha=0.28)
        off = 55 if r % 2 else 0
        for xt in range(-100 + off, W + 160, 115):
            x0 = vp[0] + (xt - vp[0]) * (y0 - vp[1]) / (1090 - vp[1])
            x1 = vp[0] + (xt - vp[0]) * (y1 - vp[1]) / (1090 - vp[1])
            line(ctx, x0, y0, x1, y1, lw=2.0, col=ink, alpha=0.22)

    for px, py, prx, pry in ((230, 1340, 120, 26), (810, 1275, 105, 22), (480, 1660, 145, 28)):
        ellipse(ctx, px, py, prx, pry)
        fill_only(ctx, hexc("#5674B2") if night else hexc("#A8B4C8"), 0.28)

    # --- ONE WARM GLOWING AMBER STREETLAMP + FEATHERED GOLDEN LIGHT CONE! ---
    lamp_x, lamp_y = 668, 436
    ctx.move_to(785, 405)
    ctx.line_to(lamp_x, 405)
    ctx.line_to(lamp_x, lamp_y - 12)
    stroke(ctx, lw=9.0, col=iron)
    ctx.move_to(785, 468)
    ctx.curve_to(750, 425, 720, 412, lamp_x + 28, 405)
    stroke(ctx, lw=5.5, col=iron)

    # Layered soft feathered light cone (wide soft outer glow + brighter warm core!)
    base_a = 0.36 if night else 0.20
    for spread, mult in ((1.22, 0.42), (1.0, 0.65), (0.72, 0.50)):
        xl = 585 - 320 * spread
        xr = 585 + 320 * spread
        ctx.save()
        ctx.move_to(lamp_x - 22 * spread, lamp_y + 12)
        ctx.line_to(lamp_x + 22 * spread, lamp_y + 12)
        ctx.line_to(xr, 1540)
        ctx.line_to(xl, 1540)
        ctx.close_path()
        gc = cairo.LinearGradient(lamp_x, lamp_y, 585, 1540)
        a = base_a * mult
        gc.add_color_stop_rgba(0.0, 1.0, 0.86, 0.44, a)
        gc.add_color_stop_rgba(0.65, 1.0, 0.78, 0.34, a * 0.58)
        gc.add_color_stop_rgba(1.0, 1.0, 0.74, 0.30, 0.0)
        ctx.set_source(gc)
        ctx.fill()
        ctx.restore()

    # Warm golden spotlight pool shimmering on wet cobblestones!
    pool_cx, pool_cy = 585, 1445
    gp = cairo.RadialGradient(pool_cx, pool_cy, 40, pool_cx, pool_cy, 360)
    pool_a = 0.44 if night else 0.22
    gp.add_color_stop_rgba(0.0, 1.0, 0.85, 0.44, pool_a)
    gp.add_color_stop_rgba(0.55, 1.0, 0.76, 0.32, pool_a * 0.48)
    gp.add_color_stop_rgba(1.0, 1.0, 0.72, 0.28, 0.0)
    ctx.save()
    ctx.translate(pool_cx, pool_cy)
    ctx.scale(1.0, 0.42)
    ctx.translate(-pool_cx, -pool_cy)
    ctx.set_source(gp)
    ellipse(ctx, pool_cx, pool_cy, 360, 360)
    ctx.fill()
    ctx.restore()

    # Subtle wet cobblestone golden specular glints in the warm pool
    for gx, gy, gw in ((520, 1395, 58), (625, 1440, 74), (545, 1495, 62)):
        ellipse(ctx, gx, gy, gw, 5.5)
        fill_only(ctx, hexc("#FFE898"), 0.22 if night else 0.10)

    # Streetlamp bulb halo + lantern cap
    gh = cairo.RadialGradient(lamp_x, lamp_y + 6, 10, lamp_x, lamp_y + 6, 220)
    gh.add_color_stop_rgba(0.0, 1.0, 0.90, 0.50, 0.74 if night else 0.35)
    gh.add_color_stop_rgba(0.45, 1.0, 0.78, 0.32, 0.30 if night else 0.12)
    gh.add_color_stop_rgba(1.0, 1.0, 0.75, 0.28, 0.0)
    ctx.set_source(gh)
    ellipse(ctx, lamp_x, lamp_y + 6, 220, 220)
    ctx.fill()

    ctx.move_to(lamp_x - 32, lamp_y - 4)
    ctx.line_to(lamp_x, lamp_y - 26)
    ctx.line_to(lamp_x + 32, lamp_y - 4)
    ctx.close_path()
    fill_ink(ctx, iron, lw=3.0, ink=ink)
    ctx.move_to(lamp_x - 22, lamp_y - 4)
    ctx.line_to(lamp_x + 22, lamp_y - 4)
    ctx.line_to(lamp_x + 15, lamp_y + 24)
    ctx.line_to(lamp_x - 15, lamp_y + 24)
    ctx.close_path()
    fill_ink(ctx, hexc("#FFF2AE"), lw=2.8, ink=ink)


def fg_ny_alley(tod: str = "night") -> Image.Image:
    night = tod == "night"
    ink = hexc("#141322") if night else INK
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.rectangle(-25, 1735, 145, 210)
    fill_ink(ctx, hexc("#353D52") if night else hexc("#5E6676"), lw=4, ink=ink)
    ctx.rectangle(-30, 1720, 160, 24)
    fill_ink(ctx, hexc("#4A546E") if night else hexc("#7A8294"), lw=4, ink=ink)
    ctx.rectangle(945, 1755, 165, 195)
    fill_ink(ctx, hexc("#4A3838") if night else hexc("#8C6240"), lw=4, ink=ink)
    line(ctx, 945, 1815, 1110, 1815, lw=5, col=ink)
    line(ctx, 945, 1875, 1110, 1875, lw=5, col=ink)
    return _fg_to_pil(surf)


# Register both sets into toon_sets on import!
register_set("ny_street_fight", draw_ny_street_fight, fg_ny_street_fight)
register_set("ny_alley", draw_ny_alley, fg_ny_alley)
