# Paper-Cut Story Studio (`paper-cut-story`)

Procedural 2D cartoon storytelling engine + Antigravity skill for generating viral `1080×1920` `30fps` vertical Shorts/Reels/TikToks with:

- **Procedural on-model vector puppet rigs** (PyCairo / `cairocffi`) — zero static AI-generated character sprites
- **Word-synced hold-and-snap acting** — every pose, expression, gaze, and mouth flap anchored to Whisper word timestamps, stepped at anime 12 fps while the camera moves smoothly at 30 fps
- **Recurring procedural sets** — day / sunset / night / sepia-flashback lighting across consistent room layouts + blurred foreground depth props
- **Locked light paper finish** — hand-inked line wobble, soft warm bloom, brown vignette, faint paper grain, physical torn-paper transitions, and live word-by-word red karaoke captions
- **Audio-ready output** — crisp English narration + synced foley/paper-cut SFX (no baked BGM by default so you can pair trending tracks natively in Shorts/Reels)

---

## Quick Start on a New Device

### 1. System Prerequisites

**macOS (recommended — supports both rendering & local Apple Silicon MLX voiceovers):**
```bash
brew install python@3.11 cairo ffmpeg
```

**Ubuntu / Debian Linux (rendering & animation):**
```bash
sudo apt-get update && sudo apt-get install -y python3.11 python3.11-venv libcairo2 ffmpeg
```

### 2. Clone & Run One-Command Setup

```bash
git clone https://github.com/adb-nemesis/paper-cut.git
cd paper-cut

# Install render venv (.venv) + Antigravity skill + run golden-frame regression check:
./setup.sh

# On Apple Silicon Macs, add --with-tts to also install local Qwen3-TTS + mlx-whisper (.venv-tts):
./setup.sh --with-tts
```

What `./setup.sh` does:
1. Verifies `ffmpeg` and `libcairo` are installed.
2. Creates `.venv` with the lightweight render stack (`requirements.txt`).
3. *(With `--with-tts`)* Creates `.venv-tts` with `mlx-audio` (Qwen3-TTS) and `mlx-whisper`.
4. Installs `SKILL.md` into `~/.gemini/config/skills/paper-cut-story/SKILL.md` and saves your cloned repo path into `~/.gemini/config/skills/paper-cut-story/studio_root.txt` so Antigravity always finds the studio from any workspace.
5. Runs `./bin/render.sh engine/toon_regress.py` against the locked Episode 006 golden frames to prove everything renders identically on your machine.

---

## Using the Skill in Antigravity

Once `./setup.sh` finishes, simply ask Antigravity from any chat:
- *"Let's make a paper-cut story"* → pitches 10 fresh emotional story ideas with hero props & twists.
- *"Make a paper-cut video about why Shinchan always acts silly"* → runs the full pipeline (script → voiceover → procedural rig/set → QA strips → final render + verification + publishing pack).

---

## Manual CLI Workflow

```bash
# 1. Scaffold a new episode from the locked template
./bin/render.sh engine/new_episode.py 010-my-story --title "My Story" --hook "WHY DID HE DO IT?"

# 2. Edit episodes/010-my-story/script.json, then synthesize local English VO + Whisper word timings
./bin/voice.sh --script-json episodes/010-my-story/script.json --out-dir episodes/010-my-story/audio

# 3. Print indexed word timestamps for staging acting keys
./bin/render.sh engine/toon_words.py episodes/010-my-story

# 4. Stage shots in episodes/010-my-story/render_episode.py, then run fast QA (~5s)
./bin/render.sh episodes/010-my-story/render_episode.py --check
./bin/render.sh episodes/010-my-story/render_episode.py --strip 0 3

# 5. Full parallel render (~90s for 55s on 8 workers) + mandatory delivery check
./bin/render.sh episodes/010-my-story/render_episode.py --workers 8
./bin/render.sh engine/toon_verify.py episodes/010-my-story

# 6. After ANY edit to engine/, verify the locked visual look has zero drift:
./bin/render.sh engine/toon_regress.py
```

*(Note: Rendered `.mp4` videos and `.wav` audio masters are git-ignored to keep the repo small. To re-render any included v2 episode `006`–`009` on a fresh machine, re-run `./bin/voice.sh` on its `script.json` or drop your `voiceover_master.wav` in `episodes/<ep>/audio/`, then run `./bin/render.sh episodes/<ep>/render_episode.py --workers 8`. Frame checks `--check`, `--strip`, and `toon_regress.py` work immediately right after `git clone` without `.wav` files.)*

---

## Included Reusable Cast, Sets & Episodes

### Procedural Cast (`engine/toon_cast.py` + `engine/cast/`)
| Franchise | Characters | Props |
|---|---|---|
| **Doraemon** | `Doraemon`, `Nobita` | `dorayaki`, `dorayaki_half*`, `time_tv`, `plate`, `chabudai` |
| **Tom & Jerry** | `Tom`, `Jerry`, `OwnerLegs` | `cheese`, `mousetrap`, `broom`, `milk_bowl`, `suitcase` |
| **Mr. Bean** | `MrBean`, `Teddy` | `cake_lit`, `cake_out`, `cake_slice`, `card_*`, `teacup`, `match_lit`, `teddy` |
| **Dr. Doom / Marvel** | `DrDoom` *(masked & unmasked)*, `TonyVictor`, `DoomWife`, `DoomSon`, `YoungVictor`, `LatveriaChild` *(winter & Morgan)* | `wood_mask`, `iron_mask_held`, `family_photo`, `iron_helmet`, `locket`, `lab_machine`, `anvil_forge` |

### Recurring Procedural Sets (`engine/toon_sets.py` + `engine/toon_sets_extra.py`)
`room` · `kitchen` · `bean_flat` · `london_street` · `doom_throne` *(throne & lab portal)* · `latveria_snow` *(village & forge)* · `doom_wasteland` *(storm & crimson)* · `doom_mirrors` *(intact & cracked)* · `tony_cabin` *(warm interior, night open door & rainy outside window)*

### Reference v2 Episodes (`episodes/`)
- **`006-why-nobita-always-lost`** — **Visual Gold Standard** (locked by `assets/golden/006/` + `toon_regress.py`)
- **`007-why-tom-always-missed`** — Tom & Jerry emotional remake
- **`008-why-mr-bean-set-two-plates`** — Mr. Bean & Teddy birthday remake
- **`009-why-doom-never-removed-his-mask`** — Dr. Doom *"Canon Hook, Invented Heart"* remake

---

## Repository Layout

```text
paper-cut/
├── SKILL.md                  # Locked v2.2 Antigravity skill instructions
├── setup.sh                  # One-command device setup & skill installer
├── requirements.txt          # Lightweight render dependencies
├── requirements-tts.txt      # Optional Apple Silicon MLX Qwen3-TTS + Whisper deps
├── bin/
│   ├── render.sh             # Portable render Python wrapper
│   └── voice.sh              # Portable local TTS + Whisper wrapper
├── engine/
│   ├── toon_rig.py           # Vector primitives, 2-bone IK, hold-and-snap 12fps ActorTrack
│   ├── toon_cast.py          # Biped base, Doraemon, Nobita & registry
│   ├── cast/                 # Modular procedural casts (tom_jerry, mr_bean, dr_doom)
│   ├── toon_sets.py          # Room set + foreground blur + plate loader
│   ├── toon_sets_extra.py    # 8 additional recurring sets
│   ├── toon_finish.py        # Locked light finish (bloom, haze, sepia, vignette, grain, wobble)
│   ├── toon_fx.py            # Minimal story VFX & acting helpers
│   ├── toon_director.py      # Shot/Cam director, captions, torn transitions, parallel render
│   ├── voice_studio.py       # Local Qwen3-TTS + mlx-whisper alignment
│   ├── audio_master.py       # Voiceover + foley/paper-cut SFX mixer
│   ├── paper_transitions.py  # Physical torn-paper slide, center-rip split, iris portal
│   ├── watercolor_paper_studio.py  # Live karaoke captions & yellow hook tape
│   ├── new_episode.py        # Scaffolder from templates/episode_template
│   ├── toon_words.py         # Indexed word-timing table printer
│   ├── toon_pose_sheet.py    # Rig & pose validation contact sheet generator
│   ├── toon_verify.py        # Final MP4 delivery check (specs, decode, loudness, sheet)
│   └── toon_regress.py       # Golden-frame drift guard against Episode 006
├── templates/episode_template/
├── episodes/                 # v2 episode scripts, timing JSONs & render_episode.py
└── assets/
    ├── fonts/                # Anton, Barlow Condensed, Bebas Neue
    ├── masks/                # Torn-paper caption masks
    ├── textures/             # Fine warm paper grain
    ├── golden/006/           # Locked regression golden frames
    └── style_refs/naman_reference/  # Reference sheets from 1LMe8lTgAsM & _HCt6xQemTk
```
