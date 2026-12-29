#!/usr/bin/env python3
"""
paper_transitions.py (V4 — True Physical NamanRenders 1LMe8lTgAsM Paper-Cut Transitions)
Supports tactile physical torn-paper transitions:
  - 'split'         : Exact 1LMe8lTgAsM center-rip! A jagged white crack tears vertically down
                      the center, then BOTH physical paper halves slide & tilt outward with
                      thick deckle fibers and heavy blurred cast shadows over the next scene.
  - 'tear_slide_lr' : Old page physically slides/peels off to the right with ragged torn white
                      edge and deep 3D paper drop shadow revealing the new page underneath.
  - 'tear_slide_rl' : Old page physically slides/peels off to the left with ragged torn white edge.
  - 'iris_portal'   : Exact 1LMe8lTgAsM circular torn-paper portal wipe expanding from center
                      with rotating spiral shimmer ring into flashbacks/reveals.
  - 'lr' / 'rl'     : Crisp jagged horizontal torn-paper sweep with thick white fiber edge.
  - 'tb' / 'bt'     : Crisp jagged vertical torn-paper sweep.
"""
import math
import cv2
import numpy as np
from PIL import Image


def _ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, float(t)))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def _ease_out_quart(t: float) -> float:
    t = max(0.0, min(1.0, float(t)))
    return 1.0 - (1.0 - t) ** 4


def _jagged_offsets(length: int, amp: float = 20.0, seed: int = 7) -> np.ndarray:
    rng = np.random.default_rng(seed)
    # Multi-octave paper deckle tear (large rips + medium crags + tiny cotton fibers)
    s1 = max(12, length // 68)
    s2 = max(32, length // 22)
    s3 = max(90, length // 7)
    xs1 = np.linspace(0, s1 - 1, length)
    xs2 = np.linspace(0, s2 - 1, length)
    xs3 = np.linspace(0, s3 - 1, length)
    o1 = np.interp(xs1, np.arange(s1), rng.uniform(-amp * 0.65, amp * 0.65, s1))
    o2 = np.interp(xs2, np.arange(s2), rng.uniform(-amp * 0.35, amp * 0.35, s2))
    o3 = np.interp(xs3, np.arange(s3), rng.uniform(-amp * 0.14, amp * 0.14, s3))
    return (o1 + o2 + o3).astype(np.float32)


def _apply_soft_shadow(base_rgb: np.ndarray, occluder_mask: np.ndarray, dx: int = 12, dy: int = 10, blur: int = 27, strength: float = 0.48) -> np.ndarray:
    """Casts a realistic soft 3D paper drop shadow from occluder_mask onto base_rgb."""
    h, w = occluder_mask.shape
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    shifted = cv2.warpAffine(occluder_mask.astype(np.float32), M, (w, h), borderValue=0.0)
    k = blur if blur % 2 == 1 else blur + 1
    soft = cv2.GaussianBlur(shifted, (k, k), 0)
    # Shadow only visible outside the occluder itself
    vis_sh = np.clip(soft * (1.0 - occluder_mask.astype(np.float32)), 0.0, 1.0)
    out = base_rgb.astype(np.float32) * (1.0 - vis_sh[:, :, None] * strength)
    return np.clip(out, 0, 255).astype(np.uint8)


def _composite_center_rip_split(a: np.ndarray, b: np.ndarray, prog: float, seed: int = 7) -> np.ndarray:
    """
    Exact NamanRenders 1LMe8lTgAsM center paper-rip split (ref_seq_35s.jpg):
      - 0.00 -> 0.24: Crisp ragged white paper fracture rips vertically down center of old frame.
      - 0.24 -> 1.00: Left & right halves of old frame physically pull outward (dragging pixels!)
                      with ragged torn white paper deckle edges and soft cast shadows over new scene.
    """
    H, W, _ = a.shape
    jag = _jagged_offsets(H, amp=26.0, seed=seed)
    center = W * 0.5 + jag[:, None]
    xx = np.arange(W, dtype=np.float32)[None, :]
    yy = np.broadcast_to(np.arange(H, dtype=np.int32)[:, None], (H, W))

    if prog < 0.24:
        # Phase 1: Vertical fracture tears from top down the middle!
        crack_p = _ease_out_quart(prog / 0.24)
        crack_y = int(H * crack_p)
        out = a.copy()
        dist = np.abs(xx - center)
        in_y = (np.arange(H)[:, None]) <= crack_y
        # Tiny gap opening (4px -> 14px) with crisp white fiber edges
        gap = 3.0 + 10.0 * crack_p
        crack_gap = in_y & (dist < gap * 0.45)
        crack_rim = in_y & (dist >= gap * 0.45) & (dist < gap * 1.45)
        out[crack_gap] = (b[crack_gap].astype(np.float32) * 0.65).astype(np.uint8)
        out[crack_rim] = np.array([248, 244, 236], dtype=np.uint8)
        return out

    # Phase 2: Physical separation of both torn paper halves!
    p2 = _ease_in_out_cubic((prog - 0.24) / 0.76)
    shift = int(round(6 + p2 * (W * 0.58)))
    # Slight vertical stagger for handmade physical tear feel
    dy_l = int(round(-p2 * 18))
    dy_r = int(round(p2 * 14))

    left_bound = center - shift
    right_bound = center + shift

    mask_l = xx < left_bound
    mask_r = xx >= right_bound
    occ = (mask_l | mask_r)

    # Start with new scene + realistic blurred cast shadows from BOTH torn paper halves
    out = _apply_soft_shadow(b, mask_l, dx=16, dy=8, blur=31, strength=0.48)
    out = _apply_soft_shadow(out, mask_r, dx=-16, dy=8, blur=31, strength=0.48)

    # Paste physically shifted pixels of old scene on left half & right half
    src_xl = np.broadcast_to(np.clip(np.round(xx + shift).astype(np.int32), 0, W - 1), (H, W))
    src_yl = np.clip(yy - dy_l, 0, H - 1)
    out[mask_l] = a[src_yl[mask_l], src_xl[mask_l]]

    src_xr = np.broadcast_to(np.clip(np.round(xx - shift).astype(np.int32), 0, W - 1), (H, W))
    src_yr = np.clip(yy - dy_r, 0, H - 1)
    out[mask_r] = a[src_yr[mask_r], src_xr[mask_r]]

    # Thick ragged white torn-paper fiber deckle edges on BOTH halves
    edge_w = 15.0
    rim_l = (xx >= left_bound - edge_w) & (xx < left_bound + 2.0)
    rim_r = (xx >= right_bound - 2.0) & (xx < right_bound + edge_w)
    # Subtle fibrous highlight & cream-white cotton paper tone
    paper_white = np.array([249, 245, 238], dtype=np.uint8)
    out[rim_l | rim_r] = paper_white
    # Thin inner fiber crease line
    crease_l = (xx >= left_bound - edge_w - 2.5) & (xx < left_bound - edge_w)
    crease_r = (xx >= right_bound + edge_w) & (xx < right_bound + edge_w + 2.5)
    out[crease_l | crease_r] = (out[crease_l | crease_r].astype(np.float32) * 0.80).astype(np.uint8)
    return out


def _composite_tear_slide(a: np.ndarray, b: np.ndarray, prog: float, direction: str = "lr", seed: int = 7) -> np.ndarray:
    """Old paper sheet physically slides/peels away with ragged torn white edge + deep cast shadow."""
    H, W, _ = a.shape
    p = _ease_in_out_cubic(prog)
    jag = _jagged_offsets(H, amp=22.0, seed=seed)
    xx = np.arange(W, dtype=np.float32)[None, :]
    yy = np.broadcast_to(np.arange(H, dtype=np.int32)[:, None], (H, W))
    shift = int(round(p * (W + 70)))

    if direction == "lr":
        # Old page peels rightward off-screen, revealing B from left -> right
        bound = shift - 25 + jag[:, None]
        mask_a = xx >= bound
        out = _apply_soft_shadow(b, mask_a, dx=-18, dy=8, blur=31, strength=0.46)
        src_x = np.broadcast_to(np.clip(np.round(xx - shift).astype(np.int32), 0, W - 1), (H, W))
        out[mask_a] = a[yy[mask_a], src_x[mask_a]]
        rim = (xx >= bound - 2.0) & (xx < bound + 14.0)
    else:
        # Old page peels leftward off-screen, revealing B from right -> left
        bound = (W - shift + 25) + jag[:, None]
        mask_a = xx < bound
        out = _apply_soft_shadow(b, mask_a, dx=18, dy=8, blur=31, strength=0.46)
        src_x = np.broadcast_to(np.clip(np.round(xx + shift).astype(np.int32), 0, W - 1), (H, W))
        out[mask_a] = a[yy[mask_a], src_x[mask_a]]
        rim = (xx >= bound - 14.0) & (xx < bound + 2.0)

    out[rim] = np.array([249, 245, 238], dtype=np.uint8)
    return out


def _composite_iris_portal(a: np.ndarray, b: np.ndarray, prog: float, seed: int = 23) -> np.ndarray:
    """
    Exact NamanRenders circular paper-portal iris transition (contact_24.jpg Panel 9):
    A jagged white torn-paper circle opens smoothly from center revealing the new emotional shot.
    """
    H, W, _ = a.shape
    p = _ease_in_out_cubic(prog)
    cy, cx = H * 0.48, W * 0.50
    max_r = math.hypot(cx, max(cy, H - cy)) + 60.0
    r_now = p * max_r

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = xx - cx
    dy = yy - cy
    dist = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)

    # Organic torn-paper circular wobble + slow rotation
    wobble = (
        9.0 * np.sin(ang * 13.0 + seed + p * 3.0)
        + 5.0 * np.cos(ang * 29.0 - seed * 1.7)
        + 3.0 * np.sin(ang * 47.0 + seed * 0.5)
    )
    eff_r = r_now + wobble

    mask_b = dist < eff_r
    rim = (dist >= eff_r - 12.0) & (dist < eff_r + 5.0)
    sh = (dist >= eff_r + 5.0) & (dist < eff_r + 30.0)

    out = a.copy()
    # Soft outer shadow on old frame around the expanding paper portal
    out[sh] = (out[sh].astype(np.float32) * 0.68).astype(np.uint8)
    out[mask_b] = b[mask_b]
    out[rim] = np.array([249, 245, 238], dtype=np.uint8)
    return out


def _tear_mask_and_edge(H: int, W: int, axis: str, pos: float, flip: bool = False, seed: int = 7, edge_px: int = 14):
    if axis == "x":
        jag = _jagged_offsets(H, amp=20.0, seed=seed)
        boundary = pos + jag[:, None]
        grid = np.arange(W, dtype=np.float32)[None, :]
    else:
        jag = _jagged_offsets(W, amp=20.0, seed=seed)
        boundary = pos + jag[None, :]
        grid = np.arange(H, dtype=np.float32)[:, None]

    dist = (boundary - grid) if not flip else (grid - boundary)
    mask_b = dist >= 0.0
    rim = (dist >= -edge_px) & (dist < edge_px * 0.45)
    shadow = (dist < -edge_px) & (dist >= -(edge_px + 28))
    return mask_b, rim, shadow


def _zigzag_offsets(length: int, amp: float = 70.0, seg: int = 9, seed: int = 7) -> np.ndarray:
    """Big lightning-bolt crack (reference M7glvE8k7Hc ~18s: white zig-zag splits the frame)."""
    rng = np.random.default_rng(seed)
    knots = np.linspace(0, length - 1, seg + 1)
    vals = np.array([(amp if i % 2 else -amp) * rng.uniform(0.55, 1.0) for i in range(seg + 1)], np.float32)
    vals[0] *= 0.3
    return np.interp(np.arange(length), knots, vals).astype(np.float32) + _jagged_offsets(length, amp=8.0, seed=seed)


def _composite_zigzag_split(a: np.ndarray, b: np.ndarray, prog: float, seed: int = 7) -> np.ndarray:
    H, W, _ = a.shape
    jag = _zigzag_offsets(H, seed=seed)
    center = W * 0.5 + jag[:, None]
    xx = np.arange(W, dtype=np.float32)[None, :]
    yy = np.broadcast_to(np.arange(H, dtype=np.int32)[:, None], (H, W))
    if prog < 0.30:
        crack_p = _ease_out_quart(prog / 0.30)
        crack_y = int(H * crack_p)
        out = a.copy()
        dist = np.abs(xx - center)
        in_y = (np.arange(H)[:, None]) <= crack_y
        core = in_y & (dist < 4.0 + 6.0 * crack_p)
        glow = in_y & (dist >= 4.0 + 6.0 * crack_p) & (dist < 14.0 + 10.0 * crack_p)
        out[glow] = (out[glow].astype(np.float32) * 0.55 + 255 * 0.45).astype(np.uint8)
        out[core] = np.array([252, 250, 246], np.uint8)
        return out
    p2 = _ease_in_out_cubic((prog - 0.30) / 0.70)
    shift = int(round(8 + p2 * (W * 0.62)))
    mask_l = xx < center - shift
    mask_r = xx >= center + shift
    out = _apply_soft_shadow(b, mask_l, dx=16, dy=8, blur=31, strength=0.5)
    out = _apply_soft_shadow(out, mask_r, dx=-16, dy=8, blur=31, strength=0.5)
    src_xl = np.broadcast_to(np.clip(np.round(xx + shift).astype(np.int32), 0, W - 1), (H, W))
    src_xr = np.broadcast_to(np.clip(np.round(xx - shift).astype(np.int32), 0, W - 1), (H, W))
    out[mask_l] = a[yy[mask_l], src_xl[mask_l]]
    out[mask_r] = a[yy[mask_r], src_xr[mask_r]]
    rim = ((xx >= center - shift - 9) & (xx < center - shift)) | ((xx >= center + shift) & (xx < center + shift + 9))
    out[rim] = np.array([250, 247, 240], np.uint8)
    return out


def _composite_whip(a: np.ndarray, b: np.ndarray, prog: float, direction: str = "lr") -> np.ndarray:
    """Fast whip-pan: A slides out, B slides in, with speed-matched horizontal motion blur."""
    H, W, _ = a.shape
    p = _ease_in_out_cubic(prog)
    sgn = -1 if direction == "lr" else 1     # lr = camera whips right -> content moves left
    off = int(round(p * W)) * sgn
    k = int(6 + 90 * math.sin(math.pi * prog))
    k += 1 - k % 2
    canvas = np.zeros((H, W * 2, 3), np.uint8)
    if sgn < 0:
        canvas[:, :W], canvas[:, W:] = a, b
        x0 = -off
    else:
        canvas[:, :W], canvas[:, W:] = b, a
        x0 = W - off
    view = canvas[:, x0:x0 + W]
    if view.shape[1] < W:
        view = np.pad(view, ((0, 0), (0, W - view.shape[1]), (0, 0)), mode="edge")
    if k > 2:
        view = cv2.blur(view, (k, 1))
    return view


def composite_torn_transition(
    img_a: Image.Image,
    img_b: Image.Image,
    prog: float,
    mode: str = "tear_slide_lr",
    seed: int = 7,
) -> Image.Image:
    """Blends PIL RGB frames img_a -> img_b with authentic NamanRenders physical torn-paper craft."""
    prog = max(0.0, min(1.0, float(prog)))
    if prog <= 0.002:
        return img_a
    if prog >= 0.998:
        return img_b

    a = np.asarray(img_a.convert("RGB"), dtype=np.uint8)
    b = np.asarray(img_b.convert("RGB"), dtype=np.uint8)
    H, W, _ = a.shape

    if mode == "split":
        return Image.fromarray(_composite_center_rip_split(a, b, prog, seed=seed), mode="RGB")
    if mode == "tear_slide_lr":
        return Image.fromarray(_composite_tear_slide(a, b, prog, direction="lr", seed=seed), mode="RGB")
    if mode == "tear_slide_rl":
        return Image.fromarray(_composite_tear_slide(a, b, prog, direction="rl", seed=seed), mode="RGB")
    if mode == "iris_portal":
        return Image.fromarray(_composite_iris_portal(a, b, prog, seed=seed), mode="RGB")
    if mode == "dissolve":
        p = _ease_in_out_cubic(prog)
        return Image.fromarray((a.astype(np.float32) * (1 - p) + b.astype(np.float32) * p).astype(np.uint8), mode="RGB")
    if mode == "zigzag_split":
        return Image.fromarray(_composite_zigzag_split(a, b, prog, seed=seed), mode="RGB")
    if mode in ("whip_lr", "whip_rl"):
        return Image.fromarray(_composite_whip(a, b, prog, direction=mode[-2:]), mode="RGB")

    p = _ease_in_out_cubic(prog)
    out = a.copy()
    if mode == "lr":
        pos = p * (W + 60) - 30
        mask_b, rim, shadow = _tear_mask_and_edge(H, W, "x", pos, flip=False, seed=seed)
    elif mode == "rl":
        pos = (1.0 - p) * (W + 60) - 30
        mask_b, rim, shadow = _tear_mask_and_edge(H, W, "x", pos, flip=True, seed=seed)
    elif mode == "tb":
        pos = p * (H + 60) - 30
        mask_b, rim, shadow = _tear_mask_and_edge(H, W, "y", pos, flip=False, seed=seed)
    else:  # 'bt'
        pos = (1.0 - p) * (H + 60) - 30
        mask_b, rim, shadow = _tear_mask_and_edge(H, W, "y", pos, flip=True, seed=seed)

    out[mask_b] = b[mask_b]
    out[shadow] = (out[shadow].astype(np.float32) * 0.62).astype(np.uint8)
    out[rim] = np.array([249, 245, 238], dtype=np.uint8)
    return Image.fromarray(out, mode="RGB")
