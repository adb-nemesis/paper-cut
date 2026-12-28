#!/usr/bin/env python3
# !!! LEGACY (paper-cut-story v1) — DO NOT USE FOR NEW EPISODES. Use engine/toon_*.py (see SKILL.md). !!!
"""
cutout_rig.py (V4 — True 2D Cutout Puppet Rigging + Living Face Acting + Dynamic Camera Engine)
Replaces flickering 4-frame GIF sprite sheets with TRUE After-Effects-style 2D cutout animation:
  - Hierarchical multi-part puppet rigs (grounded torso + subtle breathing + pivoting arms/props
    around exact anatomical shoulder joints + smoothly nodding/tilting/swappable heads!).
  - Subtle 2.5D layered paper-cutout elevation shadow (gives genuine physical layered-paper depth
    without ANY ugly white sticker borders!).
  - Living Face Acting Engine: natural smooth blinking eyelids (calibrated directly to the head's
    sampled skin color!), subtle pupil gaze tracking, and animated glistening teardrops streaming
    down cheeks (exact 1LMe8lTgAsM Nobita/Doraemon crying effect!).
  - Cinematic 2D Camera Rig: bold 1.55x->1.00x pull-outs, 1.00x->1.52x emotional push-ins,
    pan-and-crop character isolation, and smooth cubic/spring motion curves!
"""
import math
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, float(u)))
    return u * u * (3.0 - 2.0 * u)


def ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, float(u)))
    return 1.0 - (1.0 - u) ** 3


def spring_pop(u: float) -> float:
    u = max(0.0, min(1.0, float(u)))
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    return 1.0 - math.exp(-7.5 * u) * math.cos(10.5 * u)


def resize_to_height(img: Image.Image, target_h: int) -> Image.Image:
    if img.height <= 0 or target_h <= 0:
        return img
    scale = target_h / float(img.height)
    nw = max(4, int(round(img.width * scale)))
    return img.resize((nw, target_h), Image.Resampling.LANCZOS)


def apply_alpha(img: Image.Image, alpha: float) -> Image.Image:
    if alpha >= 0.995:
        return img
    out = img.copy()
    a = out.split()[3].point(lambda p: int(p * max(0.0, min(1.0, alpha))))
    out.putalpha(a)
    return out


# ---------------------------------------------------------------------------
# 1. SUBTLE 2.5D LAYERED PAPER ELEVATION SHADOW + PIVOT ROTATION COMPOSITOR
# ---------------------------------------------------------------------------
def composite_pivoted_part(
    canvas: Image.Image,
    part: Image.Image,
    pivot_src_rel: Tuple[float, float],
    dest_pivot_xy: Tuple[float, float],
    angle_deg: float = 0.0,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
    flip_x: bool = False,
    alpha: float = 1.0,
    paper_shadow: bool = True,
    shadow_offset: Tuple[int, int] = (5, 7),
    shadow_alpha: float = 0.24,
):
    """
    Composites a single 2D puppet cutout part rotated cleanly around an exact anatomical pivot
    (pivot_src_rel in [0..1, 0..1] of part dimensions) and anchored onto dest_pivot_xy!
    Optionally casts a crisp subtle 2.5D layered-paper drop shadow onto the scene behind it.
    """
    if alpha <= 0.02 or part is None:
        return
    im = part
    px_rel, py_rel = pivot_src_rel
    if flip_x:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        px_rel = 1.0 - px_rel

    nw = max(4, int(round(im.width * abs(scale_x))))
    nh = max(4, int(round(im.height * abs(scale_y))))
    if nw != im.width or nh != im.height:
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)

    pw, ph = im.size
    piv_x = pw * px_rel
    piv_y = ph * py_rel

    # Embed inside generous padded canvas centered on pivot so rotation stays 100% crisp & centered!
    rad = int(math.ceil(math.hypot(max(piv_x, pw - piv_x), max(piv_y, ph - piv_y)))) + 18
    box = rad * 2
    padded = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    paste_x = int(round(rad - piv_x))
    paste_y = int(round(rad - piv_y))
    padded.alpha_composite(im, dest=(paste_x, paste_y))

    if abs(angle_deg) > 0.05:
        padded = padded.rotate(-angle_deg, resample=Image.BICUBIC, expand=False, center=(rad, rad))

    if alpha < 0.995:
        padded = apply_alpha(padded, alpha)

    dx_i = int(round(dest_pivot_xy[0] - rad))
    dy_i = int(round(dest_pivot_xy[1] - rad))

    # Subtle 2.5D physical layered-paper shadow (gives authentic NamanRenders paper depth!)
    if paper_shadow and shadow_alpha > 0.01:
        a_ch = padded.split()[3]
        sh_a = a_ch.point(lambda p: int(p * shadow_alpha))
        sh_layer = Image.new("RGBA", padded.size, (32, 22, 12, 0))
        sh_layer.putalpha(sh_a)
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=4.0))
        canvas.alpha_composite(sh_layer, dest=(dx_i + shadow_offset[0], dy_i + shadow_offset[1]))

    canvas.alpha_composite(padded, dest=(dx_i, dy_i))


def draw_ground_shadow(canvas: Image.Image, x: float, y: float, rx: float, alpha: float = 1.0):
    """Soft floor contact shadow directly beneath character feet."""
    if alpha <= 0.02 or rx <= 2:
        return
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    ry = max(7.0, rx * 0.17)
    d.ellipse([x - rx, y - ry * 0.55, x + rx, y + ry * 0.85], fill=(34, 24, 14, int(68 * alpha)))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=7.5))
    canvas.alpha_composite(sh)


# ---------------------------------------------------------------------------
# 2. LIVING FACE ACTING OVERLAYS (NATURAL BLINKS, CRYING TEARS, BLUSH)
# ---------------------------------------------------------------------------
def sample_skin_color(head_rgba: Image.Image, rel_xy: Tuple[float, float] = (0.50, 0.72)) -> Tuple[int, int, int]:
    """Samples median warm skin RGB directly from the character's canonical head cutout."""
    arr = np.array(head_rgba, dtype=np.uint8)
    h, w = arr.shape[:2]
    cx, cy = int(w * rel_xy[0]), int(h * rel_xy[1])
    patch = arr[max(0, cy - 12) : min(h, cy + 12), max(0, cx - 12) : min(w, cx + 12)]
    valid = patch[patch[:, :, 3] > 200][:, :3]
    if len(valid) > 10:
        med = np.median(valid, axis=0)
        return (int(med[0]), int(med[1]), int(med[2]))
    return (248, 206, 174)


def draw_head_blink_and_tears(
    head_rgba: Image.Image,
    eye_boxes: List[Tuple[float, float, float, float]],
    blink_amt: float = 0.0,
    tear_t: float = -1.0,
    skin_rgb: Optional[Tuple[int, int, int]] = None,
    sleepy_lid: float = 0.0,
    ink_w: int = 4,
) -> Image.Image:
    """
    Animates natural smooth eyelid blinks (or heavy exhausted half-closed lids) AND
    glistening streaming teardrops directly onto a canonical character head cutout!
    eye_boxes: list of (x0_rel, y0_rel, x1_rel, y1_rel) for left & right eyes.
    """
    if blink_amt <= 0.02 and sleepy_lid <= 0.02 and tear_t < 0.0:
        return head_rgba

    out = head_rgba.copy()
    w, h = out.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    skin = skin_rgb if skin_rgb else sample_skin_color(head_rgba)

    lid_cover = max(blink_amt, sleepy_lid)
    if lid_cover > 0.02:
        for (ex0, ey0, ex1, ey1) in eye_boxes:
            x0, y0 = ex0 * w, ey0 * h
            x1, y1 = ex1 * w, ey1 * h
            eh = y1 - y0
            y_lid = y0 + eh * min(1.05, lid_cover)
            # Soft curved skin-matched eyelid cover
            d.rounded_rectangle([x0 - 2, y0 - 2, x1 + 2, y_lid], radius=max(2, int(eh * 0.25)), fill=(*skin, 252))
            # Crisp thin hand-inked charcoal lash line at lower eyelid edge
            curve_y = y_lid + (3.0 if blink_amt > 0.75 else 0.0)
            d.line([(x0 - 1, y_lid), ((x0 + x1) * 0.5, curve_y), (x1 + 1, y_lid)], fill=(38, 30, 28, 242), width=max(2, ink_w))

    # Glistening NamanRenders-style animated crying tears (welling at lower eyelid + streaming down cheeks!)
    if tear_t >= 0.0:
        for idx, (ex0, ey0, ex1, ey1) in enumerate(eye_boxes):
            ecx = (ex0 + ex1) * 0.5 * w
            eby = ey1 * h
            ew = (ex1 - ex0) * w
            # 1. Shimmering tear puddle pooling along bottom eye rim
            puddle_a = int(min(1.0, tear_t / 0.45) * 195)
            d.ellipse([ex0 * w + ew * 0.08, eby - ew * 0.14, ex1 * w - ew * 0.08, eby + ew * 0.14], fill=(182, 224, 248, puddle_a))
            d.ellipse([ecx - ew * 0.18, eby - ew * 0.06, ecx - ew * 0.02, eby + ew * 0.05], fill=(255, 255, 255, int(puddle_a * 0.9)))

            # 2. Continuous falling teardrops (2 staggered streams per eye, exact 1LMe8lTgAsM ref_seq_35s.jpg!)
            for drop_k in range(2):
                cycle = (tear_t + idx * 0.55 + drop_k * 0.95) % 1.85
                dp = cycle / 1.85
                if tear_t > idx * 0.25 + drop_k * 0.5:
                    tx = ecx + (idx * 2 - 1) * ew * 0.12 + math.sin(dp * math.pi * 2.0) * 2.5
                    ty = eby + dp * (h * 0.30)
                    r = max(4.5, ew * 0.19) * (1.0 - 0.18 * dp)
                    fade = min(1.0, dp / 0.12) * (1.0 if dp < 0.80 else max(0.0, (1.0 - dp) / 0.20))
                    da = int(215 * fade)
                    if da > 12:
                        # Faint translucent tear streak trail above drop
                        d.line([(tx, eby), (tx, ty)], fill=(190, 230, 252, int(90 * fade)), width=max(2, int(r * 0.65)))
                        # Teardrop bead + specular white dot
                        pts = [(tx, ty - r * 1.5), (tx + r * 0.85, ty + r * 0.2), (tx, ty + r), (tx - r * 0.85, ty + r * 0.2)]
                        d.polygon(pts, fill=(182, 226, 252, da))
                        d.ellipse([tx - r * 0.85, ty - r * 0.2, tx + r * 0.85, ty + r * 1.05], fill=(182, 226, 252, da), outline=(92, 134, 168, int(da * 0.85)), width=max(1, ink_w // 2))
                        d.ellipse([tx - r * 0.30, ty + r * 0.05, tx - r * 0.02, ty + r * 0.42], fill=(255, 255, 255, min(255, int(da * 1.1))))

    out.alpha_composite(ov)
    return out


def natural_blink_curve(t: float, period: float = 2.8, offset: float = 0.7) -> float:
    """Returns 0..1 natural blink intensity every `period` seconds (~0.18s duration)."""
    ph = (t + offset) % period
    if ph < 0.18:
        return math.sin((ph / 0.18) * math.pi) ** 1.15
    return 0.0


# ---------------------------------------------------------------------------
# 3. HIERARCHICAL 2D CUTOUT PUPPET COMPOSITOR
# ---------------------------------------------------------------------------
def draw_rigged_puppet(
    canvas: Image.Image,
    body: Image.Image,
    head: Image.Image,
    x: float,
    y: float,
    scale: float = 1.0,
    flip_x: bool = False,
    neck_on_body_rel: Tuple[float, float] = (0.50, 0.06),
    neck_on_head_rel: Tuple[float, float] = (0.50, 0.90),
    head_scale: float = 1.0,
    head_angle: float = 0.0,
    body_angle: float = 0.0,
    body_bob_y: float = 0.0,
    breath_amp: float = 0.012,
    t: float = 0.0,
    arms_back: Optional[List[Dict]] = None,
    arms_front: Optional[List[Dict]] = None,
    alpha: float = 1.0,
    shadow_rx_scale: float = 0.42,
):
    """
    Renders a full hierarchical 2D cutout puppet (ground shadow + back arms + breathing torso +
    pivoting head + front arms/props) with ZERO flickering and crisp 2.5D layered-paper depth!
    Each arm dict in arms_back / arms_front:
      {
        "img": PIL.RGBA,
        "shoulder_on_body_rel": (rx, ry),  # anchor point on body [0..1]
        "pivot_on_arm_rel": (px, py),      # shoulder pivot on arm cutout [0..1]
        "angle": deg,                      # rotation angle in degrees
        "scale": 1.0,                      # relative to puppet scale
      }
    """
    if alpha <= 0.02:
        return

    bw = body.width * scale
    bh = body.height * scale
    breath = 1.0 + math.sin(t * 2.6) * breath_amp
    sx = scale * (1.0 - (breath - 1.0) * 0.4)
    sy = scale * breath

    # Grounded foot-contact shadow
    draw_ground_shadow(canvas, x=x, y=y, rx=max(26.0, bw * shadow_rx_scale), alpha=alpha)

    # Compute world position of an anatomical anchor point (rx, ry) on the rotated/scaled body
    rad_b = math.radians(body_angle)
    cos_b, sin_b = math.cos(rad_b), math.sin(rad_b)
    foot_xy = (x, y + body_bob_y)

    def body_anchor_world(rx: float, ry: float) -> Tuple[float, float]:
        eff_rx = (1.0 - rx) if flip_x else rx
        lx = (eff_rx - 0.5) * (body.width * sx)
        ly = (ry - 1.0) * (body.height * sy)
        wx = foot_xy[0] + lx * cos_b - ly * sin_b
        wy = foot_xy[1] + lx * sin_b + ly * cos_b
        return (wx, wy)

    # 1. Back arms (behind torso)
    if arms_back:
        for arm in arms_back:
            ax, ay = body_anchor_world(*arm["shoulder_on_body_rel"])
            a_ang = -arm.get("angle", 0.0) if flip_x else arm.get("angle", 0.0)
            composite_pivoted_part(
                canvas,
                arm["img"],
                pivot_src_rel=arm["pivot_on_arm_rel"],
                dest_pivot_xy=(ax, ay),
                angle_deg=body_angle + a_ang,
                scale_x=scale * arm.get("scale", 1.0),
                scale_y=scale * arm.get("scale", 1.0),
                flip_x=flip_x ^ bool(arm.get("flip_x", False)),
                alpha=alpha,
                paper_shadow=True,
                shadow_alpha=0.22,
            )

    # 2. Torso + Legs body grounded at bottom-center (0.5, 1.0)
    composite_pivoted_part(
        canvas,
        body,
        pivot_src_rel=(0.50, 1.00),
        dest_pivot_xy=foot_xy,
        angle_deg=body_angle,
        scale_x=sx,
        scale_y=sy,
        flip_x=flip_x,
        alpha=alpha,
        paper_shadow=True,
        shadow_alpha=0.24,
    )

    # 3. Front arms / props (in front of torso, cleanly tucked behind head/chin so waves never clip cheeks!)
    if arms_front:
        for arm in arms_front:
            ax, ay = body_anchor_world(*arm["shoulder_on_body_rel"])
            a_ang = -arm.get("angle", 0.0) if flip_x else arm.get("angle", 0.0)
            composite_pivoted_part(
                canvas,
                arm["img"],
                pivot_src_rel=arm["pivot_on_arm_rel"],
                dest_pivot_xy=(ax, ay),
                angle_deg=body_angle + a_ang,
                scale_x=scale * arm.get("scale", 1.0),
                scale_y=scale * arm.get("scale", 1.0),
                flip_x=flip_x ^ bool(arm.get("flip_x", False)),
                alpha=alpha,
                paper_shadow=True,
                shadow_alpha=0.20,
            )

    # 4. Head pinned smoothly to neck anchor (drawn cleanly above collar & shoulder joints!)
    if head is not None:
        nx, ny = body_anchor_world(*neck_on_body_rel)
        h_ang = -head_angle if flip_x else head_angle
        composite_pivoted_part(
            canvas,
            head,
            pivot_src_rel=neck_on_head_rel,
            dest_pivot_xy=(nx, ny),
            angle_deg=body_angle + h_ang,
            scale_x=scale * head_scale,
            scale_y=scale * head_scale,
            flip_x=flip_x,
            alpha=alpha,
            paper_shadow=True,
            shadow_alpha=0.20,
        )


# ---------------------------------------------------------------------------
# 4. DYNAMIC CINEMATIC CAMERA RIG (EXACT 1LMe8lTgAsM 1.55x ZOOMS & PANS!)
# ---------------------------------------------------------------------------
def apply_camera_transform(
    stage_rgb: Image.Image,
    out_w: int,
    out_h: int,
    zoom: float = 1.0,
    focus_x: float = 0.5,
    focus_y: float = 0.5,
    shake_x: float = 0.0,
    shake_y: float = 0.0,
) -> Image.Image:
    """
    Crops & scales a full-resolution stage frame with bold NamanRenders camera storytelling:
    zoom=1.55 punches tight onto a character's face/reaction; zoom=1.00 reveals the full room!
    focus_x, focus_y in [0..1] specify which point on the stage stays centered.
    """
    sw, sh = stage_rgb.size
    zoom = max(1.0, float(zoom))
    crop_w = sw / zoom
    crop_h = sh / zoom

    cx = focus_x * sw + shake_x
    cy = focus_y * sh + shake_y
    x0 = max(0.0, min(sw - crop_w, cx - crop_w * 0.5))
    y0 = max(0.0, min(sh - crop_h, cy - crop_h * 0.5))

    cropped = stage_rgb.crop((x0, y0, x0 + crop_w, y0 + crop_h))
    if cropped.size != (out_w, out_h):
        return cropped.resize((out_w, out_h), Image.Resampling.BICUBIC)
    return cropped
