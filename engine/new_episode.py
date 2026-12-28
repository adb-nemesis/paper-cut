#!/usr/bin/env python3
"""
new_episode.py — Scaffold a new episode from the locked template.

    .venv/bin/python3 engine/new_episode.py 007-why-x-did-y --title "Why X Did Y" --hook "WHY X DID Y?"
"""
import argparse
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, "templates", "episode_template")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ep_id", help="NNN-kebab-slug, e.g. 007-why-gian-sang-alone")
    ap.add_argument("--title", required=True)
    ap.add_argument("--hook", required=True, help="yellow hook tape text, ALL CAPS question")
    a = ap.parse_args()
    if not re.match(r"^\d{3}-[a-z0-9-]+$", a.ep_id):
        sys.exit("ep_id must look like 007-some-slug")
    ep = os.path.join(ROOT, "episodes", a.ep_id)
    if os.path.exists(ep):
        sys.exit(f"{ep} already exists — refusing to overwrite")
    slug = a.ep_id.split("-", 1)[1].replace("-", "_")
    for sub in ("audio", "out", "assets"):
        os.makedirs(os.path.join(ep, sub), exist_ok=True)
    for name in ("render_episode.py", "script.json"):
        s = open(os.path.join(TPL, name), encoding="utf-8").read()
        s = s.replace("__EP_ID__", a.ep_id).replace("__TITLE__", a.title).replace("__HOOK__", a.hook).replace("__SLUG__", slug)
        open(os.path.join(ep, name), "w", encoding="utf-8").write(s)
    print(f"[new_episode] created {ep}")
    print("next: fill script.json -> voice_studio -> engine/toon_words.py -> stage shots -> --check")


if __name__ == "__main__":
    main()
