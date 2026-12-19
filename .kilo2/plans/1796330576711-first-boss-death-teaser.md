# Plan: Shorten first-boss death line into a Garrick teaser

## Goal
Replace the long, expository death bark that fires after Corporal Vane (first boss, 4,500m) dies with a short (≤20 words), punchy line that teases Garrick (next boss, 13,500m) and stays aligned with the intro canon (Andras / Fourth Vanguard / Garrick / "The Harvester's Brand" / "The Cycle of Vessels").

## Runtime flow (no code changes needed)
1. Player kills Corporal Vane (BloodZombie) at 4,500m in `game_data/level_1.json`.
2. `src/game/states/game_state.py` (~line 1562) calls `boss_encounter_manager.on_boss_died("Corporal Vane, The Weeping Husk")`.
3. `src/game/systems/boss_encounter_manager.py` `on_boss_died()` reads `death_line` from `storyline_config.json` → `boss_dialogue["Corporal Vane, The Weeping Husk"]` and shows it via `show_bark()` — auto-fades, no key press.
4. A green victory banner also fires at `game_state.py` ~line 1542 ("VICTORY: ... DEFEATED!").

## File to edit
`game_data/storyline_config.json` — section `boss_dialogue` → `"Corporal Vane, The Weeping Husk"` → `"death_line"`.

## Proposed replacement death lines (pick one, all ≤20 words, intro canon)
1. "Garrick still holds the gate ahead. His iron won't break — but his heart already did." (16 words)
2. "Garrick awaits at the Obsidian Gate. His vow outlasted his flesh." (14 words)
3. "The gate holds one more brother — Garrick, welded to iron by Andras's hand." (15 words)
4. "Ahead, Garrick guards the Obsidian Gate. Andras locked him inside his own armor." (16 words)

All tease Garrick (the next boss) and reference Andras / the gate / the Fourth Vanguard canon from `story_state.py`.

## Optional follow-up (out of scope for now)
Shorten the victory banner text at `game_state.py` ~line 1543 ("VICTORY: CORPORAL VANE, THE WEEPING HUSK DEFEATED!") — it's long and loud but not the main complaint.

## Validation
- After editing `storyline_config.json`, launch the game and reach Corporal Vane at 4,500m.
- Kill the boss; confirm the new short death bark appears as an auto-fading overlay.
- Confirm no key press is required and combat resumes after the bark fades.

## Open question
None — ready to implement. The user should switch to an implementation-capable agent to edit `storyline_config.json`.