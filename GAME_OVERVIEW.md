# Guardian Runner: Overview

Built from `PROJECT_MAP.md`. Short on purpose, so aider can read it
(`/read-only GAME_OVERVIEW.md`) without filling up its memory.

Where it says "probably", it comes from file and method names, not from reading
the code. Confirm with the VS Code debugger (Call Stack panel).

---

## 1. The big picture

```
main.py  (PixelRunnerEngine: window + main loop)
  |
  +-- SplashState -> MainMenuState -> StoryState -> GameState
  |                       |                            |
  |                  ControlsState,              THE HEART OF THE GAME
  |                  SettingsState               (2,860 lines, uses ~40 files)
  |
  +-- TransformationCutscene (also started from main.py)
```

- `main.py` runs the loop and hands control to one "state" at a time.
  Each state has `handle_event`, `update` and `draw`.
- **`src/game/states/game_state.py` is where gameplay happens.** It creates the
  player, enemies, bosses and all the systems, and calls them every frame.
- `playing_state.py` is tiny (41 lines). `game_state.py` uses it.

### What GameState uses (grouped)
| Group | Files |
|---|---|
| Player | `entities/player.py` |
| Enemies | `skeleton.py`, `enemy.py` (flying/bat style), `bloo_zombie.py`, `generic_npc.py`, `wizard_npc.py` |
| Bosses | `boss_manager.py` (spawns them), `fire_wizard.py`, `green_monster.py` ("The Gatekeeper"), `dark_ronin.py` |
| Fighting | `systems/combat_system.py` |
| Spawning | `systems/wave_manager.py` |
| World | `systems/world_manager.py`, `systems/environment_manager.py` |
| Story | `cutscene_manager.py`, `relic_manager.py`, `corruption_manager.py`, `ending_manager.py`, `whisperer_system.py`, `demon_time_system.py`, `item_lore_system.py` |
| Boss fights | `systems/boss_encounter_manager.py` |
| Screen | `ui/hud_overlay.py`, `ui/cinematic_narrative_overlay.py` |
| Effects | `effects/vfx_manager.py`, `particle_system.py`, `lightning_effect.py`, camera zoom files |
| Saving / online | `services/save_manager.py`, `services/ai_director_client.py` |
| Debug | `debug/gameplay_tracker.py`, `debug/simulation_runner.py` |

---

## 2. Where to look for a bug

All paths start with `src/game/` unless shown.

| What went wrong | Look here first |
|---|---|
| Player movement, jump, attack, health, mana | `entities/player.py` |
| Keys / gamepad not doing the right thing | `controls_manager.py` |
| Damage, knockback, who hit whom | `systems/combat_system.py` (`process_player_attacks`, `process_enemy_attacks`, `_apply_player_damage_to_enemy`, `_apply_knockback_to_player`) |
| Hitbox too big/small or in the wrong place | `entities/hitbox_registry.py` |
| Skeleton behaviour | `entities/skeleton.py`, shared code in `entities/base_enemy.py` |
| Enemy "thinking" (seeing, flanking, attacking) | `ai/` (`perception_system.py`, `squad_coordinator.py`, `squad_token_manager.py`, `utility_combat_engine.py`) |
| Boss behaviour | its own file: `fire_wizard.py`, `green_monster.py`, `dark_ronin.py`, `bloo_zombie.py` |
| Boss appears wrong / boss fight flow | `entities/boss_manager.py`, `systems/boss_encounter_manager.py` |
| Boss difficulty scaling | `boss/difficulty_manager.py`, `shared/difficulty_core.py` |
| Enemies spawn wrong / wrong time | `systems/wave_manager.py`, and in `states/game_state.py`: `_handle_enemy_wave`, `_get_active_spawn_zones`, `_handle_boss_spawn` |
| Background, ground, props, traps | `systems/environment_manager.py` (1,593 lines), `systems/world_manager.py` |
| Level loading from LDtk | `levels/ldtk_importer.py` |
| Health bars, icons, HUD | `ui/hud_overlay.py`, `ui/player_ui.py`, `ui/power_icons_manager.py` |
| Pop-up notifications | `ui/side_notification.py`, `systems/popup_scene_manager.py` |
| Dialogue / story text | `states/story_state.py`, `systems/cutscene_manager.py`, `ui/animated_dialogue_renderer.py` |
| Ending / corruption / relics | `systems/ending_manager.py`, `corruption_manager.py`, `relic_manager.py` |
| Menus | `states/main_menu_state.py`, `settings_state.py`, `controls_state.py` |
| Save / Continue | `services/save_manager.py`, `utils/atomic_save.py` |
| Sound | `audio/` (`entity_audio_mixin.py`, `audio_lock.py`, `voiceover_manager.py`, `sound_bender.py`) |
| Shadows under characters | `systems/shadow_registry.py`, `shadow_renderer.py` |
| Hit flashes, particles, impacts | `effects/vfx_manager.py`, `particle_system.py` |
| Telemetry / difficulty from server | `services/` (`telemetry_client.py`, `difficulty_client.py`, `config_client.py`, `local_cache.py`), server code in `pixel-runner-api/` |

---

## 3. Careful: files where a change reaches the most code

Number = how many files import it.

| File | Used by |
|---|---|
| `entities/player.py` | 29 |
| `entities/hitbox_registry.py` | 24 |
| `utils/atomic_save.py` | 21 |
| `states/game_state.py` | 21 |
| `entities/skeleton.py` | 15 |
| `services/__init__.py` | 12 |
| `entities/fire_wizard.py` | 12 |

After a fix in one of these, run the game, then run `pytest -q` in the terminal.
The `tests/` folder is large, and `tests/test_wiring.py` checks that the key
methods on Player, Skeleton, GameState and FireWizard still exist.

---

## 4. Things in the map worth checking

1. **Two-way links.** `game_state.py` and these files import each other:
   `combat_system.py`, `save_manager.py`, `cutscene_manager.py`,
   `simulation_runner.py`. That can be harmless (type hints, or an import inside
   a function) or it can cause strange start-up errors and empty objects.
   Check: open `combat_system.py` and look at how it imports `game_state`.
2. **Class hierarchy.** `skeleton.py`, `fire_wizard.py` and `green_monster.py`
   build on `base_enemy.py`. A bug shared by several enemies is probably there.
3. **Settings live in JSON files** (levels in `game_data/`, `settings.json`,
   hitbox and controls configs). The map can't see those links. If a value
   seems ignored, search for the JSON file name with Ctrl+Shift+F.
4. **The V3X engine is not in this repo**, so the map has nothing on it.
5. **The editors** (`level_editor.py`, `boss_editor.py` and the others in the
   main folder) are separate tools. They write the config files the game reads.

---

## 5. How to use this with a small model

- **Big files will not fit in the model's memory.** At 16,384 tokens, roughly:
  `game_state.py` (2,860 lines) is about 30,000 tokens, `player.py` (2,007) about
  22,000 and `skeleton.py` (1,527) about 17,000. If you add a whole file like
  that, the model silently reads only part of it.
- **Do this instead:**
  1. Press **Ctrl+Shift+O** in VS Code to list every function in the file.
  2. Find the function that matches your bug (the "Where to look" table gives names).
  3. Copy just that function (plus the function that calls it) into Ollama or aider.
- Small files are fine to add whole: `wave_manager.py` (66 lines),
  `world_manager.py` (86), `playing_state.py` (41), `boss_encounter_manager.py` (164),
  `base_enemy.py` (177), `combat_system.py` (412).
- Don't give aider the full `PROJECT_MAP.md` (1,800 lines). Give it this file.
- Re-run `python make_map.py` after big changes, then update this file by hand.
