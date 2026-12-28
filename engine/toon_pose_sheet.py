import sys, math
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toon_rig import cairo, hexc
from toon_cast import Doraemon, Nobita, draw_chabudai, draw_plate, draw_dorayaki
import numpy as np
from PIL import Image

def to_pil(surf):
    surf.flush()
    w, h = surf.get_width(), surf.get_height()
    a = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(h, w, 4)
    return Image.fromarray(a[:, :, [2, 1, 0]].copy())

out = sys.argv[1]
D, N = Doraemon(), Nobita()
cells = [
    (D, "stand", "happy"), (D, "rps_ready", "determined"), (D, "rps_throw", "laugh"), (D, "look_hand", "surprised"),
    (D, "eat", "eat"), (D, "cheer", "laugh"), (D, "hold_tv", "neutral"), (D, "wipe_tears", "cry"),
    (D, "break_apart", "smile"), (D, "give_r", "sad_smile"), (D, "sit", "wail"), (D, "stand", "shock"),
    (N, "stand", "happy"), (N, "rps_ready", "determined"), (N, "rps_scissors", "smile"), (N, "slump", "lost"),
    (N, "scratch_head", "shy"), (N, "sit", "talk_soft"), (N, "break_apart", "smile"), (N, "offer_r", "sad_smile"),
    (N, "receive", "surprised"), (N, "hold_half_eat", "eat"), (N, "stand", "cry"), (N, "lie", "sleep"),
]
cw, ch = 420, 820
cols = 6
rows = (len(cells) + cols - 1) // cols
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, cw * cols, ch * rows)
ctx = cairo.Context(surf)
ctx.set_source_rgb(*hexc("#F3E6C4"))
ctx.paint()
for i, (c, pose, expr) in enumerate(cells):
    gx, gy = (i % cols) * cw, (i // cols) * ch
    st = dict(c.defaults)
    st.update(c.poses[pose]); st.update(c.exprs[expr])
    st.update(x=gx + cw / 2, y=gy + ch - 40, s=0.95 if c is D else 0.95, t=0.5, breath=0.0)
    if pose == "lie":
        st.update(y=gy + ch - 200, s=0.6, zzz=1.0)
    c.draw(ctx, st)
    ctx.set_source_rgb(0, 0, 0)
    ctx.select_font_face("Sans")
    ctx.set_font_size(22)
    ctx.move_to(gx + 10, gy + 28)
    ctx.show_text(f"{c.name}:{pose}/{expr}")
# props row check
to_pil(surf).save(out)
print("ok", out)
