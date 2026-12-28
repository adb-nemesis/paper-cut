#!/usr/bin/env python3
"""
toon_verify.py — Mandatory final delivery check for an episode.

    .venv/bin/python3 engine/toon_verify.py episodes/006-why-nobita-always-lost

Checks: mp4 exists, 1080x1920 @30fps h264 yuv420p + AAC 44.1k stereo, duration ~= VO, full decode,
no clipping (max_volume <= -1 dB), QA sheet + 4K cover exist; writes out/final_contact_sheet.png
(1 fps) which MUST be inspected with read_file before telling the user it's done.
"""
import glob
import json
import os
import re
import subprocess
import sys


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    ep = os.path.abspath(sys.argv[1])
    out = os.path.join(ep, "out")
    mp4s = sorted(glob.glob(os.path.join(out, "*_sfx_only.mp4")))
    fails = []
    if not mp4s:
        print("[verify] FAIL: no *_sfx_only.mp4 in", out)
        return 1
    mp4 = mp4s[0]
    vt = json.load(open(os.path.join(ep, "audio", "voice_timing.json")))
    pr = json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4]).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    if (v["width"], v["height"]) != (1080, 1920):
        fails.append(f"resolution {v['width']}x{v['height']}")
    if v["r_frame_rate"] != "30/1":
        fails.append(f"fps {v['r_frame_rate']}")
    if v["codec_name"] != "h264" or v.get("pix_fmt") != "yuv420p":
        fails.append(f"video {v['codec_name']}/{v.get('pix_fmt')}")
    if not a or a["codec_name"] != "aac" or a["sample_rate"] != "44100" or a["channels"] != 2:
        fails.append("audio must be AAC 44.1k stereo")
    dur = float(pr["format"]["duration"])
    if abs(dur - float(vt["duration"])) > 0.5:
        fails.append(f"duration {dur:.2f}s vs VO {vt['duration']:.2f}s")
    if sh(["ffmpeg", "-v", "error", "-i", mp4, "-f", "null", "-"]).stderr.strip():
        fails.append("decode errors")
    vol = sh(["ffmpeg", "-i", mp4, "-af", "volumedetect", "-vn", "-f", "null", "-"]).stderr
    m = re.search(r"max_volume: (-?[\d.]+) dB", vol)
    mx = float(m.group(1)) if m else 0.0
    if mx > -1.0:
        fails.append(f"clipping risk max_volume {mx} dB")
    for pat in ("*_qa_12frame.png", "*_cover_4k.png"):
        if not glob.glob(os.path.join(out, pat)):
            fails.append(f"missing {pat}")
    sheet = os.path.join(out, "final_contact_sheet.png")
    sh(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vf", "fps=1,scale=180:-1,tile=10x6", "-frames:v", "1", sheet])
    print(json.dumps({"mp4": mp4, "duration": round(dur, 2), "max_volume_db": mx, "contact_sheet": sheet}, indent=1))
    if fails:
        print("[verify] FAIL:", "; ".join(fails))
        return 1
    print("[verify] PASS — now inspect", sheet, "with read_file before delivering")
    return 0


if __name__ == "__main__":
    sys.exit(main())
