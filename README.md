# 🏃‍♂️ Guardian Runner

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)](https://python.org)
[![Pygame](https://img.shields.io/badge/Pygame-2.x-green?logo=python&logoColor=white)](https://pygame.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Vercel](https://img.shields.io/badge/Vercel-Deployed-black?logo=vercel)](https://pixel-runner-wheat.vercel.app)

An action-packed 2D side-scrolling pixel-art game built in Python using **Pygame** and the **V3X Zulfiqar Gideon Engine**. Guardian Runner features human-like enemy perception, multi-enemy squad flanking & pincer tactics, dynamic telemetry difficulty scaling, and a comprehensive suite of visual GUI plugin editors.

<p align="center">
  <img src="screenshot.png" alt="Guardian Runner gameplay — hero leaping through the dark forest" width="100%">
</p>

<p align="center"><i>Real gameplay captured from the live game loop at 1280×720 — none of it is mocked up.</i></p>

---

## 🎯 What It Does

Guardian Runner is a complete 2D action platformer with production-grade systems you won't find in a typical student project:

- **Adaptive AI Director** — 4 difficulty tiers (Easy → Nightmare) that scale enemy reaction time, squad coordination, and aggression based on telemetry.
- **Squad Tactics** — Enemies flank and pincer in coordinated groups, not just charge in a straight line.
- **Telemetry Backend** — FastAPI serverless API on Vercel ingests live gameplay sessions and evaluates aggregated difficulty recommendations.
- **10 Visual GUI Editors** — Live tuning tools for bosses, players, levels, entities, audio, waves, spells, shadows, controls, and HUD icons.
- **Pixel-Art Pipeline** — Full sprite sheet and animation system built on the LDtk level format.

---

## 📸 Gameplay Screenshots

### The Journey Begins

| Title Screen | The Demonic Pact |
| :---: | :---: |
| ![Title screen — The Unpaid Debt](docs/screenshots/01_title_screen.png) | ![Story prologue — The Demonic Pact](docs/screenshots/02_story_prologue.png) |
| **Level 1 — The Dark Forest** | **Into the Forest** |
| ![Level 1 intro banner with the white dragon](docs/screenshots/03_level_intro.png) | ![Runner leaping through the forest past a ruined shrine](docs/screenshots/04_forest_jump.png) |

### Combat

| Skeleton Duel | Boss Incoming |
| :---: | :---: |
| ![Runner squaring up to a skeleton swordsman](docs/screenshots/05_skeleton_duel.png) | ![Warning: Blood Zombie approaching](docs/screenshots/06_boss_warning.png) |
| **Skeleton Horde vs. Blood Zombie** | **Lightning Strike** |
| ![Scythe swing into a skeleton squad while the Blood Zombie raises its shield](docs/screenshots/07_skeleton_horde.png) | ![Lightning strike on the Blood Zombie as bats swarm overhead](docs/screenshots/09_lightning_strike.png) |

### Shadow Dash

<p align="center">
  <img src="docs/screenshots/08_shadow_dash.png" alt="Shadow dash into a shielded Blood Zombie and its skeleton guard" width="100%">
</p>

<sub>Regenerate gameplay screenshots with `python tools/capture_readme_screenshots.py`. It runs the game headlessly with a scripted player and dumps frames to `scratch/readme_capture/` so you can pick the best ones.</sub>

---

## 🛠️ Plugin Editors (GUI Tools)

Guardian Runner includes 10 standalone visual GUI editors for live tuning of game assets, entity statistics, animation speeds, level layouts, and sound channels.

<p align="center">
  <img src="screenshot_editor_layout.png" alt="Level Designer Editor — drag-and-drop level creator" width="45%">
  <img src="screenshot_editor_colors.png" alt="Colors editor UI" width="45%">
</p>

<p align="center">
  <img src="screenshot_editor_blood_bone.png" alt="Blood Zombie / Bone editor" width="45%">
  <img src="screenshot_editor_arcane_void.png" alt="Arcane Void editor" width="45%">
</p>

<p align="center">
  <img src="screenshot_ui.png" alt="HUD / Power Icons editor" width="45%">
  <img src="screenshot_notification_editor.png" alt="Notification editor UI" width="45%">
</p>

| Editor | Command | Purpose |
| :--- | :--- | :--- |
| 👑 **Boss Editor** | `make boss-editor` or `python boss_editor.py` | Boss attributes — health, mana, spell costs, telegraph timing, phase transitions. |
| 🎮 **Player Editor** | `make player-editor` or `python player_editor.py` | Movement speed, attack animations, combo chains, hitboxes, invincibility frames. |
| 🗺️ **Level Designer** | `make level-editor` or `python level_editor.py` | Drag-and-drop level creator for platforms, hazards, spawn zones, NPCs. |
| 👾 **Entity Stats** | `make entity-editor` or `python entity_editor.py` | Balance enemy stats, speeds, and combat heuristics. |
| 🎵 **Audio Mixer** | `make audio-editor` or `python audio_mixer_editor.py` | SFX and BGM volume, triggers, pitch, spatial audio channels. |
| 🌊 **Wave Manager** | `make wave-editor` or `python wave_editor.py` | Wave escalation curves, spawn intervals, minion caps per wave. |
| 🧙 **Fire Wizard Spells** | `make wizard-editor` or `python wizard_editor.py` | Fireball velocity, teleport cooldowns, range parameters. |
| 👥 **Ground Shadow** | `make shadow-editor` or `python shadow_editor.py` | Shadow scale, Y-offset, opacity per character/enemy sprite. |
| ⌨️ **Controls** | `make controls-editor` or `python controls_editor.py` | Remap keyboard keys and gamepad buttons. |
| 🎨 **Power Icons / HUD** | `make power-icons-editor` or `python power_icons_editor.py` | HUD positioning, power-up icon coordinates, status overlays. |

---

## 🚀 Quick Start

### 1. Installation

```bash
make install
```

### 2. Launch the Game

```bash
make run
# Or directly:
python main.py
```

---

## 🎮 Game Execution Modes

| Command | CLI | Description |
| :--- | :--- | :--- |
| `make run` | `python main.py` | **Full Story** — Intro splash, cutscenes, main menu. |
| `make dev` | `python main.py --dev` | **Developer Fast-Pass** — Skip cutscenes, spawn into gameplay. |
| `make track` | `python main.py --track` | **Telemetry** — Live frame-by-frame metric tracking. |
| Custom Level | `python main.py --level game_data/level_01.json` | **Level Tester** — Load a specific level JSON. |
| Custom Distance | `python main.py --start-dist 1500` | **Position Override** — Spawn at a world distance marker. |

---

## 💀 AI Difficulty Modes

Controlled via the `AI_DIFFICULTY` environment variable. Adjusts enemy reaction latency, squad coordination, and tactical spacing.

| Difficulty | Max Attackers | Perception Latency | Spacing Retraction | Whiff Sensitivity |
| :--- | :---: | :---: | :---: | :---: |
| **EASY** | 1 | 350 ms | 25% | 0.9x |
| **MEDIUM** *(default)* | 2 | 200 ms | 45% | 1.2x |
| **HARD** | 3 | 120 ms | 70% | 1.6x |
| **NIGHTMARE** | 4 | 80 ms | 85% | 2.0x |

```bash
# Easy Mode
AI_DIFFICULTY=EASY python main.py

# Hard Mode
make hard
# Or: AI_DIFFICULTY=HARD python main.py

# Nightmare Mode
make nightmare
# Or: AI_DIFFICULTY=NIGHTMARE python main.py
```

---

## 📊 Analytics & Telemetry API

The cloud backend is a **FastAPI** serverless application deployed on Vercel.

- **API URL**: `https://pixel-runner-wheat.vercel.app`
- **Health Check**: `https://pixel-runner-wheat.vercel.app/health`
- **Deploy Updates**: `npx vercel --prod`

Generate local gameplay reports:

```bash
make analyze
# Or: python analyze_gameplay.py
```

---

## ⚙️ Environment Variables

| Variable | Allowed Values | Default | Purpose |
| :--- | :--- | :--- | :--- |
| `AI_DIFFICULTY` | `EASY`, `MEDIUM`, `HARD`, `NIGHTMARE` | `MEDIUM` | Enemy sensory perception and tactical aggression. |
| `TRACKER_ENABLED` | `1`, `0` | `0` | Live telemetry tracking and metrics collection. |
| `DEBUG_TELEMETRY_HTTP` | `1`, `0` | `0` | Verbose HTTP network logs for telemetry sync. |
| `PIXEL_RUNNER_API_URL` | URL string | `https://pixel-runner-wheat.vercel.app` | Base URL for the cloud telemetry API. |
| `GAME_LEVEL_PATH` | File path string | `None` | Overrides the default level configuration JSON. |

---

## 🛠️ Makefile Reference

```bash
make install           # Create .venv and install dependencies
make engine-dev        # Link engine source code in editable mode
make run               # Launch standard game (Full story mode)
make dev               # Launch directly into combat scene (Fast-pass)
make track             # Launch game with live telemetry tracking
make hard              # Launch game in HARD AI difficulty
make nightmare         # Launch game in NIGHTMARE AI difficulty
make test              # Run complete unit test suite (pytest)
make analyze           # Generate gameplay analytics report
make boss-editor       # Launch Boss Visual GUI Editor
make player-editor     # Launch Player Animation & Move-Set Editor
make level-editor      # Launch Level Designer Tool
make entity-editor     # Launch Enemy Stats & Heuristic Editor
make audio-editor      # Launch Audio & SFX Mixer Editor
make wave-editor       # Launch Enemy Wave Spawning Manager
make wizard-editor     # Launch Fire Wizard Spell Editor
make shadow-editor     # Launch Ground Shadow Scale & Offset Editor
make controls-editor   # Launch Keybindings & Gamepad Remapper
make power-icons-editor# Launch Power Icons & HUD Placement Editor
make clean             # Remove virtual environment and bytecode caches
```

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| Language | Python 3.10+ |
| Game Framework | Pygame |
| Engine | V3X Zulfiqar Gideon Engine |
| Level Format | LDtk |
| Backend API | FastAPI (Vercel serverless) |
| Testing | pytest |
| Build / Task Runner | Make |

---

<sub>Maintained with ❤️ — Guardian Runner</sub>