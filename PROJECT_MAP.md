# Project Map

Made by `make_map.py`. Re-run it after big changes.

## Start here (files you can run)

- `analyze_gameplay.py`
- `audio_mixer_editor.py`
- `blood_zombie_editor.py`
- `boss_editor.py`
- `controls_editor.py`
- `cutscene_editor.py`
- `entity_editor.py`
- `level_editor.py`
- `main.py`
- `make_map.py`
- `notification_editor.py`
- `player_editor.py`
- `popup_controller.py`
- `power_icons_editor.py`
- `setup_env.py`
- `shadow_editor.py`
- `split_spritesheet.py`
- `storyline_editor.py`
- `the_eye.py`
- `voiceover_editor.py`
- `wave_editor.py`
- `wizard_editor.py`
- `tests/isolated_test_probe.py`
- `tests/test_analyze_gameplay.py`
- `tests/test_blood_zombie_editor.py`
- `tests/test_boss_defeat_pipeline.py`
- `tests/test_boss_editor_bat.py`
- `tests/test_boss_editor_green_monster.py`
- `tests/test_boss_music_sequence.py`
- `tests/test_combat_collision_logger.py`
- `tests/test_gameplay_tracker.py`
- `tests/test_level_editor.py`
- `tests/test_level_sync.py`
- `tests/test_master_audio_config.py`
- `tests/test_narrative_streamline.py`
- `tests/test_player_editor.py`
- `tests/test_spritesheet.py`
- `tests/test_telemetry_boss_integration.py`
- `tests/test_voice_manifest.py`
- `tests/test_voiceover_manager.py`
- `tests/test_wave_editor_behaviour_mapper.py`
- `tests/test_wiring.py`
- `tools/build_audio_emotion_catalog.py`
- `tools/chatterbox_backend.py`

## Most-connected files (a change here affects the most code)

- `src/game/entities/player.py`: used by 29 file(s)
- `src/game/entities/hitbox_registry.py`: used by 24 file(s)
- `src/game/utils/atomic_save.py`: used by 21 file(s)
- `src/game/states/game_state.py`: used by 21 file(s)
- `src/game/entities/skeleton.py`: used by 15 file(s)
- `src/game/services/__init__.py`: used by 12 file(s)
- `src/game/entities/fire_wizard.py`: used by 12 file(s)
- `src/game/ui/side_notification.py`: used by 11 file(s)
- `src/game/entities/green_monster.py`: used by 10 file(s)
- `src/game/systems/environment_manager.py`: used by 10 file(s)

## What lives where

### `(main folder)`
- `analyze_gameplay.py`: analyze_gameplay.py
- `audio_mixer_editor.py`
- `blood_zombie_editor.py`: blood_zombie_editor.py
- `boss_editor.py`: boss_editor.py
- `capture_game.py`: capture_game.py — Headless screenshot sweep for Pixel Runner.
- `controls_editor.py`: controls_editor.py
- `cutscene_editor.py`: Transformation Cutscene Visual Configuration Editor & Live Preview Studio.
- `entity_editor.py`
- `fcntl.py`: Cross-platform fcntl compatibility shim.
- `level_editor.py`: Level Spawner Editor v2  —  Wizard-Style Plugin
- `main.py`
- `make_map.py`: Build PROJECT_MAP.md: what lives where and how the files connect.
- `notification_editor.py`: notification_editor.py — Pop-Up & Side Notification Plugin Editor for Pixel-Runner.
- `player_editor.py`: player_editor.py
- `popup_controller.py`: popup_controller.py — Pop-up Notification Control System Plugin for Pixel Runner.
- `power_icons_editor.py`: power_icons_editor.py
- `render_overlay_test.py`
- `setup_env.py`: Pixel-Runner & V3X Engine Cross-Platform Environment Installer
- `shadow_editor.py`: Shadow Tuning & Alignment Studio.
- `split_spritesheet.py`: Sprite Sheet Splitter Utility
- `storyline_editor.py`: storyline_editor.py — Storyline & Relic Plugin Editor for Pixel-Runner.
- `take_all_screenshots.py`: Automated Forensic Screenshot Capture Script for Pixel Runner.
- `take_screenshot.py`
- `take_ui_screenshot.py`
- `test_ai_director.py`
- `test_kimi_direct.py`
- `the_eye.py`: the_eye.py — 3D Interactive Story Tree & Dialogue Controller for Pixel-Runner.
- `voiceover_editor.py`: Voiceover Editor — Web-based tool for managing Chatterbox TTS voice generation.
- `wave_editor.py`: Enemy Wave Designer v2 — Wizard-Style Plugin
- `wizard_editor.py`: wizard_editor.py

### `pixel-runner-api/api`
- `index.py`

### `pixel-runner-api/api/services`
- `__init__.py`
- `cache.py`
- `database.py`
- `difficulty.py`: Difficulty recommendation logic for the Fire Wizard boss.
- `kimi_service.py`

### `pixel-runner-api/tests`
- `test_ai_director_api.py`: FastAPI AI Director Telemetry API Integration Test Suite.
- `test_telemetry_api.py`: FastAPI Telemetry API Integration Test Suite (TEST-01).

### `src/game`
- `__init__.py`
- `controls_manager.py`: src/game/controls_manager.py

### `src/game/ai`
- `__init__.py`: AI Package — Sensory perception, squad token manager, squad coordinator, and utility combat engine.
- `perception_system.py`: Sensory Perception Engine — Human-like vision cones, sound listening, and reaction time buffer.
- `squad_coordinator.py`: Squad Coordinator — Human-like squad tactical roles, flanking surround maneuvers, and pincer attacks.
- `squad_token_manager.py`: Squad Combat Token Manager — Token bucket system for tactical squad coordination.
- `utility_combat_engine.py`: Utility Combat Engine — Action evaluation, combat spacing, whiff punishment, and telemetry adaptation.

### `src/game/audio`
- `__init__.py`
- `audio_lock.py`
- `combat_collision_logger.py`
- `entity_audio_mixin.py`: EntityAudioMixin — generic, reusable mixin for frame-precise audio triggers.
- `sound_bender.py`: sound_bender.py — DSP Sound Bending & Multi-Layer Audio Baker for Guardian Runner.
- `spotlight_sfx.py`
- `voiceover_manager.py`: VoiceoverManager — Lightweight runtime playback manager for pre-baked voiceover audio.

### `src/game/boss`
- `difficulty_manager.py`: Difficulty and intelligence scaling manager for the Fire Wizard boss.

### `src/game/debug`
- `__init__.py`: Debug tools and telemetry systems for Pixel Runner.
- `gameplay_tracker.py`: Gameplay telemetry system for frame-by-frame logging and AI tuning.
- `simulation_runner.py`: SimulationRunner — Decoupled automated level and wave simulation report runner.
- `telemetry_log_parser.py`: Telemetry log parser for gameplay session records.

### `src/game/editor`
- `preview_scaler.py`: Auto-fit aspect-ratio preview scaler for Pygame animation sprites.

### `src/game/effects`
- `__init__.py`: Effects package initialization.
- `clean_camera_zoom.py`: Clean, crystal-clear camera zoom & focus without wave distortion or screen shake.
- `lightning_effect.py`: Black & White Lightning Flash Effect module for Pixel-Runner.
- `particle_system.py`: ParticleSystem — High-performance procedural particle engine for Pixel-Runner.
- `trippy_zoom.py`: Combat Impact Dolly Zoom with Sinusoidal Phase Distortion and Trauma Screen Vibration.
- `vfx_manager.py`: Modular Impact & Hit Visual Effect Manager.

### `src/game/entities`
- `__init__.py`
- `base_enemy.py`: Base Enemy Class providing unified combat feel, hit reactions, force field shields,
- `bat.py`
- `bloo_zombie.py`: Blood Zombie (Bloo Zombie) enemy entity with skeleton-based combat mechanics.
- `boss_manager.py`: Boss Manager module containing Registry-based Factory and UI drawing logic.
- `dark_ronin.py`: DarkRonin enemy & final boss module  -  High-speed warrior with dash-slash combat AI.
- `enemy.py`
- `fire_wizard.py`: Fire Wizard boss module with specialized AI and frame-precise spell casting.
- `generic_npc.py`: Generic NPC — a data-driven NPC that can use any sprite folder.
- `green_monster.py`: Green Monster ("The Gatekeeper") boss module.
- `hitbox_registry.py`
- `player.py`: Player entity module with comprehensive state machine animation system.
- `skeleton.py`: Skeleton enemy module with precision frame-based combat system.
- `wizard_npc.py`

### `src/game/levels`
- `__init__.py`
- `ldtk_importer.py`: LDtk Importer — Parses LDtk level projects (.ldtk) and converts them into Pixel-Runner level configurations.

### `src/game/plugins`
- `__init__.py`: Plugins package initialization.

### `src/game/services`
- `__init__.py`
- `ai_director_client.py`
- `config_client.py`
- `difficulty_client.py`
- `local_cache.py`
- `save_manager.py`: SaveManager — Atomic, JSON-based persistence system for Pixel-Runner.
- `telemetry_client.py`
- `watsonx_dialogue_client.py`: WatsonxDialogueClient — async dynamic dialogue generation via IBM watsonx.ai.

### `src/game/shared`
- `difficulty_core.py`: Canonical Shared Difficulty Core for Pixel-Runner.

### `src/game/states`
- `__init__.py`
- `controls_state.py`: ControlsState - Player-friendly Controls screen reading live from controls_config.json.
- `ending_state.py`: EndingState — three-branch ending cutscene for Pixel-Runner.
- `game_state.py`: Game state module implementing the main gameplay loop.
- `main_menu_state.py`
- `playing_state.py`: PlayingState — Primary gameplay state managing core update/draw loop and state transitions.
- `relic_reveal_state.py`: RelicRevealState  -  Atmospheric memory-flashback & relic lore overlay State.
- `settings_state.py`
- `splash_state.py`
- `story_state.py`: Prologue Story State  -  Atmospheric scene with NPC-style dialogue presentation.
- `transformation_cutscene.py`: Transformation cutscene state — Dynamic, non-cinematic transformation sequence.

### `src/game/systems`
- `boss_encounter_manager.py`: Boss Encounter Manager — orchestrates pre-fight dialogue, AI freeze,
- `combat_system.py`: CombatSystem — Decoupled combat processing system.
- `corruption_manager.py`: CorruptionManager — tracks and exposes the player's corruption level (0.0–100.0).
- `custom_events.py`: Custom game events for the Pixel-Runner narrative system.
- `cutscene_manager.py`: CutsceneManager — Decoupled cutscene and dialogue overlay manager.
- `demon_time_system.py`: Demon Time System & The EYE Companion.
- `ending_manager.py`: EndingManager — resolves the game's ending based on final corruption value
- `environment_manager.py`: Environment Manager  -  Data-driven manager for game backgrounds, sky layers, ground,
- `item_lore_system.py`: Item Lore & Memory Flashback System for Pixel-Runner.
- `notification_config_manager.py`: Notification Config Manager for Pixel-Runner.
- `popup_scene_manager.py`: src/game/systems/popup_scene_manager.py
- `relic_manager.py`: RelicManager  -  tracks collected relics, handles drop delays, applies corruption
- `shadow_registry.py`: Shadow Registry System.
- `shadow_renderer.py`: Shadow Renderer System.
- `storyline_config_manager.py`: Storyline Config Manager for Pixel-Runner.
- `the_eye_manager.py`: the_eye_manager.py — Perception Data Engine & Unity-Style Story Tree Model for Pixel-Runner.
- `wave_manager.py`: WaveManager — Data-driven enemy wave spawner and minion zone manager.
- `whisperer_system.py`: WhispererSystem  -  Reactive bark dialogue for Andras and Moon Knight.
- `world_manager.py`: WorldManager — Unified system managing background environment, parallax scrolling,

### `src/game/ui`
- `__init__.py`: UI components for the game.
- `animated_dialogue_renderer.py`: Animated Dialogue Renderer System
- `cinematic_narrative_overlay.py`
- `hud_overlay.py`: HUDOverlay — Unified manager for heads-up display overlays, player UI, boss health bars,
- `objective_display.py`: Objective & Atmospheric Dialogue Overlay System
- `player_ui.py`
- `power_icons_manager.py`
- `side_notification.py`: SideNotification — Non-blocking, right-side pop-up notification tab.
- `tutorial_overlay.py`: Tutorial overlay system — teaches controls via in-game banners.

### `src/game/utils`
- `__init__.py`
- `atomic_save.py`: src/game/utils/atomic_save.py
- `sprite_sheet_analyzer.py`: Smart sprite source analysis — figure out *what* an image actually is before

### `tests`
- `conftest.py`
- `isolated_test_probe.py`
- `test_ai_director_client.py`: Client AI Director Integration Unit Test Suite.
- `test_all_plugins_cia_integrity.py`: tests/test_all_plugins_cia_integrity.py
- `test_analyze_gameplay.py`: Unit tests for the gameplay analysis engine (analyze_gameplay.py).
- `test_animated_dialogue_renderer.py`: Unit tests for AnimatedDialogueRenderer typewriter and letter scaling system.
- `test_atmospheric_dialogue_overlay.py`: Unit tests for ObjectiveDisplay atmospheric dialogue overlay effects and skip logic.
- `test_audio_channels.py`: Unit tests for the AudioManager's channel-level volume implementation.
- `test_audio_event_bus.py`
- `test_audio_lock.py`
- `test_blood_zombie_behavior.py`: Unit tests for BloodZombie AI behavior, attack triggering in close range,
- `test_blood_zombie_editor.py`: test_blood_zombie_editor.py
- `test_boss_arena_expansion.py`
- `test_boss_defeat_pipeline.py`
- `test_boss_editor_bat.py`: Unit tests for Bat configuration, Enemy entity integration, and Boss Configuration Editor bat controls.
- `test_boss_editor_green_monster.py`: Unit tests for the Boss Configuration Editor's Green Monster integration (boss_editor.py).
- `test_boss_manager_boss_key.py`: Unit tests for BossManager tagging spawned bosses with a stable boss_key.
- `test_boss_music_sequence.py`
- `test_camera_system.py`
- `test_cinematic_narrative_overlay.py`: Unit Test Suite for CinematicNarrativeOverlay & Anti-Turtling Mechanics.
- `test_combat_collision_logger.py`
- `test_config_client_local_override.py`
- `test_config_sync.py`: Unit tests for atomic ConfigClient.save_and_sync, BloodZombie.apply_config,
- `test_config_sync_save.py`: Unit test verifying ConfigClient priority for local file edits, cloud pushes, and equality sync.
- `test_dark_ronin.py`
- `test_difficulty_client.py`: Unit tests for DifficultyClient's async fetch-and-poll behavior.
- `test_difficulty_plugin.py`: Unit tests for the Telemetry-based Difficulty Manager and Preview Scaler components.
- `test_difficulty_sync.py`: Difficulty Synchronization Unit Test (ARCH-01).
- `test_editor_plugins_adversarial_m2.py`: tests/test_editor_plugins_adversarial_m2.py
- `test_editor_plugins_roundtrip_integrity.py`: tests/test_editor_plugins_roundtrip_integrity.py
- `test_engine_presentation.py`: Tests for PixelRunnerEngine cross-platform display presentation,
- `test_entity_editor_sync.py`: Unit tests for verifying system-wide consistency of entity editor dimensions,
- `test_environment_and_ldtk.py`: Tests for EnvironmentManager and LDtkImporter systems.
- `test_fire_wizard_apply_config.py`: Unit tests for FireWizard.apply_config().
- `test_game_state_popup_triggers.py`: tests/test_game_state_popup_triggers.py
- `test_gameplay_tracker.py`: Unit tests for the GameplayTracker telemetry system.
- `test_gameplay_tracker_boss_key.py`: Unit tests for GameplayTracker threading boss_key/player_side_swaps into
- `test_generic_npc_death.py`
- `test_generic_npc_intro_sequence.py`
- `test_green_monster_walk_teleport.py`
- `test_hazard_props.py`
- `test_hit_frame_state_reset.py`
- `test_hud_overlay.py`
- `test_item_lore_system.py`: Unit tests for ItemLoreSystem and memory flashback mechanics.
- `test_joystick_hotplug.py`: tests/test_joystick_hotplug.py
- `test_level_editor.py`
- `test_level_editor_ground_and_prop_fixes.py`
- `test_level_sync.py`
- `test_lightning_effect.py`: Unit tests for LightningEffect module.
- `test_m1_challenger_verification.py`: tests/test_m1_challenger_verification.py
- `test_master_audio_config.py`
- `test_monster_avatar_presentation.py`: Automated Test Suite for Monster and Boss Sprite Presentation in Narrative Overlay.
- `test_narrative_backbone.py`: Unit Test Suite for Narrative Backbone: Story, Dialogue, Book Ritual, and Demon Time.
- `test_narrative_polish.py`: Unit tests for narrative polish:
- `test_narrative_streamline.py`
- `test_notification_editor.py`: Unit and integration tests for Notification Plugin Editor and Config Manager.
- `test_perception_and_utility_ai.py`: Unit tests for Sensory Perception System, Squad Token Manager, and Utility Combat Engine.
- `test_physics_timestep.py`: Physics time-step regression test (PERF-01).
- `test_player_damage.py`: Unit test for GAME-01 defend state damage reduction math.
- `test_player_editor.py`: Unit tests for the Player Animation Configurator & Hitbox Tuner (player_editor.py).
- `test_player_moves.py`
- `test_playing_state.py`
- `test_plugin_commit_integrity.py`: tests/test_plugin_commit_integrity.py
- `test_popup_adversarial_m2.py`: Adversarial Verification Suite for Milestone 2:
- `test_popup_controller.py`: Unit tests for popup_controller.py GUI plugin.
- `test_popup_scene_manager.py`: Unit tests for PopupSceneManager and theme-enabled SideNotification.
- `test_pre_level1_menus.py`: Smoke tests for pre-Level 1 flow: Splash -> MainMenu -> Settings/Controls -> StoryState.
- `test_prop_depth_and_integrity.py`: Tests for Foreground Prop Depth Rendering, Deletion Persistence, and CIA Triad Security Hardening.
- `test_save_continue.py`: Tests for SaveManager death auto-save and MainMenu CONTINUE restoration.
- `test_shadow_registry.py`
- `test_side_notification.py`: Unit tests for SideNotification right-side pop-up notification system.
- `test_skeleton_knockback.py`: Unit tests for Skeleton damage/knockback implementation.
- `test_skeleton_teleport_defense.py`
- `test_sound_bender_and_catalog.py`: Automated tests for the Guardian Runner Audio Emotion Catalog, Scene Mood Recipes,
- `test_spritesheet.py`
- `test_story_props_and_music_zones.py`: Verification tests for the "Cycle of Vessels" Storyline Overhaul,
- `test_storyline_config_manager.py`: Unit tests for StorylineConfigManager data-driven plugin architecture.
- `test_telemetry_boss_integration.py`: Unit test verifying boss telemetry tracking and log parsing integration.
- `test_telemetry_opt_out.py`: Unit test for SEC-04 telemetry opt-out logic.
- `test_the_eye.py`: Unit and integration tests for 'The Eye' Story Resource Tree & Dialogue Controller plugin.
- `test_tier5_adversarial_stress.py`: tests/test_tier5_adversarial_stress.py
- `test_transformation_cutscene_audio.py`
- `test_vfx_manager_and_gatekeeper.py`
- `test_voice_manifest.py`: Unit tests for tools/voice_manifest.json validation and hash utilities.
- `test_voiceover_manager.py`: Unit tests for VoiceoverManager runtime playback system.
- `test_wave_editor_behaviour_mapper.py`
- `test_wave_manager.py`
- `test_wiring.py`: Wiring Integration Tests
- `test_world_escalation_and_platforms.py`: Integration and regression tests for Guardian-Runner Zone 1-4 world escalation,
- `test_world_manager.py`

### `tools`
- `build_audio_emotion_catalog.py`: build_audio_emotion_catalog.py — Generates `game_data/audio_emotion_catalog.json`
- `capture_readme_screenshots.py`: capture_readme_screenshots.py — Headless gameplay capture for the README.
- `chatterbox_backend.py`: Chatterbox TTS Generation Backend

## File details

### `analyze_gameplay.py`
- Size: 305 lines
- About: analyze_gameplay.py
- Functions: analyze_session, generate_report, main
- Used by: `tests/test_analyze_gameplay.py`

### `audio_mixer_editor.py`
- Size: 4762 lines
- Class `MixerEditorHandler`: log_message, send_json, do_OPTIONS, do_GET, do_POST
- Functions: extract_jukebox_sounds, start_server
- Uses: `src/game/audio/audio_lock.py`, `src/game/audio/sound_bender.py`, `tools/build_audio_emotion_catalog.py`
- Used by: `tests/test_sound_bender_and_catalog.py`

### `blood_zombie_editor.py`
- Size: 1456 lines
- About: blood_zombie_editor.py
- Class `MetaphorSlider`: __init__, get_handle_pos, draw, handle_event, update_val
- Class `Button`: __init__, draw, handle_event
- Class `BloodParticle`: __init__, update, draw
- Class `BloodZombieEditorApp`: __init__, init_audio, load_config, load_animations, load_player_sprites, get_current_frame_offset, set_current_frame_offset, save_config_file, show_toast, request_save_config, reset_defaults, auto_align_pivots ...
- Uses: `src/game/entities/hitbox_registry.py`, `src/game/services/__init__.py`, `src/game/utils/atomic_save.py`
- Used by: `tests/test_blood_zombie_editor.py`, `tests/test_editor_plugins_roundtrip_integrity.py`

### `boss_editor.py`
- Size: 2373 lines
- About: boss_editor.py
- Class `Slider`: __init__, get_handle_pos, draw, handle_event, update_val
- Class `Button`: __init__, draw, handle_event
- Class `BossEditorApp`: __init__, select_boss, set_category, get_slider_viewport, get_visible_sliders, update_slider_positions, load_boss_config, build_sliders, toggle_autofit, apply_fit_to_slider, load_presets, update_preset_buttons ...
- Uses: `src/game/boss/difficulty_manager.py`, `src/game/debug/telemetry_log_parser.py`, `src/game/editor/preview_scaler.py`, `src/game/entities/boss_manager.py`, `src/game/entities/enemy.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/green_monster.py`, `src/game/entities/skeleton.py`, `src/game/services/config_client.py`, `src/game/services/local_cache.py`, `src/game/utils/atomic_save.py`
- Used by: `tests/test_boss_editor_bat.py`, `tests/test_boss_editor_green_monster.py`, `tests/test_editor_plugins_adversarial_m2.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_skeleton_teleport_defense.py`

### `capture_game.py`
- Size: 353 lines
- About: capture_game.py — Headless screenshot sweep for Pixel Runner.
- Functions: save, tick
- Uses: `src/game/states/ending_state.py`, `src/game/states/game_state.py`, `src/game/states/main_menu_state.py`, `src/game/states/relic_reveal_state.py`, `src/game/states/story_state.py`, `src/game/systems/custom_events.py`

### `controls_editor.py`
- Size: 741 lines
- About: controls_editor.py
- Class `Button`: __init__, draw, handle_event
- Class `ControlsEditorApp`: __init__, _init_joystick, _load_all_animations, _load_frames, _create_dummy_frame, _init_buttons, set_mode, toggle_flip, toggle_enhanced, show_toast, save_config, reset_defaults ...
- Functions: get_fonts
- Uses: `src/game/controls_manager.py`

### `cutscene_editor.py`
- Size: 6001 lines
- About: Transformation Cutscene Visual Configuration Editor & Live Preview Studio.
- Class `CutsceneEditorHandler`: do_GET, do_POST
- Functions: load_config, save_config, get_all_audio_assets, get_available_sounds, get_available_sprites, get_frames_in_dir, run_server
- Uses: `src/game/utils/atomic_save.py`
- Used by: `tests/test_editor_plugins_roundtrip_integrity.py`

### `entity_editor.py`
- Size: 874 lines
- Class `Slider`: __init__, get_handle_pos, draw, handle_event, update_val
- Class `Button`: __init__, draw, handle_event
- Class `HitboxEditorApp`: __init__, scan_level_files, reload_entity, select_entity, update_hitbox_preview, save_current_config, execute_save_commit, reset_current_config, run, handle_events, update, draw ...
- Uses: `src/game/entities/boss_manager.py`, `src/game/entities/enemy.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/generic_npc.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`, `src/game/entities/skeleton.py`, `src/game/entities/wizard_npc.py`

### `fcntl.py`
- Size: 54 lines
- About: Cross-platform fcntl compatibility shim.
- Used by: `level_editor.py`, `src/game/entities/hitbox_registry.py`, `src/game/systems/shadow_registry.py`, `wave_editor.py`

### `level_editor.py`
- Size: 4259 lines
- About: Level Spawner Editor v2  —  Wizard-Style Plugin
- Class `Button`: __init__, draw, on
- Class `TextInput`: __init__, has_selection, get_selection_range, get_selected_text, push_undo, undo, redo, _clamp_indices, delete_selection, insert_text, _point_to_cursor, _ensure_cursor_visible ...
- Class `TextArea`: __init__, has_selection, get_selection_range, get_selected_text, push_undo, undo, redo, _clamp_indices, delete_selection, insert_text, _layout, _cursor_to_line_col ...
- Class `Slider`: __init__, _hx, draw, _set, on
- Class `FolderBrowser`: __init__, _rebuild, _walk, draw, on
- Class `ModalDialog`: __init__, _get_layout, draw, on
- Class `LinuxAssetExplorerModal`: __init__, _scan_directory, _navigate_to, draw, on
- Class `SpritesheetSlicerModal`: __init__, _discover_sheets, get_filtered_sheets, _open_file_explorer, _on_pick_sheet_from_explorer, _load_sheet, recalculate_slices, draw, self_open_explorer, on
- Class `LevelManagerModal`: __init__, _discover_levels, draw, on
- Class `AssetBrowserModal`: __init__, _discover_catalog, _get_thumbnail, get_filtered_items, draw, on
- Class `App`: __init__, _update_minimap_scrub, _get_s5_avail_bounds, _get_s5_canvas_rect, _toggle_panels, _toggle_fullscreen, scan, _is_valid_level, _event_dist_key, load, commit, rollback ...
- Functions: get_clipboard_text, set_clipboard_text, find_prev_word_idx, find_next_word_idx, _npc_key, _registry_key, _scale_from_registry, _load_preview
- Uses: `fcntl.py`, `src/game/entities/hitbox_registry.py`, `src/game/systems/environment_manager.py`, `src/game/utils/atomic_save.py`, `wave_editor.py`
- Used by: `tests/isolated_test_probe.py`, `tests/test_editor_plugins_adversarial_m2.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_level_editor.py`, `tests/test_level_editor_ground_and_prop_fixes.py`, `tests/test_plugin_commit_integrity.py`, `wave_editor.py`

### `main.py`
- Size: 348 lines
- Class `PixelRunnerEngine`: __init__, run
- Functions: init_joystick, get_story_panels, main
- Uses: `src/game/states/game_state.py`, `src/game/states/main_menu_state.py`, `src/game/states/splash_state.py`, `src/game/states/story_state.py`, `src/game/states/transformation_cutscene.py`
- Used by: `tests/test_engine_presentation.py`

### `make_map.py`
- Size: 198 lines
- About: Build PROJECT_MAP.md: what lives where and how the files connect.
- Functions: find_python_files, module_name, analyse, longest_known_prefix, resolve_import, main

### `notification_editor.py`
- Size: 1089 lines
- About: notification_editor.py — Pop-Up & Side Notification Plugin Editor for Pixel-Runner.
- Class `EditorSlider`: __init__, get_handle_pos, handle_event, _update_val_from_mouse, set_value, draw
- Class `EditorToggle`: __init__, handle_event, draw
- Class `EditorButton`: __init__, handle_event, draw
- Class `EditorTextInput`: __init__, handle_event, update, draw
- Class `NotificationEditorApp`: __init__, _load_background_backdrop, _init_controls, _sync_color_sliders, trigger_notification, apply_preset, _reload_all_controls_from_data, save_configuration, reset_defaults, handle_event, update, draw ...
- Functions: make_sys_font, main
- Uses: `src/game/systems/notification_config_manager.py`, `src/game/ui/side_notification.py`
- Used by: `tests/test_notification_editor.py`

### `pixel-runner-api/api/index.py`
- Size: 406 lines
- Class `ConfigPayload`
- Class `SessionPayload`
- Class `EventItem`
- Class `FrameSampleItem`
- Class `AiDirectorPayload`
- Functions: verify_write_access, health_check, get_config, get_config_versions, get_difficulty_recommendation, create_config, post_session, post_events, post_frames, post_ai_director
- Uses: `pixel-runner-api/api/services/cache.py`, `pixel-runner-api/api/services/database.py`, `pixel-runner-api/api/services/difficulty.py`, `pixel-runner-api/api/services/kimi_service.py`

### `pixel-runner-api/api/services/__init__.py`
- Size: 2 lines

### `pixel-runner-api/api/services/cache.py`
- Size: 78 lines
- Functions: get_cached_config, set_cached_config, invalidate_cached_config, get_cached_difficulty, set_cached_difficulty
- Used by: `pixel-runner-api/api/index.py`

### `pixel-runner-api/api/services/database.py`
- Size: 170 lines
- Functions: get_active_config, get_config_versions, insert_config, insert_session, get_session_db_uuid, insert_events, insert_frame_samples, get_recent_sessions
- Used by: `pixel-runner-api/api/index.py`

### `pixel-runner-api/api/services/difficulty.py`
- Size: 54 lines
- About: Difficulty recommendation logic for the Fire Wizard boss.
- Functions: row_to_evaluation_dict
- Uses: `src/game/shared/difficulty_core.py`
- Used by: `pixel-runner-api/api/index.py`

### `pixel-runner-api/api/services/kimi_service.py`
- Size: 193 lines
- Functions: evaluate_telemetry_directive, generate_fallback_directive, sanitize_directive
- Used by: `pixel-runner-api/api/index.py`

### `pixel-runner-api/tests/test_ai_director_api.py`
- Size: 130 lines
- About: FastAPI AI Director Telemetry API Integration Test Suite.
- Functions: test_ai_director_unauthorized_when_secret_set, test_ai_director_valid_fallback_response, test_ai_director_frame_limit, test_kimi_service_mocked_llm_parsing, json_to_bytes

### `pixel-runner-api/tests/test_telemetry_api.py`
- Size: 102 lines
- About: FastAPI Telemetry API Integration Test Suite (TEST-01).
- Functions: test_health_check_endpoint, test_telemetry_session_unauthorized_when_secret_set, test_telemetry_session_valid_insertion, test_telemetry_events_array_cap_limit, test_telemetry_frames_array_cap_limit, test_telemetry_session_invalid_numeric_bounds

### `player_editor.py`
- Size: 1976 lines
- About: player_editor.py
- Class `Slider`: __init__, get_handle_pos, draw, handle_event, update_val
- Class `Checkbox`: __init__, draw, handle_event
- Class `Button`: __init__, draw, handle_event
- Class `PlayerEditorApp`: __init__, load_speed_curve_parameters, load_speed_curve_frame_parameters, save_current_speed_curve_parameters, reset_speed_curve_defaults, get_current_frame_count, enter_mode, exit_app, load_config, scan_backups, load_state_parameters, save_current_state_parameters ...
- Uses: `src/game/utils/atomic_save.py`
- Used by: `tests/test_editor_plugins_adversarial_m2.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_player_editor.py`

### `popup_controller.py`
- Size: 2730 lines
- About: popup_controller.py — Pop-up Notification Control System Plugin for Pixel Runner.
- Class `EntityCatalog`: __init__, load, get_entity, get_all_entities, get_nearest_entity, _find_image_recursive, get_avatar_surface
- Class `IconCatalog`: __init__, scan, get_pack_label, filter_icons, get_thumbnail, _create_fallback_surf
- Class `PopupControllerApp`: __init__, _update_layout, _get_header_rects, _get_filter_rects, _get_editor_rects, _get_add_modal_rects, _get_icon_modal_rects, _open_icon_modal, _close_icon_modal, _apply_selected_icon, _load_font, _load_sys_font ...
- Functions: _safe_float, safe_render_text, draw_icon_search, draw_icon_speaker, draw_icon_disk, draw_icon_play, draw_icon_clock, draw_icon_palette, draw_icon_check, draw_icon_warning, draw_icon_plus, draw_icon_trash, draw_icon_link, draw_icon_image, draw_styled_button, main
- Uses: `src/game/systems/notification_config_manager.py`, `src/game/systems/popup_scene_manager.py`, `src/game/ui/side_notification.py`
- Used by: `tests/test_popup_adversarial_m2.py`, `tests/test_popup_controller.py`

### `power_icons_editor.py`
- Size: 1128 lines
- About: power_icons_editor.py
- Class `Button`: __init__, draw, handle
- Class `Slider`: __init__, _ratio, draw, handle
- Class `TextBox`: __init__, draw, handle
- Class `Toast`: __init__, show, draw
- Class `PowerIconsEditor`: __init__, _default_config, _load_config, save_config, _build_widgets, _build_right_widgets, _get_all_buttons, _refresh_right_widgets, _scan_folders, _load_images, _on_search, _cache_icon_surfs ...
- Functions: make_font, draw_rect_alpha, draw_text, draw_panel
- Uses: `src/game/utils/atomic_save.py`
- Used by: `tests/test_editor_plugins_roundtrip_integrity.py`

### `render_overlay_test.py`
- Size: 40 lines
- Functions: dummy_callback
- Uses: `src/game/ui/cinematic_narrative_overlay.py`

### `setup_env.py`
- Size: 132 lines
- About: Pixel-Runner & V3X Engine Cross-Platform Environment Installer
- Functions: print_step, run_cmd, main

### `shadow_editor.py`
- Size: 648 lines
- About: Shadow Tuning & Alignment Studio.
- Class `Slider`: __init__, get_handle_pos, set_value, update_from_mouse, handle_event, draw
- Class `Button`: __init__, handle_event, draw
- Class `ToastNotification`: __init__, show, update, draw
- Class `ShadowEditorApp`: __init__, load_selected_entity, apply_current_sliders_to_profile, apply_preset, save_current_profile, reset_current_profile, handle_events, update, draw_viewport_background, draw, run
- Uses: `src/game/entities/enemy.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/generic_npc.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`, `src/game/entities/skeleton.py`, `src/game/entities/wizard_npc.py`, `src/game/systems/shadow_registry.py`, `src/game/systems/shadow_renderer.py`

### `split_spritesheet.py`
- Size: 165 lines
- About: Sprite Sheet Splitter Utility
- Functions: pad_number, split_spritesheet, main
- Used by: `tests/test_spritesheet.py`, `wave_editor.py`

### `src/game/__init__.py`
- Size: 2 lines

### `src/game/ai/__init__.py`
- Size: 19 lines
- About: AI Package — Sensory perception, squad token manager, squad coordinator, and utility combat engine.
- Uses: `src/game/ai/perception_system.py`, `src/game/ai/squad_coordinator.py`, `src/game/ai/squad_token_manager.py`, `src/game/ai/utility_combat_engine.py`
- Used by: `src/game/entities/base_enemy.py`, `src/game/entities/bloo_zombie.py`, `src/game/entities/dark_ronin.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/green_monster.py`, `src/game/entities/skeleton.py`, `src/game/states/game_state.py`, `tests/test_blood_zombie_behavior.py`

### `src/game/ai/perception_system.py`
- Size: 198 lines
- About: Sensory Perception Engine — Human-like vision cones, sound listening, and reaction time buffer.
- Class `AlertLevel`
- Class `PerceptionSystem`: __init__, update, _check_vision, _check_hearing
- Uses: `src/game/entities/player.py`
- Used by: `src/game/ai/__init__.py`, `tests/test_perception_and_utility_ai.py`

### `src/game/ai/squad_coordinator.py`
- Size: 171 lines
- About: Squad Coordinator — Human-like squad tactical roles, flanking surround maneuvers, and pincer attacks.
- Class `SquadRole`
- Class `SquadCoordinator`: get_instance, __init__, clear, update_squad_roles, get_role, get_target_offset_x, should_trigger_pincer_attack, clear
- Used by: `src/game/ai/__init__.py`, `tests/test_skeleton_teleport_defense.py`

### `src/game/ai/squad_token_manager.py`
- Size: 101 lines
- About: Squad Combat Token Manager — Token bucket system for tactical squad coordination.
- Class `SquadTokenManager`: get_instance, __init__, register_enemy, unregister_enemy, request_attack_token, release_attack_token, clear
- Used by: `src/game/ai/__init__.py`, `tests/test_perception_and_utility_ai.py`, `tests/test_skeleton_teleport_defense.py`

### `src/game/ai/utility_combat_engine.py`
- Size: 210 lines
- About: Utility Combat Engine — Action evaluation, combat spacing, whiff punishment, and telemetry adaptation.
- Class `TacticalAction`
- Class `UtilityCombatEngine`: __init__, evaluate_action, _adapt_from_telemetry
- Uses: `src/game/debug/gameplay_tracker.py`, `src/game/entities/player.py`
- Used by: `src/game/ai/__init__.py`, `tests/test_perception_and_utility_ai.py`

### `src/game/audio/__init__.py`
- Size: 6 lines
- Uses: `src/game/audio/combat_collision_logger.py`
- Used by: `src/game/states/game_state.py`, `src/game/systems/combat_system.py`

### `src/game/audio/audio_lock.py`
- Size: 99 lines
- Class `AudioValidationError`
- Functions: calculate_file_hash, calculate_config_hash, generate_lock_data, save_config_and_lock, verify_config_integrity
- Uses: `src/game/utils/atomic_save.py`
- Used by: `audio_mixer_editor.py`, `src/game/audio/entity_audio_mixin.py`, `src/game/entities/player.py`, `tests/test_all_plugins_cia_integrity.py`, `tests/test_audio_lock.py`, `tests/test_boss_music_sequence.py`, `tests/test_master_audio_config.py`, `tests/test_story_props_and_music_zones.py`

### `src/game/audio/combat_collision_logger.py`
- Size: 131 lines
- Class `CombatCollisionLogger`: __init__, get_instance, log_collision, get_encounter_logs
- Functions: _load_collision_map_from_config
- Used by: `src/game/audio/__init__.py`, `tests/test_combat_collision_logger.py`

### `src/game/audio/entity_audio_mixin.py`
- Size: 198 lines
- About: EntityAudioMixin — generic, reusable mixin for frame-precise audio triggers.
- Class `EntityAudioMixin`: _init_entity_audio_config, _update_animation_audio
- Uses: `src/game/audio/audio_lock.py`
- Used by: `src/game/entities/base_enemy.py`, `src/game/entities/bloo_zombie.py`, `src/game/entities/dark_ronin.py`, `src/game/entities/enemy.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/green_monster.py`, `src/game/entities/skeleton.py`

### `src/game/audio/sound_bender.py`
- Size: 569 lines
- About: sound_bender.py — DSP Sound Bending & Multi-Layer Audio Baker for Guardian Runner.
- Functions: _ensure_mixer_initialized, load_audio_array, pitch_shift_array, _fft_filter, apply_drive, _generate_space_ir, apply_reverb, apply_envelope, process_single_layer, _resolve_gain, render_bent_recipe, save_wav_array, bake_sound_to_disk
- Used by: `audio_mixer_editor.py`, `tests/test_sound_bender_and_catalog.py`, `tools/build_audio_emotion_catalog.py`

### `src/game/audio/spotlight_sfx.py`
- Size: 89 lines
- Class `SpotlightSFXManager`: __init__, update, _init_trackers, stop_all
- Class `SFXTracker`: __init__, _resolve_time, update

### `src/game/audio/voiceover_manager.py`
- Size: 146 lines
- About: VoiceoverManager — Lightweight runtime playback manager for pre-baked voiceover audio.
- Class `VoiceoverManager`: __init__, load_manifest, play_line, stop, is_playing, current_line, has_line, cleanup
- Used by: `src/game/states/story_state.py`, `src/game/systems/cutscene_manager.py`, `tests/test_voiceover_manager.py`

### `src/game/boss/difficulty_manager.py`
- Size: 14 lines
- About: Difficulty and intelligence scaling manager for the Fire Wizard boss.
- Class `DifficultyManager`
- Uses: `src/game/shared/difficulty_core.py`
- Used by: `boss_editor.py`, `tests/test_difficulty_plugin.py`, `tests/test_difficulty_sync.py`, `tests/test_telemetry_boss_integration.py`, `wizard_editor.py`

### `src/game/controls_manager.py`
- Size: 339 lines
- About: src/game/controls_manager.py
- Class `ControlsManager`: __new__, __init__, get_mode, set_mode, load_config, save_config, reset_to_defaults, get_binding, set_binding, get_display_name_for_binding, get_keycode, _check_single_joystick_input ...
- Uses: `src/game/utils/atomic_save.py`
- Used by: `controls_editor.py`, `src/game/entities/player.py`, `src/game/ui/power_icons_manager.py`, `tests/test_all_plugins_cia_integrity.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_joystick_hotplug.py`

### `src/game/debug/__init__.py`
- Size: 2 lines
- About: Debug tools and telemetry systems for Pixel Runner.

### `src/game/debug/gameplay_tracker.py`
- Size: 743 lines
- About: Gameplay telemetry system for frame-by-frame logging and AI tuning.
- Class `EventType`
- Class `GameplayTracker`: get_instance, set_boss_key, __init__, _initialize_session, _rotate_file, _write_manifest, _check_rotation, log_event, session_metrics, _serialize_entity, sample_frame, cache_pixel_signature ...
- Uses: `src/game/services/__init__.py`
- Used by: `src/game/ai/utility_combat_engine.py`, `src/game/entities/fire_wizard.py`, `src/game/states/game_state.py`, `tests/test_difficulty_plugin.py`, `tests/test_gameplay_tracker.py`, `tests/test_gameplay_tracker_boss_key.py`, `tests/test_telemetry_boss_integration.py`

### `src/game/debug/simulation_runner.py`
- Size: 446 lines
- About: SimulationRunner — Decoupled automated level and wave simulation report runner.
- Class `SimulationRunner`: __init__, update_simulation, write_simulation_report
- Uses: `src/game/entities/hitbox_registry.py`, `src/game/entities/skeleton.py`, `src/game/states/game_state.py`
- Used by: `src/game/states/game_state.py`, `tests/test_level_editor.py`

### `src/game/debug/telemetry_log_parser.py`
- Size: 295 lines
- About: Telemetry log parser for gameplay session records.
- Class `TelemetryLogParser`: __init__, _group_rotated_files, get_latest_session, get_recent_sessions, parse_session
- Used by: `boss_editor.py`, `tests/test_difficulty_plugin.py`, `tests/test_telemetry_boss_integration.py`, `wizard_editor.py`

### `src/game/editor/preview_scaler.py`
- Size: 65 lines
- About: Auto-fit aspect-ratio preview scaler for Pygame animation sprites.
- Class `PreviewScaler`: calculate_auto_fit
- Used by: `boss_editor.py`, `tests/test_boss_editor_bat.py`, `tests/test_difficulty_plugin.py`, `wizard_editor.py`

### `src/game/effects/__init__.py`
- Size: 2 lines
- About: Effects package initialization.

### `src/game/effects/clean_camera_zoom.py`
- Size: 87 lines
- About: Clean, crystal-clear camera zoom & focus without wave distortion or screen shake.
- Class `CleanCameraZoom`: __init__, zoom_in, zoom_out, update, apply
- Used by: `src/game/states/game_state.py`

### `src/game/effects/lightning_effect.py`
- Size: 107 lines
- About: Black & White Lightning Flash Effect module for Pixel-Runner.
- Class `LightningEffect`: __init__, get_instance, trigger, _generate_bolts, update, render
- Used by: `src/game/entities/bloo_zombie.py`, `src/game/entities/generic_npc.py`, `src/game/states/game_state.py`, `storyline_editor.py`, `tests/test_lightning_effect.py`

### `src/game/effects/particle_system.py`
- Size: 335 lines
- About: ParticleSystem — High-performance procedural particle engine for Pixel-Runner.
- Class `Particle`: reset
- Class `ParticlePool`: __init__, acquire, release
- Class `ParticleManager`: __init__, register_events, spawn_blood_splash, spawn_sparks, spawn_soul_wisps, spawn_toxic_splash, spawn_bone_dust, spawn_shadow_particles, spawn_fire_embers, _on_damage_dealt, _on_entity_died, update ...
- Used by: `src/game/states/game_state.py`

### `src/game/effects/trippy_zoom.py`
- Size: 232 lines
- About: Combat Impact Dolly Zoom with Sinusoidal Phase Distortion and Trauma Screen Vibration.
- Class `TrIPPyZoomEffect`: __init__, is_active, trigger, update, apply
- Used by: `src/game/states/game_state.py`

### `src/game/effects/vfx_manager.py`
- Size: 168 lines
- About: Modular Impact & Hit Visual Effect Manager.
- Class `VisualEffect`: __init__, update, draw
- Class `VisualEffectManager`: get_effect_frames, spawn_hit_vfx, update, draw, clear
- Used by: `src/game/entities/green_monster.py`, `src/game/states/game_state.py`, `src/game/systems/combat_system.py`, `tests/test_vfx_manager_and_gatekeeper.py`

### `src/game/entities/__init__.py`
- Size: 4 lines
- Uses: `src/game/entities/dark_ronin.py`, `src/game/entities/enemy.py`, `src/game/entities/player.py`

### `src/game/entities/base_enemy.py`
- Size: 177 lines
- About: Base Enemy Class providing unified combat feel, hit reactions, force field shields,
- Class `BaseEnemyShardParticle`: __init__, update, draw
- Class `BaseEnemy`: __init__, health, max_health, is_dead, apply_corruption_scaling, get_render_position, trigger_hit_flash, draw_white_hit_flash, draw
- Uses: `src/game/ai/__init__.py`, `src/game/audio/entity_audio_mixin.py`, `src/game/entities/player.py`
- Used by: `src/game/entities/fire_wizard.py`, `src/game/entities/green_monster.py`, `src/game/entities/skeleton.py`

### `src/game/entities/bat.py`
- Size: 155 lines
- Class `Bat`: __init__, set_scale, load_animations, update, draw

### `src/game/entities/bloo_zombie.py`
- Size: 1122 lines
- About: Blood Zombie (Bloo Zombie) enemy entity with skeleton-based combat mechanics.
- Class `BloodZombieState`
- Class `StateConfig`
- Class `ShieldShardParticle`: __init__, update, draw
- Class `BloodZombie`: apply_corruption_scaling, __init__, _load_frames, health, max_health, entity_id, is_dead, current_frame_index, last_ai_action, attack_count, apply_config, get_metadata ...
- Uses: `src/game/ai/__init__.py`, `src/game/audio/entity_audio_mixin.py`, `src/game/effects/lightning_effect.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`, `src/game/services/__init__.py`
- Used by: `src/game/entities/boss_manager.py`, `tests/test_blood_zombie_behavior.py`, `tests/test_boss_manager_boss_key.py`, `tests/test_config_sync.py`, `tests/test_entity_editor_sync.py`, `tests/test_hit_frame_state_reset.py`, `tests/test_narrative_polish.py`

### `src/game/entities/boss_manager.py`
- Size: 198 lines
- About: Boss Manager module containing Registry-based Factory and UI drawing logic.
- Class `BossManager`: resolve_boss_class, spawn_boss, get_active_boss, is_boss_active, draw_boss_health_bar
- Uses: `src/game/entities/bloo_zombie.py`, `src/game/entities/dark_ronin.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/green_monster.py`, `src/game/entities/skeleton.py`
- Used by: `boss_editor.py`, `entity_editor.py`, `src/game/states/game_state.py`, `src/game/ui/hud_overlay.py`, `tests/test_boss_manager_boss_key.py`, `tests/test_story_props_and_music_zones.py`

### `src/game/entities/dark_ronin.py`
- Size: 825 lines
- About: DarkRonin enemy & final boss module  -  High-speed warrior with dash-slash combat AI.
- Class `DarkRoninState`
- Class `StateConfig`
- Class `DarkRonin`: __init__, apply_corruption_scaling, is_dead, is_invincible, health, max_health, direction, _load_animations, set_ground_y, set_state, update, _update_animation ...
- Uses: `src/game/ai/__init__.py`, `src/game/audio/entity_audio_mixin.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`
- Used by: `src/game/entities/__init__.py`, `src/game/entities/boss_manager.py`, `src/game/states/game_state.py`, `src/game/systems/combat_system.py`, `tests/test_dark_ronin.py`, `tests/test_story_props_and_music_zones.py`, `tests/test_world_escalation_and_platforms.py`

### `src/game/entities/enemy.py`
- Size: 412 lines
- Class `EnemyState`
- Class `BatFlightState`
- Class `EnemyStateConfig`: __init__
- Class `Enemy`: __init__, metadata, y_base, y_base, take_damage, update_flight_physics, update, _generate_shadow_surface, draw
- Uses: `src/game/audio/entity_audio_mixin.py`, `src/game/entities/hitbox_registry.py`, `src/game/services/config_client.py`
- Used by: `boss_editor.py`, `entity_editor.py`, `shadow_editor.py`, `src/game/entities/__init__.py`, `src/game/states/game_state.py`, `src/game/systems/combat_system.py`, `tests/test_boss_editor_bat.py`, `tests/test_entity_editor_sync.py`

### `src/game/entities/fire_wizard.py`
- Size: 741 lines
- About: Fire Wizard boss module with specialized AI and frame-precise spell casting.
- Class `Fireball`: __init__, update, draw
- Class `FireWizardState`
- Class `StateConfig`
- Class `FireWizard`: __init__, apply_config, _load_frames, health, max_health, entity_id, is_dead, current_frame_index, is_in_hit_frame, should_deal_damage, register_hit, try_register_hit ...
- Uses: `src/game/ai/__init__.py`, `src/game/audio/entity_audio_mixin.py`, `src/game/debug/gameplay_tracker.py`, `src/game/entities/base_enemy.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`, `src/game/services/__init__.py`
- Used by: `boss_editor.py`, `entity_editor.py`, `shadow_editor.py`, `src/game/entities/boss_manager.py`, `src/game/states/game_state.py`, `src/game/systems/combat_system.py`, `tests/test_difficulty_plugin.py`, `tests/test_entity_editor_sync.py`, `tests/test_fire_wizard_apply_config.py`, `tests/test_hit_frame_state_reset.py`, `tests/test_wiring.py`, `tests/test_world_escalation_and_platforms.py`

### `src/game/entities/generic_npc.py`
- Size: 830 lines
- About: Generic NPC — a data-driven NPC that can use any sprite folder.
- Class `_GenericNPCState`
- Class `GenericNPC`: __init__, _build_prompt, get_dialogue, can_interact, has_been_used, mark_interacted, _apply_trimmed_hitbox, set_state, trigger_death, reset, check_proximity, update ...
- Functions: _find_action_folder
- Uses: `src/game/effects/lightning_effect.py`, `src/game/entities/hitbox_registry.py`
- Used by: `entity_editor.py`, `shadow_editor.py`, `src/game/states/game_state.py`, `src/game/systems/cutscene_manager.py`, `tests/test_generic_npc_death.py`, `tests/test_generic_npc_intro_sequence.py`, `tests/test_narrative_polish.py`, `tests/test_narrative_streamline.py`, `tests/test_world_escalation_and_platforms.py`

### `src/game/entities/green_monster.py`
- Size: 992 lines
- About: Green Monster ("The Gatekeeper") boss module.
- Class `ToxicGlob`: __init__, update, draw
- Class `MagicShotProjectile`: __init__, update, draw
- Class `GatekeeperState`
- Class `StateConfig`
- Class `GreenMonster`: __init__, apply_config, _load_scaled, health, max_health, entity_id, is_dead, is_in_hit_frame, should_deal_damage, register_hit, try_register_hit, get_current_attack_damage ...
- Uses: `src/game/ai/__init__.py`, `src/game/audio/entity_audio_mixin.py`, `src/game/effects/vfx_manager.py`, `src/game/entities/base_enemy.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`, `src/game/services/__init__.py`
- Used by: `boss_editor.py`, `src/game/entities/boss_manager.py`, `src/game/states/game_state.py`, `src/game/systems/combat_system.py`, `tests/test_boss_defeat_pipeline.py`, `tests/test_entity_editor_sync.py`, `tests/test_green_monster_walk_teleport.py`, `tests/test_hit_frame_state_reset.py`, `tests/test_vfx_manager_and_gatekeeper.py`, `tests/test_world_escalation_and_platforms.py`

### `src/game/entities/hitbox_registry.py`
- Size: 327 lines
- Class `HitboxMargins`
- Class `HitboxRegistry`: _normalize_key, _load_config, save_all, begin_transaction, commit_transaction, rollback_transaction, get_margins, has_custom_margins, update_margins, sync_with_level_config
- Uses: `fcntl.py`, `src/game/services/__init__.py`, `src/game/utils/atomic_save.py`
- Used by: `blood_zombie_editor.py`, `entity_editor.py`, `level_editor.py`, `shadow_editor.py`, `src/game/debug/simulation_runner.py`, `src/game/entities/bloo_zombie.py`, `src/game/entities/dark_ronin.py`, `src/game/entities/enemy.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/generic_npc.py`, `src/game/entities/green_monster.py`, `src/game/entities/player.py`, `src/game/entities/skeleton.py`, `src/game/entities/wizard_npc.py`, `src/game/states/game_state.py`, `tests/conftest.py`, `tests/test_all_plugins_cia_integrity.py`, `tests/test_boss_editor_bat.py`, `tests/test_config_sync.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_entity_editor_sync.py`, `tests/test_level_sync.py`, `tests/test_wiring.py`, `wave_editor.py`

### `src/game/entities/player.py`
- Size: 2007 lines
- About: Player entity module with comprehensive state machine animation system.
- Class `PlayerState`
- Class `StateConfig`
- Class `Player`: to_dict, __init__, _init_audio_config, _load_all_animations, _load_frames, is_invincible, health, health, max_health, max_health, mana, mana ...
- Uses: `src/game/audio/audio_lock.py`, `src/game/controls_manager.py`, `src/game/entities/hitbox_registry.py`, `src/game/services/__init__.py`, `src/game/ui/power_icons_manager.py`
- Used by: `entity_editor.py`, `shadow_editor.py`, `src/game/ai/perception_system.py`, `src/game/ai/utility_combat_engine.py`, `src/game/entities/__init__.py`, `src/game/entities/base_enemy.py`, `src/game/entities/bloo_zombie.py`, `src/game/entities/dark_ronin.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/green_monster.py`, `src/game/entities/skeleton.py`, `src/game/states/game_state.py`, `src/game/systems/combat_system.py`, `src/game/systems/corruption_manager.py`, `src/game/systems/whisperer_system.py`, `take_all_screenshots.py`, `tests/test_boss_arena_expansion.py`, `tests/test_cinematic_narrative_overlay.py`, `tests/test_engine_presentation.py`, `tests/test_entity_editor_sync.py`, `tests/test_hazard_props.py`, `tests/test_hit_frame_state_reset.py`, `tests/test_joystick_hotplug.py`, `tests/test_physics_timestep.py`, `tests/test_player_damage.py`, `tests/test_player_moves.py`, `tests/test_vfx_manager_and_gatekeeper.py`, `tests/test_wiring.py`, `tests/test_world_escalation_and_platforms.py`

### `src/game/entities/skeleton.py`
- Size: 1527 lines
- About: Skeleton enemy module with precision frame-based combat system.
- Class `SkeletonState`
- Class `StateConfig`
- Class `BoneShardParticle`: __init__, update, draw
- Class `BoneDustEffect`: __init__, update, draw
- Class `Skeleton`: __init__, _normalize_folder_body_alignment, _load_spritesheet_animations, _load_frames, health, max_health, entity_id, is_dead, is_teleporting, is_invincible, current_frame_index, is_in_hit_frame ...
- Uses: `src/game/ai/__init__.py`, `src/game/audio/entity_audio_mixin.py`, `src/game/entities/base_enemy.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`, `src/game/services/__init__.py`
- Used by: `boss_editor.py`, `entity_editor.py`, `shadow_editor.py`, `src/game/debug/simulation_runner.py`, `src/game/entities/boss_manager.py`, `src/game/states/game_state.py`, `src/game/systems/combat_system.py`, `take_all_screenshots.py`, `tests/test_hit_frame_state_reset.py`, `tests/test_skeleton_knockback.py`, `tests/test_skeleton_teleport_defense.py`, `tests/test_vfx_manager_and_gatekeeper.py`, `tests/test_wave_editor_behaviour_mapper.py`, `tests/test_wiring.py`, `tests/test_world_escalation_and_platforms.py`

### `src/game/entities/wizard_npc.py`
- Size: 223 lines
- Class `NPCState`
- Class `WizardNPC`: __init__, _load_animations, _build_prompt, get_dialogue, can_interact, has_been_used, mark_interacted, reset, check_proximity, update, draw
- Uses: `src/game/entities/hitbox_registry.py`
- Used by: `entity_editor.py`, `shadow_editor.py`, `src/game/states/game_state.py`

### `src/game/levels/__init__.py`
- Size: 2 lines

### `src/game/levels/ldtk_importer.py`
- Size: 180 lines
- About: LDtk Importer — Parses LDtk level projects (.ldtk) and converts them into Pixel-Runner level configurations.
- Class `LDtkImporter`: load_ldtk_file, convert_ldtk_to_level_config, import_and_save
- Used by: `tests/test_environment_and_ldtk.py`

### `src/game/plugins/__init__.py`
- Size: 2 lines
- About: Plugins package initialization.

### `src/game/services/__init__.py`
- Size: 7 lines
- Uses: `src/game/services/ai_director_client.py`, `src/game/services/config_client.py`, `src/game/services/difficulty_client.py`, `src/game/services/local_cache.py`, `src/game/services/telemetry_client.py`
- Used by: `blood_zombie_editor.py`, `src/game/debug/gameplay_tracker.py`, `src/game/entities/bloo_zombie.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/green_monster.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`, `src/game/entities/skeleton.py`, `src/game/states/game_state.py`, `tests/test_config_sync.py`, `tests/test_entity_editor_sync.py`, `tests/test_gameplay_tracker_boss_key.py`

### `src/game/services/ai_director_client.py`
- Size: 88 lines
- Class `AiDirectorClient`: is_ai_director_enabled, get_active_directive, request_directive_async, _fetch_directive
- Used by: `src/game/services/__init__.py`, `src/game/services/telemetry_client.py`, `src/game/states/game_state.py`, `test_ai_director.py`, `tests/test_ai_director_client.py`

### `src/game/services/config_client.py`
- Size: 284 lines
- Class `ConfigClient`: check_for_updates, _deep_merge, fetch_config, push_config, save_and_sync, _send_push_to_api, _async_api_sync, invalidate_cache, _fetch_from_api, _load_fallback
- Uses: `src/game/services/local_cache.py`
- Used by: `boss_editor.py`, `src/game/entities/enemy.py`, `src/game/services/__init__.py`, `tests/test_boss_editor_bat.py`, `tests/test_config_client_local_override.py`, `tests/test_config_sync.py`, `tests/test_config_sync_save.py`

### `src/game/services/difficulty_client.py`
- Size: 71 lines
- Class `DifficultyFetchHandle`: __init__, _set_result, is_done, result
- Class `DifficultyClient`: fetch_recommendation_async, _fetch
- Used by: `src/game/services/__init__.py`, `tests/test_difficulty_client.py`

### `src/game/services/local_cache.py`
- Size: 156 lines
- Class `LocalCache`: _initialize, get_config, set_config, queue_telemetry, get_pending_telemetry, delete_queued_telemetry
- Used by: `boss_editor.py`, `src/game/services/__init__.py`, `src/game/services/config_client.py`, `src/game/services/telemetry_client.py`, `tests/test_config_sync_save.py`

### `src/game/services/save_manager.py`
- Size: 160 lines
- About: SaveManager — Atomic, JSON-based persistence system for Pixel-Runner.
- Class `SaveSlot`: to_dict, from_dict
- Class `SaveManager`: _ensure_dir, save, load, delete, auto_save
- Uses: `src/game/states/game_state.py`
- Used by: `src/game/states/game_state.py`, `src/game/systems/ending_manager.py`, `tests/test_save_continue.py`

### `src/game/services/telemetry_client.py`
- Size: 200 lines
- Class `TelemetryClient`: is_telemetry_enabled, submit_session, submit_events, submit_frames, _maybe_flush, retry_pending_telemetry, _post_telemetry, _run_retry_loop
- Uses: `src/game/services/ai_director_client.py`, `src/game/services/local_cache.py`
- Used by: `src/game/services/__init__.py`, `tests/test_telemetry_opt_out.py`

### `src/game/services/watsonx_dialogue_client.py`
- Size: 138 lines
- About: WatsonxDialogueClient — async dynamic dialogue generation via IBM watsonx.ai.
- Class `WatsonxDialogueClient`: __init__, _get_client, generate_andras_taunt, _fallback, shutdown
- Used by: `src/game/systems/whisperer_system.py`

### `src/game/shared/difficulty_core.py`
- Size: 300 lines
- About: Canonical Shared Difficulty Core for Pixel-Runner.
- Class `DifficultyCore`: evaluate_sessions, adjust_difficulty_level, get_preset_config
- Used by: `pixel-runner-api/api/services/difficulty.py`, `src/game/boss/difficulty_manager.py`

### `src/game/states/__init__.py`
- Size: 16 lines
- Uses: `src/game/states/game_state.py`, `src/game/states/main_menu_state.py`, `src/game/states/settings_state.py`, `src/game/states/splash_state.py`, `src/game/states/story_state.py`, `src/game/states/transformation_cutscene.py`

### `src/game/states/controls_state.py`
- Size: 196 lines
- About: ControlsState - Player-friendly Controls screen reading live from controls_config.json.
- Class `ControlsState`: __init__, _load_bindings, _on_back, handle_event, update, draw
- Functions: _fmt_key, _fmt_pad
- Used by: `src/game/states/main_menu_state.py`, `tests/test_pre_level1_menus.py`

### `src/game/states/ending_state.py`
- Size: 331 lines
- About: EndingState — three-branch ending cutscene for Pixel-Runner.
- Class `EndingType`
- Class `EndingState`: __init__, on_enter, on_exit, handle_event, update, draw, _draw_centred_text, _draw_credits, _next_line, _advance_phase, _finish
- Uses: `src/game/states/main_menu_state.py`
- Used by: `capture_game.py`, `src/game/systems/ending_manager.py`

### `src/game/states/game_state.py`
- Size: 2860 lines
- About: Game state module implementing the main gameplay loop.
- Class `GameState`: __init__, _restore_from_save, _setup_triggers, _setup_interaction_points, _get_active_spawn_zones, _get_spawn_zone, _setup_world_events, _handle_interaction_spawn, _handle_npc_spawn, _handle_enemy_wave, _handle_boss_spawn, _dispatch_in_combat_taunt ...
- Uses: `src/game/ai/__init__.py`, `src/game/audio/__init__.py`, `src/game/debug/gameplay_tracker.py`, `src/game/debug/simulation_runner.py`, `src/game/effects/clean_camera_zoom.py`, `src/game/effects/lightning_effect.py`, `src/game/effects/particle_system.py`, `src/game/effects/trippy_zoom.py`, `src/game/effects/vfx_manager.py`, `src/game/entities/boss_manager.py`, `src/game/entities/dark_ronin.py`, `src/game/entities/enemy.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/generic_npc.py`, `src/game/entities/green_monster.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`, `src/game/entities/skeleton.py`, `src/game/entities/wizard_npc.py`, `src/game/services/__init__.py`, `src/game/services/ai_director_client.py`, `src/game/services/save_manager.py`, `src/game/states/playing_state.py`, `src/game/systems/boss_encounter_manager.py`, `src/game/systems/combat_system.py`, `src/game/systems/corruption_manager.py`, `src/game/systems/custom_events.py`, `src/game/systems/cutscene_manager.py`, `src/game/systems/demon_time_system.py`, `src/game/systems/ending_manager.py`, `src/game/systems/environment_manager.py`, `src/game/systems/item_lore_system.py`, `src/game/systems/popup_scene_manager.py`, `src/game/systems/relic_manager.py`, `src/game/systems/shadow_renderer.py`, `src/game/systems/storyline_config_manager.py`, `src/game/systems/wave_manager.py`, `src/game/systems/whisperer_system.py`, `src/game/systems/world_manager.py`, `src/game/ui/__init__.py`, `src/game/ui/cinematic_narrative_overlay.py`, `src/game/ui/hud_overlay.py`
- Used by: `capture_game.py`, `main.py`, `src/game/debug/simulation_runner.py`, `src/game/services/save_manager.py`, `src/game/states/__init__.py`, `src/game/states/main_menu_state.py`, `src/game/systems/combat_system.py`, `src/game/systems/cutscene_manager.py`, `take_all_screenshots.py`, `take_ui_screenshot.py`, `tests/test_boss_arena_expansion.py`, `tests/test_boss_defeat_pipeline.py`, `tests/test_boss_music_sequence.py`, `tests/test_cinematic_narrative_overlay.py`, `tests/test_generic_npc_intro_sequence.py`, `tests/test_hazard_props.py`, `tests/test_narrative_backbone.py`, `tests/test_playing_state.py`, `tests/test_wiring.py`, `tests/test_world_escalation_and_platforms.py`, `tools/capture_readme_screenshots.py`

### `src/game/states/main_menu_state.py`
- Size: 322 lines
- Class `MainMenuState`: __init__, load_frames, _has_resumable_save, _build_menu_layout, _play_nav_sfx, continue_game, start_game, open_settings, open_controls, exit_game, on_enter, handle_event ...
- Uses: `src/game/states/controls_state.py`, `src/game/states/game_state.py`, `src/game/states/settings_state.py`
- Used by: `capture_game.py`, `main.py`, `src/game/states/__init__.py`, `src/game/states/ending_state.py`, `take_all_screenshots.py`, `tests/test_pre_level1_menus.py`, `tools/capture_readme_screenshots.py`

### `src/game/states/playing_state.py`
- Size: 41 lines
- About: PlayingState — Primary gameplay state managing core update/draw loop and state transitions.
- Class `PlayingState`: __init__, on_enter, on_exit, handle_event, update, draw
- Used by: `src/game/states/game_state.py`, `tests/test_playing_state.py`

### `src/game/states/relic_reveal_state.py`
- Size: 348 lines
- About: RelicRevealState  -  Atmospheric memory-flashback & relic lore overlay State.
- Class `RelicRevealState`: __init__, on_enter, on_exit, update, _wrap_text, draw, dismiss, handle_event
- Functions: _load_pixel_font
- Uses: `src/game/ui/animated_dialogue_renderer.py`
- Used by: `capture_game.py`, `src/game/systems/relic_manager.py`, `tests/test_story_props_and_music_zones.py`

### `src/game/states/settings_state.py`
- Size: 391 lines
- Class `SettingsState`: __init__, _on_save_and_confirm, _on_cancel, _on_back, _get_value, _set_value, _change_val, handle_event, update, draw
- Used by: `src/game/states/__init__.py`, `src/game/states/main_menu_state.py`, `tests/test_pre_level1_menus.py`

### `src/game/states/splash_state.py`
- Size: 158 lines
- Class `SplashState`: __init__, handle_event, update, draw
- Used by: `main.py`, `src/game/states/__init__.py`, `tests/test_pre_level1_menus.py`

### `src/game/states/story_state.py`
- Size: 491 lines
- About: Prologue Story State  -  Atmospheric scene with NPC-style dialogue presentation.
- Class `StoryState`: __init__, _load_chapter, _word_wrap, on_enter, _start_intro_video, _stop_intro_video, on_exit, handle_event, update, draw
- Uses: `src/game/audio/voiceover_manager.py`, `src/game/ui/animated_dialogue_renderer.py`
- Used by: `capture_game.py`, `main.py`, `src/game/states/__init__.py`, `take_all_screenshots.py`, `take_screenshot.py`, `tests/test_pre_level1_menus.py`, `tests/test_story_props_and_music_zones.py`, `tests/test_wiring.py`, `tools/capture_readme_screenshots.py`

### `src/game/states/transformation_cutscene.py`
- Size: 1032 lines
- About: Transformation cutscene state — Dynamic, non-cinematic transformation sequence.
- Class `_Phase`
- Class `_CameraRig`: __init__, set_zoom, set_sway, set_shake, update, apply
- Class `_VortexParticle`: __init__
- Class `_GravityVortexEngine`: __init__, resize, set_inward_gravity, set_explosion, set_ambient, update, draw
- Class `TransformationCutscene`: __init__, _load_config, _reset_state, _load_scaled, _play_single_sound, _play_sfx_list, _update_audio, on_enter, handle_event, update, _update_fade_in, _update_orb_collapse ...
- Functions: _ease_in_out, _lerp
- Used by: `main.py`, `src/game/states/__init__.py`, `tests/test_transformation_cutscene_audio.py`

### `src/game/systems/boss_encounter_manager.py`
- Size: 164 lines
- About: Boss Encounter Manager — orchestrates pre-fight dialogue, AI freeze,
- Class `BossEncounterManager`: __init__, begin_encounter, on_boss_died, update, is_boss_frozen, advance_sequence, is_final_boss, _show_next_line
- Used by: `src/game/states/game_state.py`, `tests/test_monster_avatar_presentation.py`

### `src/game/systems/combat_system.py`
- Size: 412 lines
- About: CombatSystem — Decoupled combat processing system.
- Class `CombatSystem`: __init__, process_combat, process_player_attacks, _apply_player_damage_to_enemy, process_enemy_attacks, _handle_skeleton_attack, _detonate_mine_blast, check_environmental_hazards, _apply_knockback_to_player
- Uses: `src/game/audio/__init__.py`, `src/game/effects/vfx_manager.py`, `src/game/entities/dark_ronin.py`, `src/game/entities/enemy.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/green_monster.py`, `src/game/entities/player.py`, `src/game/entities/skeleton.py`, `src/game/states/game_state.py`
- Used by: `src/game/states/game_state.py`

### `src/game/systems/corruption_manager.py`
- Size: 165 lines
- About: CorruptionManager — tracks and exposes the player's corruption level (0.0–100.0).
- Class `CorruptionManager`: __init__, value, add, reduce, is_tainted, is_corrupted, is_void, corruption_level, vignette_alpha, update, reset, _on_entity_died ...
- Functions: _lerp_vignette_alpha
- Uses: `src/game/entities/player.py`
- Used by: `src/game/states/game_state.py`, `src/game/systems/relic_manager.py`, `src/game/systems/whisperer_system.py`, `src/game/ui/hud_overlay.py`, `tests/test_hud_overlay.py`, `tests/test_narrative_backbone.py`, `tests/test_narrative_streamline.py`

### `src/game/systems/custom_events.py`
- Size: 33 lines
- About: Custom game events for the Pixel-Runner narrative system.
- Class `Speaker`
- Class `RelicDropped`
- Class `FinalBossDefeated`
- Used by: `capture_game.py`, `src/game/states/game_state.py`, `src/game/systems/ending_manager.py`, `src/game/systems/relic_manager.py`, `src/game/systems/whisperer_system.py`, `src/game/ui/cinematic_narrative_overlay.py`, `tests/test_boss_defeat_pipeline.py`

### `src/game/systems/cutscene_manager.py`
- Size: 296 lines
- About: CutsceneManager — Decoupled cutscene and dialogue overlay manager.
- Class `CutsceneManager`: __init__, is_interacting, handle_advance_input, update, draw_dialogue_overlay
- Uses: `src/game/audio/voiceover_manager.py`, `src/game/entities/generic_npc.py`, `src/game/states/game_state.py`, `src/game/ui/animated_dialogue_renderer.py`
- Used by: `src/game/states/game_state.py`

### `src/game/systems/demon_time_system.py`
- Size: 959 lines
- About: Demon Time System & The EYE Companion.
- Class `VoidBallProjectile`: __init__, _load_frames, _create_fallback_surf, update, draw, explode
- Class `DemonEyeCompanion`: __init__, _load_animations, _create_fallback_avatar, summon, trigger_attack, dismiss, _find_best_target, update, _get_current_frame, draw
- Class `DemonTimeSystem`: __init__, _init_void_motes, _get_radial_vignette, _get_ambient_tint, unlock, activate, handle_input, update, get_enemy_time_scale, get_world_time_scale, get_player_time_scale, draw ...
- Functions: _safe_hp
- Used by: `src/game/states/game_state.py`, `tests/test_narrative_backbone.py`

### `src/game/systems/ending_manager.py`
- Size: 116 lines
- About: EndingManager — resolves the game's ending based on final corruption value
- Class `EndingManager`: __init__, resolve, _save_result
- Uses: `src/game/services/save_manager.py`, `src/game/states/ending_state.py`, `src/game/systems/custom_events.py`
- Used by: `src/game/states/game_state.py`

### `src/game/systems/environment_manager.py`
- Size: 1593 lines
- About: Environment Manager  -  Data-driven manager for game backgrounds, sky layers, ground,
- Class `ParallaxLayer`: __init__, update, draw
- Class `EnvironmentProp`: __init__, _transform_surface, _build_ground_shadow, _slice_single_surface, _resolve_spritesheet_grid, rebuild_frames, set_scale, is_destructible_trap, is_hazard_active, is_telegraph_active, get_world_hitbox, trigger_proximity_detonation ...
- Class `EnvironmentManager`: __init__, _init_empty_layer_stacks, add_layer, delete_layer, set_layer_texture, clear_layer_texture, toggle_sky, _load_default_sky, _load_defaults, load_config, _compute_rift_alpha, _ensure_rift_cache ...
- Used by: `level_editor.py`, `src/game/states/game_state.py`, `src/game/systems/world_manager.py`, `tests/test_environment_and_ldtk.py`, `tests/test_hazard_props.py`, `tests/test_level_editor_ground_and_prop_fixes.py`, `tests/test_narrative_backbone.py`, `tests/test_prop_depth_and_integrity.py`, `tests/test_story_props_and_music_zones.py`, `tests/test_world_escalation_and_platforms.py`

### `src/game/systems/item_lore_system.py`
- Size: 124 lines
- About: Item Lore & Memory Flashback System for Pixel-Runner.
- Class `RelicData`
- Class `ItemLoreSystem`: __init__, get_instance, reload_relics_from_config, discover_relic, update, render_flashback_overlay
- Uses: `src/game/systems/storyline_config_manager.py`
- Used by: `src/game/states/game_state.py`, `tests/test_item_lore_system.py`

### `src/game/systems/notification_config_manager.py`
- Size: 255 lines
- About: Notification Config Manager for Pixel-Runner.
- Class `NotificationConfigManager`: __init__, get_instance, reset_instance, load_config, check_hot_reload, save_config, _save_to_disk, apply_preset
- Uses: `src/game/utils/atomic_save.py`
- Used by: `notification_editor.py`, `popup_controller.py`, `src/game/ui/side_notification.py`, `tests/test_all_plugins_cia_integrity.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_game_state_popup_triggers.py`, `tests/test_notification_editor.py`, `tests/test_popup_scene_manager.py`, `tests/test_tier5_adversarial_stress.py`

### `src/game/systems/popup_scene_manager.py`
- Size: 234 lines
- About: src/game/systems/popup_scene_manager.py
- Class `PopupSceneManager`: get_instance, reset_instance, __init__, load_config, check_reload, _rebuild_indices, get_all_popups, get_popup, get_popup_by_entity, get_popup_by_flag, get_popups_by_distance, update_popup ...
- Uses: `src/game/utils/atomic_save.py`
- Used by: `popup_controller.py`, `src/game/states/game_state.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_game_state_popup_triggers.py`, `tests/test_m1_challenger_verification.py`, `tests/test_popup_adversarial_m2.py`, `tests/test_popup_controller.py`, `tests/test_popup_scene_manager.py`, `tests/test_tier5_adversarial_stress.py`, `tests/test_world_escalation_and_platforms.py`

### `src/game/systems/relic_manager.py`
- Size: 166 lines
- About: RelicManager  -  tracks collected relics, handles drop delays, applies corruption
- Class `RelicManager`: __init__, _on_relic_dropped, update, _collect_relic, set_final_boss_pending, _emit_final_boss_defeated, is_collected, collected_ids, get_lore_text
- Uses: `src/game/states/relic_reveal_state.py`, `src/game/systems/corruption_manager.py`, `src/game/systems/custom_events.py`
- Used by: `src/game/states/game_state.py`, `src/game/ui/hud_overlay.py`, `tests/test_hud_overlay.py`

### `src/game/systems/shadow_registry.py`
- Size: 202 lines
- About: Shadow Registry System.
- Class `ShadowProfile`: from_dict, to_dict
- Class `ShadowRegistry`: normalize_key, resolve_entity_key, _check_reload, get_profile, save_profile, get_all_profiles
- Uses: `fcntl.py`, `src/game/utils/atomic_save.py`
- Used by: `shadow_editor.py`, `src/game/systems/shadow_renderer.py`, `tests/test_all_plugins_cia_integrity.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_shadow_registry.py`

### `src/game/systems/shadow_renderer.py`
- Size: 188 lines
- About: Shadow Renderer System.
- Class `ShadowRenderer`: get_silhouette_shadow, render_entity_shadow
- Uses: `src/game/systems/shadow_registry.py`
- Used by: `shadow_editor.py`, `src/game/states/game_state.py`, `tests/test_shadow_registry.py`

### `src/game/systems/storyline_config_manager.py`
- Size: 117 lines
- About: Storyline Config Manager for Pixel-Runner.
- Class `StorylineConfigManager`: __init__, get_instance, load_config, check_hot_reload, save_config, get_relics, get_corruption_config, get_boss_hierarchy, get_whisperers, _create_default_config
- Uses: `src/game/utils/atomic_save.py`
- Used by: `src/game/states/game_state.py`, `src/game/systems/item_lore_system.py`, `storyline_editor.py`, `tests/test_all_plugins_cia_integrity.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_storyline_config_manager.py`

### `src/game/systems/the_eye_manager.py`
- Size: 1748 lines
- About: the_eye_manager.py — Perception Data Engine & Unity-Style Story Tree Model for Pixel-Runner.
- Class `GameEventItem`: __init__, to_dict
- Class `SpeechItem`: __init__, to_dict
- Class `TreeItem`: __init__, add_child, has_children
- Class `StoryNode`: __init__, to_dict
- Class `TheEyePerceptionManager`: __init__, get_instance, reset_instance, load_all, _load_json_files, _construct_story_trail, _add_node, _extract_all_speech_items, _extract_game_events, get_events, get_event_by_id, get_event_for_node ...
- Uses: `src/game/utils/atomic_save.py`
- Used by: `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_plugin_commit_integrity.py`, `tests/test_prop_depth_and_integrity.py`, `tests/test_the_eye.py`, `the_eye.py`

### `src/game/systems/wave_manager.py`
- Size: 66 lines
- About: WaveManager — Data-driven enemy wave spawner and minion zone manager.
- Class `WaveManager`: __init__, load_level_config, get_active_spawn_zones, get_spawn_zone
- Used by: `src/game/states/game_state.py`, `tests/test_wave_manager.py`

### `src/game/systems/whisperer_system.py`
- Size: 223 lines
- About: WhispererSystem  -  Reactive bark dialogue for Andras and Moon Knight.
- Class `WhispererSystem`: __init__, _get_current_threshold, _on_entity_died, _on_damage_received, _on_relic_dropped, update, notify_boss_spawn, _request_watsonx_bark, _try_bark, _pick_speaker, _pick_bark, _fire
- Uses: `src/game/entities/player.py`, `src/game/services/watsonx_dialogue_client.py`, `src/game/systems/corruption_manager.py`, `src/game/systems/custom_events.py`, `src/game/ui/cinematic_narrative_overlay.py`
- Used by: `src/game/states/game_state.py`, `tests/test_game_state_popup_triggers.py`, `tests/test_m1_challenger_verification.py`, `tests/test_narrative_streamline.py`, `tests/test_story_props_and_music_zones.py`

### `src/game/systems/world_manager.py`
- Size: 86 lines
- About: WorldManager — Unified system managing background environment, parallax scrolling,
- Class `WorldManager`: __init__, ground_y, props, sky, load_level_config, register_event_handler, get_ground_y_at, update, _handle_ambient_lore, draw
- Uses: `src/game/systems/environment_manager.py`
- Used by: `src/game/states/game_state.py`, `tests/test_world_manager.py`

### `src/game/ui/__init__.py`
- Size: 15 lines
- About: UI components for the game.
- Uses: `src/game/ui/cinematic_narrative_overlay.py`, `src/game/ui/objective_display.py`, `src/game/ui/player_ui.py`, `src/game/ui/side_notification.py`, `src/game/ui/tutorial_overlay.py`
- Used by: `src/game/states/game_state.py`

### `src/game/ui/animated_dialogue_renderer.py`
- Size: 260 lines
- About: Animated Dialogue Renderer System
- Class `AnimatedDialogueRenderer`: __init__, set_text, reset, skip_to_end, is_complete, current_char_count, update, wrap_text, render
- Used by: `src/game/states/relic_reveal_state.py`, `src/game/states/story_state.py`, `src/game/systems/cutscene_manager.py`, `src/game/ui/objective_display.py`, `tests/test_animated_dialogue_renderer.py`

### `src/game/ui/cinematic_narrative_overlay.py`
- Size: 619 lines
- Class `CinematicNarrativeOverlay`: __init__, _rebuild_vignette, activate, show_bark, deactivate, handle_event, _select_option, update, draw
- Functions: _natural_sort_key
- Uses: `src/game/systems/custom_events.py`
- Used by: `render_overlay_test.py`, `src/game/states/game_state.py`, `src/game/systems/whisperer_system.py`, `src/game/ui/__init__.py`, `tests/test_cinematic_narrative_overlay.py`, `tests/test_monster_avatar_presentation.py`, `tests/test_narrative_backbone.py`

### `src/game/ui/hud_overlay.py`
- Size: 389 lines
- About: HUDOverlay — Unified manager for heads-up display overlays, player UI, boss health bars,
- Class `HUDOverlay`: __init__, set_relic_config, trigger_relic_showcase, trigger_heal_showcase, update, _get_relic_icon, _draw_theme_wind_and_sparkles, draw_world_ui, draw_boss_health_bar, _get_display_slots, draw_relic_strip, draw_screen_overlays
- Uses: `src/game/entities/boss_manager.py`, `src/game/systems/corruption_manager.py`, `src/game/systems/relic_manager.py`, `src/game/ui/objective_display.py`, `src/game/ui/player_ui.py`, `src/game/ui/side_notification.py`, `src/game/ui/tutorial_overlay.py`
- Used by: `src/game/states/game_state.py`, `tests/test_hud_overlay.py`

### `src/game/ui/objective_display.py`
- Size: 242 lines
- About: Objective & Atmospheric Dialogue Overlay System
- Class `FXState`
- Class `ObjectiveDisplay`: __init__, _load_effects, show, update, handle_event, draw
- Uses: `src/game/ui/animated_dialogue_renderer.py`
- Used by: `src/game/ui/__init__.py`, `src/game/ui/hud_overlay.py`, `tests/test_atmospheric_dialogue_overlay.py`, `tests/test_game_state_popup_triggers.py`

### `src/game/ui/player_ui.py`
- Size: 509 lines
- Class `PlayerUI`: __init__, load_icon, _make_clock_icon, _make_flag_icon, _render_shadowed_text, start_timer, get_elapsed_time, format_time, current_soul_total, add_souls, update, _crop_to_circle ...
- Uses: `src/game/ui/power_icons_manager.py`
- Used by: `src/game/ui/__init__.py`, `src/game/ui/hud_overlay.py`, `tests/test_hud_overlay.py`, `tests/test_narrative_streamline.py`

### `src/game/ui/power_icons_manager.py`
- Size: 466 lines
- Class `PowerIconsManager`: __init__, _load_glow_frames, trigger, trigger_power_effect, _init_fonts, load_config, get_default_config, _preload_assets, _create_placeholder_icon, draw_frame, get_keybind_badge_label, format_binding_label ...
- Uses: `src/game/controls_manager.py`
- Used by: `src/game/entities/player.py`, `src/game/ui/player_ui.py`

### `src/game/ui/side_notification.py`
- Size: 536 lines
- About: SideNotification — Non-blocking, right-side pop-up notification tab.
- Class `NotificationState`
- Class `_NotificationItem`: __init__
- Class `SideNotification`: __init__, is_active, clear, _apply_config, _compute_scaling, show, _start_item, _load_icon_surface, _wrap_text, _build_tab_surface, update, draw
- Uses: `src/game/systems/notification_config_manager.py`
- Used by: `notification_editor.py`, `popup_controller.py`, `src/game/ui/__init__.py`, `src/game/ui/hud_overlay.py`, `tests/test_game_state_popup_triggers.py`, `tests/test_narrative_polish.py`, `tests/test_notification_editor.py`, `tests/test_popup_scene_manager.py`, `tests/test_side_notification.py`, `tests/test_tier5_adversarial_stress.py`, `the_eye.py`

### `src/game/ui/tutorial_overlay.py`
- Size: 502 lines
- About: Tutorial overlay system — teaches controls via in-game banners.
- Class `TutorialStep`
- Class `TutorialOverlay`: __init__, _load_scaled_frames, is_active, is_completed, start, handle_event, update, draw, _advance, _reset_anim, _wrap_text
- Used by: `src/game/ui/__init__.py`, `src/game/ui/hud_overlay.py`

### `src/game/utils/__init__.py`
- Size: 14 lines
- Uses: `src/game/utils/atomic_save.py`

### `src/game/utils/atomic_save.py`
- Size: 169 lines
- About: src/game/utils/atomic_save.py
- Functions: prune_backups, create_validated_backup, atomic_write_json, atomic_merge_json
- Used by: `blood_zombie_editor.py`, `boss_editor.py`, `cutscene_editor.py`, `level_editor.py`, `player_editor.py`, `power_icons_editor.py`, `src/game/audio/audio_lock.py`, `src/game/controls_manager.py`, `src/game/entities/hitbox_registry.py`, `src/game/systems/notification_config_manager.py`, `src/game/systems/popup_scene_manager.py`, `src/game/systems/shadow_registry.py`, `src/game/systems/storyline_config_manager.py`, `src/game/systems/the_eye_manager.py`, `src/game/utils/__init__.py`, `tests/test_all_plugins_cia_integrity.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_tier5_adversarial_stress.py`, `voiceover_editor.py`, `wave_editor.py`, `wizard_editor.py`

### `src/game/utils/sprite_sheet_analyzer.py`
- Size: 1018 lines
- About: Smart sprite source analysis — figure out *what* an image actually is before
- Class `Clip`: __len__
- Class `SheetLayout`: frame_count, is_animated, clip_names, find_clip, describe
- Class `SpriteSource`: animatable, clip_names, describe
- Class `AsepriteMeta`
- Functions: clear_cache, _stat_key, _dir_key, _natural_key, _tokens, _norm_stem, _is_image, _resolve, _load_surface, _png_size, _image_size, _select_clip, _grid_rects, _from_sidecar, _parse_texture_atlas, _parse_simple_grid, _mode, read_aseprite_meta, _find_aseprite_sibling, _from_aseprite

### `storyline_editor.py`
- Size: 366 lines
- About: storyline_editor.py — Storyline & Relic Plugin Editor for Pixel-Runner.
- Class `StorylineEditor`: __init__, get_selected_relic, trigger_preview_flashback, save_changes, update, handle_event, draw, draw_relics_tab, draw_corruption_tab, draw_bosses_tab, draw_flashback_preview
- Functions: make_font, main
- Uses: `src/game/effects/lightning_effect.py`, `src/game/systems/storyline_config_manager.py`

### `take_all_screenshots.py`
- Size: 220 lines
- About: Automated Forensic Screenshot Capture Script for Pixel Runner.
- Uses: `src/game/entities/player.py`, `src/game/entities/skeleton.py`, `src/game/states/game_state.py`, `src/game/states/main_menu_state.py`, `src/game/states/story_state.py`

### `take_screenshot.py`
- Size: 70 lines
- Class `ScreenshotState`: __init__, update
- Uses: `src/game/states/story_state.py`

### `take_ui_screenshot.py`
- Size: 78 lines
- Class `ScreenshotState`: __init__, update
- Uses: `src/game/states/game_state.py`

### `test_ai_director.py`
- Size: 67 lines
- Functions: run_server
- Uses: `src/game/services/ai_director_client.py`

### `test_kimi_direct.py`
- Size: 35 lines

### `tests/conftest.py`
- Size: 72 lines
- Functions: init_headless_pygame, reset_asset_manager_font_cache, reset_hitbox_registry_cache
- Uses: `src/game/entities/hitbox_registry.py`

### `tests/isolated_test_probe.py`
- Size: 72 lines
- Class `TestLevelEditor`: test_create_new_level_workflow
- Uses: `level_editor.py`

### `tests/test_ai_director_client.py`
- Size: 70 lines
- About: Client AI Director Integration Unit Test Suite.
- Functions: test_ai_director_client_default_directive, test_ai_director_client_toggle_disabled, test_ai_director_client_async_dispatch, test_ai_director_client_fetch_success_updates_directive, json_to_bytes
- Uses: `src/game/services/ai_director_client.py`

### `tests/test_all_plugins_cia_integrity.py`
- Size: 173 lines
- About: tests/test_all_plugins_cia_integrity.py
- Functions: test_atomic_write_and_backup_pruning, test_atomic_merge_preserves_external_keys, test_refuse_empty_file_backup, test_notification_config_manager_atomic_commit, test_storyline_config_manager_atomic_commit, test_hitbox_registry_atomic_save, test_shadow_registry_atomic_save, test_controls_manager_atomic_save, test_audio_lock_atomic_save
- Uses: `src/game/audio/audio_lock.py`, `src/game/controls_manager.py`, `src/game/entities/hitbox_registry.py`, `src/game/systems/notification_config_manager.py`, `src/game/systems/shadow_registry.py`, `src/game/systems/storyline_config_manager.py`, `src/game/utils/atomic_save.py`

### `tests/test_analyze_gameplay.py`
- Size: 99 lines
- About: Unit tests for the gameplay analysis engine (analyze_gameplay.py).
- Class `TestAnalyzeGameplay`: setUp, tearDown, write_mock_logs, test_empty_log, test_basic_analysis
- Uses: `analyze_gameplay.py`

### `tests/test_animated_dialogue_renderer.py`
- Size: 72 lines
- About: Unit tests for AnimatedDialogueRenderer typewriter and letter scaling system.
- Functions: test_renderer_initialization, test_typewriter_progress_and_birth_times, test_skip_to_end, test_render_drawing, test_render_missing_or_zero_width_glyphs
- Uses: `src/game/ui/animated_dialogue_renderer.py`

### `tests/test_atmospheric_dialogue_overlay.py`
- Size: 60 lines
- About: Unit tests for ObjectiveDisplay atmospheric dialogue overlay effects and skip logic.
- Functions: setup_ui_theme, test_objective_display_theme_show, test_objective_display_skip_flow, test_objective_display_typewriter_update
- Uses: `src/game/ui/objective_display.py`

### `tests/test_audio_channels.py`
- Size: 88 lines
- About: Unit tests for the AudioManager's channel-level volume implementation.
- Functions: setup_pygame_mixer, test_channel_level_volume_play_sound, test_channel_level_volume_play_music

### `tests/test_audio_event_bus.py`
- Size: 34 lines
- Functions: test_audio_manager_event_bus_registration

### `tests/test_audio_lock.py`
- Size: 93 lines
- Functions: test_calculate_file_hash_missing, test_calculate_file_hash_success, test_calculate_config_hash, test_save_and_verify_integrity
- Uses: `src/game/audio/audio_lock.py`

### `tests/test_blood_zombie_behavior.py`
- Size: 106 lines
- About: Unit tests for BloodZombie AI behavior, attack triggering in close range,
- Functions: setup_module, test_blood_zombie_metadata_and_telemetry, test_blood_zombie_attacks_when_in_range, test_blood_zombie_shield_shatter_mechanic
- Uses: `src/game/ai/__init__.py`, `src/game/entities/bloo_zombie.py`

### `tests/test_blood_zombie_editor.py`
- Size: 196 lines
- About: test_blood_zombie_editor.py
- Class `TestBloodZombieEditorPlugin`: setUp, test_editor_app_initialization, test_slider_metaphors_and_technical_formulas, test_per_frame_pivot_offsets, test_stagnant_player_dummy_reaction, test_onion_skinning_ghost_frames, test_preset_application, test_mode_switching, test_timeline_scrubbing_and_playback, test_particle_emitter_burst, test_config_save_simulation, test_shadow_warrior_player_sprite_loading ...
- Uses: `blood_zombie_editor.py`

### `tests/test_boss_arena_expansion.py`
- Size: 85 lines
- Functions: test_boss_arena_expansion, test_boss_arena_deactivation
- Uses: `src/game/entities/player.py`, `src/game/states/game_state.py`

### `tests/test_boss_defeat_pipeline.py`
- Size: 174 lines
- Class `TestBossDefeatPipeline`: setUpClass, test_event_bus_reentrancy_no_deadlock, test_mini_boss_defeat_pipeline, test_player_fall_death_does_not_sys_exit, test_relic_reveal_interactive_dismiss_gamepad_and_keyboard
- Uses: `src/game/entities/green_monster.py`, `src/game/states/game_state.py`, `src/game/systems/custom_events.py`

### `tests/test_boss_editor_bat.py`
- Size: 217 lines
- About: Unit tests for Bat configuration, Enemy entity integration, and Boss Configuration Editor bat controls.
- Class `TestBatConfigAndIntegration`: setUp, test_config_client_local_file_map_includes_enemy_bat, test_enemy_bat_config_loading_and_scaling, test_bat_flight_impulse_and_glide_state_machine, test_bat_metadata_and_ascent_flapping, test_boss_editor_bat_schema_and_sliders, test_boss_editor_bat_scale_preview_calculation
- Uses: `boss_editor.py`, `src/game/editor/preview_scaler.py`, `src/game/entities/enemy.py`, `src/game/entities/hitbox_registry.py`, `src/game/services/config_client.py`

### `tests/test_boss_editor_green_monster.py`
- Size: 256 lines
- About: Unit tests for the Boss Configuration Editor's Green Monster integration (boss_editor.py).
- Class `TestBossEditorGreenMonster`: setUp, tearDown, test_green_monster_schema_and_sliders, test_green_monster_simulation_update, test_green_monster_presets, test_green_monster_save_constraints, test_green_monster_spidey_sense_categories_and_scrolling, test_green_monster_spidey_sense_simulation_dodging
- Uses: `boss_editor.py`

### `tests/test_boss_manager_boss_key.py`
- Size: 61 lines
- About: Unit tests for BossManager tagging spawned bosses with a stable boss_key.
- Class `MockPlayer`: __init__
- Functions: setup_pygame, test_spawn_boss_tags_wizard_with_boss_wizard_key, test_spawn_boss_tags_non_wizard_with_boss_skeleton_key, test_spawn_boss_resolves_blood_zombie
- Uses: `src/game/entities/bloo_zombie.py`, `src/game/entities/boss_manager.py`

### `tests/test_boss_music_sequence.py`
- Size: 113 lines
- Class `TestBossMusicSequence`: setUpClass, test_master_audio_config_contains_boss_music_sequence, test_game_state_boss_defeat_music_transition
- Uses: `src/game/audio/audio_lock.py`, `src/game/states/game_state.py`

### `tests/test_camera_system.py`
- Size: 89 lines
- Functions: test_camera_initialization, test_camera_bounds_and_transforms, test_camera_follow_deadzone, test_camera_shake_decay, test_camera_event_bus_auto_shake, test_camera_apply_surface

### `tests/test_cinematic_narrative_overlay.py`
- Size: 183 lines
- About: Unit Test Suite for CinematicNarrativeOverlay & Anti-Turtling Mechanics.
- Functions: setup_pygame, test_cinematic_narrative_overlay_initial_state, test_cinematic_narrative_overlay_activation, test_cinematic_narrative_overlay_typewriter_update, test_cinematic_narrative_overlay_keypress_choice_selection, test_player_guard_stun_mechanic, test_cinematic_narrative_overlay_space_and_return_advance, test_cinematic_narrative_overlay_slowed_animation_delay, test_player_spawn_ground_level_alignment, test_player_demonic_pact_revival_and_is_dead_setter
- Uses: `src/game/entities/player.py`, `src/game/states/game_state.py`, `src/game/ui/cinematic_narrative_overlay.py`

### `tests/test_combat_collision_logger.py`
- Size: 48 lines
- Class `TestCombatCollisionLogger`: setUp, test_log_skeleton_collision, test_log_zombie_collision, test_log_boss_collision, test_log_defend_collision
- Uses: `src/game/audio/combat_collision_logger.py`

### `tests/test_config_client_local_override.py`
- Size: 54 lines
- Functions: test_config_client_local_override
- Uses: `src/game/services/config_client.py`

### `tests/test_config_sync.py`
- Size: 111 lines
- About: Unit tests for atomic ConfigClient.save_and_sync, BloodZombie.apply_config,
- Functions: setup_module, test_config_client_save_and_sync, test_blood_zombie_apply_config, test_blood_zombie_realtime_hot_reload
- Uses: `src/game/entities/bloo_zombie.py`, `src/game/entities/hitbox_registry.py`, `src/game/services/__init__.py`, `src/game/services/config_client.py`

### `tests/test_config_sync_save.py`
- Size: 75 lines
- About: Unit test verifying ConfigClient priority for local file edits, cloud pushes, and equality sync.
- Functions: test_config_client_local_file_priority_and_push, test_config_client_equal_cloud_data_used, test_push_config_updates_cache_and_triggers_api
- Uses: `src/game/services/config_client.py`, `src/game/services/local_cache.py`

### `tests/test_dark_ronin.py`
- Size: 61 lines
- Functions: test_dark_ronin_initialization, test_dark_ronin_chase_and_attack_state, test_dark_ronin_dash_strike_trigger, test_dark_ronin_take_damage_and_death
- Uses: `src/game/entities/dark_ronin.py`

### `tests/test_difficulty_client.py`
- Size: 81 lines
- About: Unit tests for DifficultyClient's async fetch-and-poll behavior.
- Class `_FakeResponse`: __init__, read, __enter__, __exit__
- Functions: _wait_until_done, test_fetch_success_resolves_config, test_fetch_connection_error_resolves_none, test_fetch_unexpected_error_resolves_none_without_raising, test_is_done_false_before_completion
- Uses: `src/game/services/difficulty_client.py`

### `tests/test_difficulty_plugin.py`
- Size: 281 lines
- About: Unit tests for the Telemetry-based Difficulty Manager and Preview Scaler components.
- Class `TestDifficultyPlugin`: setUp, tearDown, test_rotated_log_grouping, test_parser_with_mock_events, test_difficulty_presets_and_clamping, test_preview_scaler_auto_fit, test_short_session_defeat, test_adjust_difficulty_level, test_playstyle_metrics_and_advisory, test_spidey_sense_dodge_and_counter, test_fireball_projectile_telemetry
- Uses: `src/game/boss/difficulty_manager.py`, `src/game/debug/gameplay_tracker.py`, `src/game/debug/telemetry_log_parser.py`, `src/game/editor/preview_scaler.py`, `src/game/entities/fire_wizard.py`

### `tests/test_difficulty_sync.py`
- Size: 62 lines
- About: Difficulty Synchronization Unit Test (ARCH-01).
- Functions: test_difficulty_manager_constants_parity, test_difficulty_manager_evaluate_sessions_parity
- Uses: `src/game/boss/difficulty_manager.py`

### `tests/test_editor_plugins_adversarial_m2.py`
- Size: 518 lines
- About: tests/test_editor_plugins_adversarial_m2.py
- Functions: _create_sample_level_data, test_adversarial_boss_editor_atomic_save_and_backup_cap, test_adversarial_level_editor_commit_atomic_merge_and_backups, test_adversarial_wave_editor_simulation_isolation_and_atomic_commit, test_adversarial_player_editor_external_keys_and_backup_rotation, test_adversarial_player_editor_exit_hook_audit
- Uses: `boss_editor.py`, `level_editor.py`, `player_editor.py`, `wave_editor.py`

### `tests/test_editor_plugins_roundtrip_integrity.py`
- Size: 744 lines
- About: tests/test_editor_plugins_roundtrip_integrity.py
- Class `TestEditorPluginsRoundtripIntegrity`: test_popup_scene_manager_roundtrip_and_key_preservation, test_level_editor_roundtrip_and_key_preservation, test_wave_editor_roundtrip_and_key_preservation, test_notification_editor_roundtrip_and_key_preservation, test_cutscene_editor_roundtrip_and_key_preservation, test_boss_editor_roundtrip_and_key_preservation, test_wizard_editor_roundtrip_and_key_preservation, test_blood_zombie_editor_roundtrip_and_key_preservation, test_the_eye_roundtrip_and_key_preservation, test_hitbox_registry_roundtrip_and_key_preservation, test_power_icons_editor_roundtrip_and_key_preservation, test_controls_manager_roundtrip_and_key_preservation ...
- Functions: headless_pygame_env, _assert_backups_clean_and_capped
- Uses: `blood_zombie_editor.py`, `boss_editor.py`, `cutscene_editor.py`, `level_editor.py`, `player_editor.py`, `power_icons_editor.py`, `src/game/controls_manager.py`, `src/game/entities/hitbox_registry.py`, `src/game/systems/notification_config_manager.py`, `src/game/systems/popup_scene_manager.py`, `src/game/systems/shadow_registry.py`, `src/game/systems/storyline_config_manager.py`, `src/game/systems/the_eye_manager.py`, `src/game/utils/atomic_save.py`, `voiceover_editor.py`, `wave_editor.py`, `wizard_editor.py`

### `tests/test_engine_presentation.py`
- Size: 67 lines
- About: Tests for PixelRunnerEngine cross-platform display presentation,
- Functions: init_pygame, test_pixel_runner_engine_initializes_with_1280x720_canvas, test_pixel_runner_engine_fullscreen_toggle, test_pixel_runner_engine_default_windowed_mode, test_player_ground_y_matches_level_ground
- Uses: `main.py`, `src/game/entities/player.py`

### `tests/test_entity_editor_sync.py`
- Size: 142 lines
- About: Unit tests for verifying system-wide consistency of entity editor dimensions,
- Class `TestEntityEditorConsistency`: setUpClass, test_entity_dimensions_json_contains_all_edited_entities, test_hitbox_registry_defaults_integral, test_level_1_boss_scales_match_registry, test_blood_zombie_config_client_scale_parity, test_player_entity_instantiation_uses_editor_margins, test_enemy_entity_instantiation_uses_editor_margins
- Uses: `src/game/entities/bloo_zombie.py`, `src/game/entities/enemy.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/green_monster.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`, `src/game/services/__init__.py`

### `tests/test_environment_and_ldtk.py`
- Size: 92 lines
- About: Tests for EnvironmentManager and LDtkImporter systems.
- Functions: setup_pygame, test_environment_manager_defaults, test_environment_manager_custom_config, test_ldtk_importer_conversion, test_get_ground_y_at_fallback_default
- Uses: `src/game/levels/ldtk_importer.py`, `src/game/systems/environment_manager.py`

### `tests/test_fire_wizard_apply_config.py`
- Size: 72 lines
- About: Unit tests for FireWizard.apply_config().
- Class `MockPlayer`: __init__
- Functions: setup_pygame, _make_wizard, test_apply_config_updates_specified_keys, test_apply_config_empty_dict_is_safe_noop, test_apply_config_does_not_touch_mana
- Uses: `src/game/entities/fire_wizard.py`

### `tests/test_game_state_popup_triggers.py`
- Size: 472 lines
- About: tests/test_game_state_popup_triggers.py
- Class `TestGameStatePopupTriggers`: test_gamestate_event_ids_exist_and_valid, test_prologue_awakening_content_not_fabricator, test_entity_trigger_distances_and_ids_match_level_1, test_default_level_pointer_references_existing_level, test_silenced_systems_remain_disabled, test_programmatic_gamestate_trigger_resolution_without_fallback, test_side_notification_headless_rendering_all_scenes
- Functions: headless_pygame_env, popup_manager
- Uses: `src/game/systems/notification_config_manager.py`, `src/game/systems/popup_scene_manager.py`, `src/game/systems/whisperer_system.py`, `src/game/ui/objective_display.py`, `src/game/ui/side_notification.py`

### `tests/test_gameplay_tracker.py`
- Size: 390 lines
- About: Unit tests for the GameplayTracker telemetry system.
- Class `TestGameplayTrackerConfig`: test_default_config, test_config_override, test_partial_config_override
- Class `TestGameplayTrackerSessionManagement`: setUp, tearDown, test_session_initialization, test_manifest_creation
- Class `TestGameplayTrackerEventLogging`: setUp, tearDown, test_log_event_string, test_log_event_enum, test_event_content, test_disabled_tracking
- Class `TestGameplayTrackerFrameSampling`: setUp, tearDown, test_sample_frame, test_frame_content, test_frame_entity_serialization
- Class `TestGameplayTrackerFileRotation`: setUp, tearDown, test_file_rotation
- Class `TestGameplayTrackerPixelSignatures`: setUp, tearDown, test_cache_pixel_signature, test_verify_visual_alignment
- Class `TestGameplayTrackerHeadlessMode`: setUp, tearDown, test_headless_initialization
- Uses: `src/game/debug/gameplay_tracker.py`

### `tests/test_gameplay_tracker_boss_key.py`
- Size: 64 lines
- About: Unit tests for GameplayTracker threading boss_key/player_side_swaps into
- Functions: setup_pygame, test_session_payload_includes_boss_key_and_side_swaps, test_session_payload_boss_key_defaults_to_none
- Uses: `src/game/debug/gameplay_tracker.py`, `src/game/services/__init__.py`

### `tests/test_generic_npc_death.py`
- Size: 44 lines
- Functions: test_generic_npc_death_trigger, test_generic_npc_auto_detect_death
- Uses: `src/game/entities/generic_npc.py`

### `tests/test_generic_npc_intro_sequence.py`
- Size: 87 lines
- Functions: test_generic_npc_intro_sequence_lifecycle
- Uses: `src/game/entities/generic_npc.py`, `src/game/states/game_state.py`

### `tests/test_green_monster_walk_teleport.py`
- Size: 53 lines
- Class `MockPlayer`: __init__
- Functions: setup_pygame, _make_green_monster, test_green_monster_apply_config, test_green_monster_gravity_and_grounding
- Uses: `src/game/entities/green_monster.py`

### `tests/test_hazard_props.py`
- Size: 87 lines
- Functions: test_environment_prop_hazard_collision_type, test_game_state_environmental_hazard_damage
- Uses: `src/game/entities/player.py`, `src/game/states/game_state.py`, `src/game/systems/environment_manager.py`

### `tests/test_hit_frame_state_reset.py`
- Size: 101 lines
- Functions: setup_pg, test_skeleton_hit_frame_resets_on_state_change, test_fire_wizard_hit_frame_resets_on_state_change, test_blood_zombie_hit_frame_resets_on_state_change, test_player_hit_frame_resets_on_state_change
- Uses: `src/game/entities/bloo_zombie.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/green_monster.py`, `src/game/entities/player.py`, `src/game/entities/skeleton.py`

### `tests/test_hud_overlay.py`
- Size: 125 lines
- Functions: test_hud_overlay_initialization, test_hud_overlay_update_and_draw, test_player_ui_layout_bounds, test_top_right_relic_strip_shows_eye_and_ruby_elixir_low_hp_hint
- Uses: `src/game/systems/corruption_manager.py`, `src/game/systems/relic_manager.py`, `src/game/ui/hud_overlay.py`, `src/game/ui/player_ui.py`

### `tests/test_item_lore_system.py`
- Size: 47 lines
- About: Unit tests for ItemLoreSystem and memory flashback mechanics.
- Functions: test_item_lore_system_initialization, test_relic_discovery_triggers_flashback, test_flashback_timer_decay
- Uses: `src/game/systems/item_lore_system.py`

### `tests/test_joystick_hotplug.py`
- Size: 96 lines
- About: tests/test_joystick_hotplug.py
- Functions: reset_controls_manager, test_get_active_joystick_when_no_joystick, test_get_active_joystick_auto_detect, test_get_active_joystick_invalidation_on_error, test_handle_event_joydeviceadded_and_removed, test_player_delegates_joystick_to_controls_manager
- Uses: `src/game/controls_manager.py`, `src/game/entities/player.py`

### `tests/test_level_editor.py`
- Size: 589 lines
- Class `TestLevelEditor`: setUp, test_modal_dialog_layout_calculations, test_modal_dialog_event_keydown, test_modal_dialog_event_mousedown_choices, test_app_del_nameerror_fix, test_set_next_index_mapping_fix, test_create_new_level_workflow, test_stage_5_visual_canvas, test_background_picker_modal, test_minimap_scrubbing, test_spritesheet_slicer_modal, test_prop_placement_duplication_and_deletion ...
- Class `TestTextInputAndTextArea`: setUpClass, test_text_input_shortcuts_and_clipboard, test_text_area_multiline_shortcuts_and_navigation
- Class `TestEventIdAndDistanceRobustness`: setUpClass, test_next_id_with_mixed_string_and_integer_ids, test_next_id_empty_pending, test_next_id_only_string_ids, test_event_dist_key_robustness, test_read_s3_with_mixed_ids_in_pending, test_simulation_target_event_id_arg_parsing, test_write_simulation_report_utf8_encoding
- Uses: `level_editor.py`, `src/game/debug/simulation_runner.py`

### `tests/test_level_editor_ground_and_prop_fixes.py`
- Size: 282 lines
- Functions: test_prop_default_collision_deco, test_prop_explicit_solid_is_ground, test_get_ground_y_at_layer_isolation, test_get_ground_y_at_current_y_ceiling_isolation, test_level_editor_slicer_creates_deco_prop, test_level_editor_level_manager_modal_event_delegation, test_environment_prop_animated_frame_discovery_and_loop, test_environment_manager_updates_animated_props, test_spritesheet_grid_prop_animates_all_40_frames_and_scales, test_level_1_large_skull_prop_is_animated, test_hell_skull_trap_window_and_banish_dissolve
- Uses: `level_editor.py`, `src/game/systems/environment_manager.py`

### `tests/test_level_sync.py`
- Size: 110 lines
- Class `TestLevelSync`: setUp, tearDown, test_sync_with_level_config
- Uses: `src/game/entities/hitbox_registry.py`

### `tests/test_lightning_effect.py`
- Size: 48 lines
- About: Unit tests for LightningEffect module.
- Functions: test_lightning_effect_initialization, test_lightning_effect_trigger_and_decay, test_lightning_effect_render
- Uses: `src/game/effects/lightning_effect.py`

### `tests/test_m1_challenger_verification.py`
- Size: 287 lines
- About: tests/test_m1_challenger_verification.py
- Functions: reset_popup_mgr, test_m1_required_gamestate_scene_ids_exist_and_conform, test_m1_all_13_scenes_conformance, test_m1_prologue_awakening_narrative_integrity, test_m1_muting_and_unmuting_each_scene, test_m1_entity_lookups, test_m1_flag_lookups, test_m1_edge_case_distances, test_m1_default_level_pointer_integrity, test_m1_level_1_entity_10_alignment, test_m1_silenced_systems_invariants
- Uses: `src/game/systems/popup_scene_manager.py`, `src/game/systems/whisperer_system.py`

### `tests/test_master_audio_config.py`
- Size: 85 lines
- Class `TestMasterAudioConfig`: setUp, test_master_audio_config_integrity, test_all_master_audio_assets_exist, test_audio_manager_master_config_loading, test_player_audio_config_roll_mapping, test_channel_zero_music_isolation, test_sound_metadata_compatibility
- Uses: `src/game/audio/audio_lock.py`

### `tests/test_monster_avatar_presentation.py`
- Size: 211 lines
- About: Automated Test Suite for Monster and Boss Sprite Presentation in Narrative Overlay.
- Functions: init_headless_display, test_monster_speaker_frame_loading_and_bounds, test_monster_sprite_rendering_position_and_pixels, test_avatar_animation_frame_cycling, test_atmospheric_scrim_alpha_transparency, test_boss_encounter_manager_forwards_speaker_and_sprite
- Uses: `src/game/systems/boss_encounter_manager.py`, `src/game/ui/cinematic_narrative_overlay.py`

### `tests/test_narrative_backbone.py`
- Size: 478 lines
- About: Unit Test Suite for Narrative Backbone: Story, Dialogue, Book Ritual, and Demon Time.
- Functions: init_pygame, test_skeleton_kills_give_zero_corruption, test_blood_zombie_relic_drops_canonical, test_demon_time_system_unlock_and_activation, test_companion_lifecycle_and_disappearance, test_demon_time_qte_void_strike, test_void_ball_projectile_hits_boss, test_book_opening_ritual_in_overlay, test_magic_book_encounter_overlay_dispatch, test_book_ritual_to_andras_chain_does_not_get_stuck, test_book_ritual_uses_single_book_interface_asset, test_demon_time_dedicated_activation_and_no_attack_conflict, test_companion_autonomous_hunting_and_blasting, test_demon_time_world_time_scale_and_purge_tracking, test_parallax_and_props_strict_synchronization_under_demon_time, test_animated_prop_respects_delta_time_slowdown
- Uses: `src/game/states/game_state.py`, `src/game/systems/corruption_manager.py`, `src/game/systems/demon_time_system.py`, `src/game/systems/environment_manager.py`, `src/game/ui/cinematic_narrative_overlay.py`

### `tests/test_narrative_polish.py`
- Size: 95 lines
- About: Unit tests for narrative polish:
- Functions: test_magic_book_dimensions_and_level_scale, test_no_purple_placeholders, test_side_notification_hold_time, test_blood_zombie_taunt_callback, test_level_1_wizard_and_ronin_sprite_paths
- Uses: `src/game/entities/bloo_zombie.py`, `src/game/entities/generic_npc.py`, `src/game/ui/side_notification.py`

### `tests/test_narrative_streamline.py`
- Size: 146 lines
- Class `TestNarrativeStreamline`: setUpClass, test_hud_streamlined_to_four_core_bars, test_corruption_bar_tier_rendering, test_whisperer_system_cooldown_and_priority_milestones, test_npc_corruption_mirror_dialogue
- Uses: `src/game/entities/generic_npc.py`, `src/game/systems/corruption_manager.py`, `src/game/systems/whisperer_system.py`, `src/game/ui/player_ui.py`

### `tests/test_notification_editor.py`
- Size: 179 lines
- About: Unit and integration tests for Notification Plugin Editor and Config Manager.
- Functions: clean_config_manager_singleton, test_notification_config_manager_defaults, test_notification_config_manager_backup_and_save, test_notification_config_theme_presets, test_side_notification_hot_reload_and_geometry, test_side_notification_word_scaling_with_custom_factors, test_notification_editor_app_smoke
- Uses: `notification_editor.py`, `src/game/systems/notification_config_manager.py`, `src/game/ui/side_notification.py`

### `tests/test_perception_and_utility_ai.py`
- Size: 95 lines
- About: Unit tests for Sensory Perception System, Squad Token Manager, and Utility Combat Engine.
- Functions: test_perception_vision_cone_and_hearing, test_squad_token_manager, test_utility_combat_engine_whiff_punishment_and_spacing
- Uses: `src/game/ai/perception_system.py`, `src/game/ai/squad_token_manager.py`, `src/game/ai/utility_combat_engine.py`

### `tests/test_physics_timestep.py`
- Size: 41 lines
- About: Physics time-step regression test (PERF-01).
- Functions: simulate_gravity_fall, test_gravity_frame_rate_independence
- Uses: `src/game/entities/player.py`

### `tests/test_player_damage.py`
- Size: 55 lines
- About: Unit test for GAME-01 defend state damage reduction math.
- Functions: test_player_defend_damage_reduction_small_attacks, test_player_defend_damage_reduction_large_attacks, test_player_undefended_damage
- Uses: `src/game/entities/player.py`

### `tests/test_player_editor.py`
- Size: 224 lines
- About: Unit tests for the Player Animation Configurator & Hitbox Tuner (player_editor.py).
- Class `TestPlayerEditor`: setUp, tearDown, test_default_config_loading, test_save_and_backup_transaction, test_rollback, test_reset_defaults, test_attack_config_modification_and_saving, test_speed_curve_modification_and_isolation, test_enhanced_attack_resolution
- Uses: `player_editor.py`

### `tests/test_player_moves.py`
- Size: 321 lines
- Class `TestPlayerMoves`: setUp, test_roll_trigger, test_dash_trigger, test_special_attack_trigger, test_transform_enhanced_flow, test_movement_displacement, test_attack_zeroes_direction, test_no_drift_during_attack, test_attack_sway_on_hit_frames, test_ground_attack_requires_grounded, test_ground_attack_succeeds_on_ground, test_hurt_exit_grants_invincibility ...
- Functions: _ensure_pygame_init, _make_mock_audio_manager
- Uses: `src/game/entities/player.py`

### `tests/test_playing_state.py`
- Size: 52 lines
- Functions: test_playing_state_lifecycle, test_game_state_is_playing_state_subclass
- Uses: `src/game/states/game_state.py`, `src/game/states/playing_state.py`

### `tests/test_plugin_commit_integrity.py`
- Size: 462 lines
- About: tests/test_plugin_commit_integrity.py
- Functions: _create_sample_level_data, test_the_eye_save_preserves_external_level_modifications, test_level_editor_commit_preserves_wave_editor_spawn_zones, test_wave_editor_commit_preserves_world_events_and_props, test_atomic_save_never_creates_empty_backups_and_prunes, test_rollback_isolation_does_not_clobber_disk, test_consecutive_multi_plugin_interleaved_saves, test_the_eye_close_and_reopen_persists_all_node_categories
- Uses: `level_editor.py`, `src/game/systems/the_eye_manager.py`, `wave_editor.py`

### `tests/test_popup_adversarial_m2.py`
- Size: 371 lines
- About: Adversarial Verification Suite for Milestone 2:
- Functions: setup_pg, test_safe_float_robustness, test_scene_entries_distance_adversarial_sorting, test_popup_controller_timeline_formatting_with_null_and_adversarial_distances, test_entity_catalog_invalid_ids, test_popup_controller_entity_inspector_rendering_invalid_ids, test_popup_scene_manager_distance_queries_adversarial, test_popup_scene_manager_save_config_preserves_unowned_keys
- Uses: `popup_controller.py`, `src/game/systems/popup_scene_manager.py`

### `tests/test_popup_controller.py`
- Size: 501 lines
- About: Unit tests for popup_controller.py GUI plugin.
- Functions: setup_pg, test_popup_controller_init, test_popup_controller_selection_and_editing, test_popup_controller_theme_switching, test_popup_controller_mute_toggle, test_popup_controller_filtering, test_popup_controller_entity_catalog_and_linking, test_popup_controller_add_and_delete_popup, test_popup_controller_dynamic_layout_and_resizing, test_popup_controller_scrolling, test_popup_controller_header_button_clicks_and_hitbox_parity, test_popup_controller_add_modal_interactive_clicks, test_popup_controller_duration_and_field_persistence, test_popup_controller_select_scene_commits_active_buffers, test_icon_catalog_scanning_and_filtering, test_popup_controller_quick_preset_selection, test_popup_controller_icon_modal_interaction_and_apply, test_popup_controller_add_modal_custom_icon_and_persistence
- Uses: `popup_controller.py`, `src/game/systems/popup_scene_manager.py`

### `tests/test_popup_scene_manager.py`
- Size: 168 lines
- About: Unit tests for PopupSceneManager and theme-enabled SideNotification.
- Functions: setup_pg, test_popup_scene_manager_load_and_lookup, test_popup_scene_manager_toggle_and_update, test_popup_scene_manager_set_all_scenes, test_popup_scene_manager_atomic_save, test_side_notification_per_theme_rendering, test_popup_scene_manager_add_and_delete
- Uses: `src/game/systems/notification_config_manager.py`, `src/game/systems/popup_scene_manager.py`, `src/game/ui/side_notification.py`

### `tests/test_pre_level1_menus.py`
- Size: 129 lines
- About: Smoke tests for pre-Level 1 flow: Splash -> MainMenu -> Settings/Controls -> StoryState.
- Functions: _mock_manager, test_splash_state_skip_and_render, test_main_menu_buttons_navigation_and_submenus, test_story_state_video_and_fallback_chapters
- Uses: `src/game/states/controls_state.py`, `src/game/states/main_menu_state.py`, `src/game/states/settings_state.py`, `src/game/states/splash_state.py`, `src/game/states/story_state.py`

### `tests/test_prop_depth_and_integrity.py`
- Size: 224 lines
- About: Tests for Foreground Prop Depth Rendering, Deletion Persistence, and CIA Triad Security Hardening.
- Functions: test_prop_is_in_front_layer_depth, test_prop_is_in_front_explicit_override, test_prop_serialization_preserves_in_front, test_environment_draw_foreground_pass_split, test_the_eye_save_perception_does_not_resurrect_deleted_entities, test_atomic_file_write_creates_backup, test_cia_confidentiality_no_tracked_tokens
- Uses: `src/game/systems/environment_manager.py`, `src/game/systems/the_eye_manager.py`

### `tests/test_save_continue.py`
- Size: 84 lines
- About: Tests for SaveManager death auto-save and MainMenu CONTINUE restoration.
- Functions: test_save_slot_roundtrip_v2, test_auto_save_on_death_restores_full_health
- Uses: `src/game/services/save_manager.py`

### `tests/test_shadow_registry.py`
- Size: 100 lines
- Functions: init_pygame, test_shadow_profile_defaults, test_shadow_profile_serialization, test_shadow_registry_get_profile, test_shadow_renderer_silhouette_generation, test_shadow_renderer_render_entity_shadow
- Uses: `src/game/systems/shadow_registry.py`, `src/game/systems/shadow_renderer.py`

### `tests/test_side_notification.py`
- Size: 102 lines
- About: Unit tests for SideNotification right-side pop-up notification system.
- Functions: test_side_notification_initialization, test_side_notification_resolution_scaling, test_side_notification_animation_lifecycle, test_side_notification_queue, test_side_notification_dynamic_resize
- Uses: `src/game/ui/side_notification.py`

### `tests/test_skeleton_knockback.py`
- Size: 67 lines
- About: Unit tests for Skeleton damage/knockback implementation.
- Class `MockPlayer`: __init__
- Functions: setup_pygame, test_skeleton_hurt_animation_speed, test_skeleton_knockback_application, test_skeleton_knockback_horizontal_fallback_lift
- Uses: `src/game/entities/skeleton.py`

### `tests/test_skeleton_teleport_defense.py`
- Size: 335 lines
- Class `MockPlayer`: __init__
- Functions: init_pygame, test_bone_dust_effect_lifecycle, test_skeleton_config_and_bone_dust_frames, test_skeleton_detect_incoming_danger_and_reaction_timer, test_skeleton_teleport_defense_vfx_and_relocation, test_skeleton_iframe_during_teleport, test_minion_teleport_retreat, test_boss_editor_schemas_and_presets, test_boss_editor_simulation_bone_dust_dodge, test_skeleton_combo_chaining_in_melee_reach, test_skeleton_teleport_never_lands_on_same_spot, test_skeleton_multiple_teleports_after_cooldown, test_skeleton_is_invincible_property, test_skeleton_detect_and_dodge_all_attack_types_at_distance, test_skeleton_omni_directional_power_attack_detection
- Uses: `boss_editor.py`, `src/game/ai/squad_coordinator.py`, `src/game/ai/squad_token_manager.py`, `src/game/entities/skeleton.py`

### `tests/test_sound_bender_and_catalog.py`
- Size: 131 lines
- About: Automated tests for the Guardian Runner Audio Emotion Catalog, Scene Mood Recipes,
- Functions: test_emotion_catalog_structure_and_coverage, test_sound_bender_dsp_presets_and_layering, test_audio_mixer_editor_has_emotion_and_bake_endpoints
- Uses: `audio_mixer_editor.py`, `src/game/audio/sound_bender.py`, `tools/build_audio_emotion_catalog.py`

### `tests/test_spritesheet.py`
- Size: 69 lines
- Class `TestSpriteSheet`: setUp, tearDown, test_asset_manager_slice_spritesheet, test_asset_manager_auto_strip_detection, test_split_spritesheet_utility
- Uses: `split_spritesheet.py`

### `tests/test_story_props_and_music_zones.py`
- Size: 225 lines
- About: Verification tests for the "Cycle of Vessels" Storyline Overhaul,
- Functions: test_storyline_and_popups_have_no_placeholders, test_four_story_zones_props_and_events_coverage, test_environment_prop_story_triggers_and_aura_draw, test_dark_ronin_boss_spawning_and_encounter_compatibility, test_story_state_chapters_and_relic_reveal_state, test_master_audio_config_lock_and_zone_tracks
- Uses: `src/game/audio/audio_lock.py`, `src/game/entities/boss_manager.py`, `src/game/entities/dark_ronin.py`, `src/game/states/relic_reveal_state.py`, `src/game/states/story_state.py`, `src/game/systems/environment_manager.py`, `src/game/systems/whisperer_system.py`

### `tests/test_storyline_config_manager.py`
- Size: 44 lines
- About: Unit tests for StorylineConfigManager data-driven plugin architecture.
- Functions: test_storyline_config_manager_load, test_relics_config_content, test_corruption_config_values, test_boss_hierarchy_config
- Uses: `src/game/systems/storyline_config_manager.py`

### `tests/test_telemetry_boss_integration.py`
- Size: 88 lines
- About: Unit test verifying boss telemetry tracking and log parsing integration.
- Class `TestTelemetryBossIntegration`: setUp, tearDown, test_parse_session_with_active_boss_data
- Uses: `src/game/boss/difficulty_manager.py`, `src/game/debug/gameplay_tracker.py`, `src/game/debug/telemetry_log_parser.py`

### `tests/test_telemetry_opt_out.py`
- Size: 28 lines
- About: Unit test for SEC-04 telemetry opt-out logic.
- Functions: test_telemetry_is_disabled_when_env_var_set, test_telemetry_is_disabled_when_setting_false, test_telemetry_is_enabled_default
- Uses: `src/game/services/telemetry_client.py`

### `tests/test_the_eye.py`
- Size: 452 lines
- About: Unit and integration tests for 'The Eye' Story Resource Tree & Dialogue Controller plugin.
- Functions: isolated_eye_manager, test_the_eye_loads_chronological_journey, test_the_eye_unity_timeline_and_entity_trees, test_the_eye_flatten_tree_and_taunt_filter, test_the_eye_speech_item_crud_and_is_taunt_toggle, test_the_eye_save_and_backup_persistence, test_the_eye_3d_tree_model_and_projection, test_the_eye_gui_smoke_app, test_the_eye_world_events_save_and_trigger_scheduling, test_the_eye_live_observer_bridge_sync, test_the_eye_button_click_animation_and_save_toast, test_the_eye_event_category_and_duration_controls, test_the_eye_test_popup_trigger
- Uses: `src/game/systems/the_eye_manager.py`, `the_eye.py`

### `tests/test_tier5_adversarial_stress.py`
- Size: 420 lines
- About: tests/test_tier5_adversarial_stress.py
- Class `TestPopupTriggersAdversarialStress`: test_corrupted_json_file_injection, test_corrupted_scenes_array_types, test_missing_fields_in_scene_definitions, test_boundary_distance_queries, test_entity_id_stress_lookups, test_side_notification_rapid_lifecycle_stress
- Class `TestAtomicSaveAdversarialStress`: test_crash_simulation_during_write, test_atomic_write_missing_deep_directories, test_refuse_backup_of_empty_or_corrupt_files, test_multi_threaded_concurrent_writes, test_multi_threaded_concurrent_atomic_merge
- Functions: headless_pygame_env
- Uses: `src/game/systems/notification_config_manager.py`, `src/game/systems/popup_scene_manager.py`, `src/game/ui/side_notification.py`, `src/game/utils/atomic_save.py`

### `tests/test_transformation_cutscene_audio.py`
- Size: 108 lines
- Functions: init_pygame, test_transformation_cutscene_timeline_audio_triggers, test_transformation_cutscene_global_audio_timeline
- Uses: `src/game/states/transformation_cutscene.py`

### `tests/test_vfx_manager_and_gatekeeper.py`
- Size: 75 lines
- Functions: test_vfx_manager_spawn_impact, test_gatekeeper_enraged_phase
- Uses: `src/game/effects/vfx_manager.py`, `src/game/entities/green_monster.py`, `src/game/entities/player.py`, `src/game/entities/skeleton.py`

### `tests/test_voice_manifest.py`
- Size: 72 lines
- About: Unit tests for tools/voice_manifest.json validation and hash utilities.
- Class `TestVoiceManifest`: test_manifest_file_exists, test_manifest_schema_structure, test_voice_profiles, test_lines_reference_valid_voices

### `tests/test_voiceover_manager.py`
- Size: 98 lines
- About: Unit tests for VoiceoverManager runtime playback system.
- Class `TestVoiceoverManager`: setUpClass, setUp, tearDown, test_load_manifest_success, test_load_manifest_missing_file, test_has_line_returns_false_for_missing_wav, test_play_line_missing_file_fallback, test_play_line_unknown_id
- Uses: `src/game/audio/voiceover_manager.py`

### `tests/test_wave_editor_behaviour_mapper.py`
- Size: 85 lines
- Class `TestBehaviourMapperSkipAndSplit`: setUp, tearDown, test_btags_contains_skip, test_behaviour_mapper_load_and_skip_tag, test_skeleton_ignores_skip_tag, test_auto_split_spritesheet
- Uses: `src/game/entities/skeleton.py`, `wave_editor.py`

### `tests/test_wave_manager.py`
- Size: 50 lines
- Functions: test_wave_manager_initialization, test_wave_manager_load_level_config, test_wave_manager_active_zones_filtering
- Uses: `src/game/systems/wave_manager.py`

### `tests/test_wiring.py`
- Size: 446 lines
- About: Wiring Integration Tests
- Class `TestPlayerWiring`: setUpClass, test_update_callable, test_has_apply_gravity, test_has_apply_movement, test_has_update_state_logic, test_has_update_defend_logic, test_has_update_attack_audio, test_has_get_current_config, test_has_transition_to, test_has_can_transition_to, test_has_player_input, test_has_is_attacking_property ...
- Class `TestSkeletonWiring`: setUpClass, test_has_state, test_has_should_deal_damage, test_has_get_attack_hitbox, test_has_register_hit, test_has_get_current_attack_damage, test_has_get_current_attack_knockback, test_has_take_damage, test_has_is_dead, test_has_entity_id, test_has_is_in_hit_frame, test_has_current_frame_index
- Class `TestGameStateWiring`: setUpClass, tearDownClass, test_init_succeeds, test_has_update, test_has_draw, test_has_handle_event, test_has_on_enter, test_has_spawn_zones_from_json, test_has_bat_spawn_config, test_has_level_name, test_has_level_end_distance
- Class `TestStoryStateWiring`: setUpClass, test_init_succeeds, test_has_update, test_has_draw, test_has_black_overlay
- Class `TestFireWizardWiring`: setUpClass, test_dt_normalization_milliseconds, test_dt_normalization_seconds
- Functions: _ensure_pygame_init, _make_mock_audio_manager, _make_mock_state_manager, _configure_test_theme
- Uses: `src/game/entities/fire_wizard.py`, `src/game/entities/hitbox_registry.py`, `src/game/entities/player.py`, `src/game/entities/skeleton.py`, `src/game/states/game_state.py`, `src/game/states/story_state.py`

### `tests/test_world_escalation_and_platforms.py`
- Size: 457 lines
- About: Integration and regression tests for Guardian-Runner Zone 1-4 world escalation,
- Functions: setup_pygame, test_known_spritesheet_grids_registered, test_level1_all_props_exist_and_platforms_are_jumpable, test_rift_zone_and_zone_tints_progression, test_spawn_zone_enemy_variants_and_ai_modes, test_demon_mine_proximity_and_slash_chain_blast, test_enemy_orientations_uncropped_bounds_and_no_moonwalking, test_boss_and_npc_hitboxes_and_retreat_orientations, test_story_pacing_unique_npc_cast_and_soul_quota
- Uses: `src/game/entities/dark_ronin.py`, `src/game/entities/fire_wizard.py`, `src/game/entities/generic_npc.py`, `src/game/entities/green_monster.py`, `src/game/entities/player.py`, `src/game/entities/skeleton.py`, `src/game/states/game_state.py`, `src/game/systems/environment_manager.py`, `src/game/systems/popup_scene_manager.py`

### `tests/test_world_manager.py`
- Size: 54 lines
- Functions: test_world_manager_initialization, test_world_manager_config_loading_and_event_trigger, test_world_manager_ground_height_lookup
- Uses: `src/game/systems/world_manager.py`

### `the_eye.py`
- Size: 2256 lines
- About: the_eye.py — 3D Interactive Story Tree & Dialogue Controller for Pixel-Runner.
- Class `AnimatedAllSeeingEye`: __init__, update, draw
- Class `EyeButton`: __init__, trigger_success, update, handle_event, draw
- Class `MultiLineTextInput`: __init__, set_text, handle_event, update, draw
- Class `SearchInputField`: __init__, handle_event, update, draw
- Class `Node3D`: __init__
- Class `Interactive3DTreeWidget`: __init__, _init_starfield, build_3d_tree, reset_camera, focus_node, project_3d_point, handle_event, _pick_node_at_screen_pos, _passes_filter, update, draw
- Class `UnityTreeViewWidget`: __init__, get_current_root, rebuild_trees, set_view_mode, expand_all, collapse_all, handle_event, update, draw
- Class `TheEyeApp`: __init__, _poll_live_game_state, _init_controls, _sync_inspector_from_3d_selection, _update_taunt_toggle_ui, _update_cat_buttons_ui, _update_event_cat_buttons_ui, _commit_editor_to_speech, toggle_active_speech_taunt, save_changes, revert_selected_node, handle_event ...
- Functions: draw_event_category_icon, make_font, main
- Uses: `src/game/systems/the_eye_manager.py`, `src/game/ui/side_notification.py`
- Used by: `tests/test_the_eye.py`

### `tools/build_audio_emotion_catalog.py`
- Size: 866 lines
- About: build_audio_emotion_catalog.py — Generates `game_data/audio_emotion_catalog.json`
- Functions: classify_asset, _detect_pack_name, build_catalog, main
- Uses: `src/game/audio/sound_bender.py`
- Used by: `audio_mixer_editor.py`, `tests/test_sound_bender_and_catalog.py`

### `tools/capture_readme_screenshots.py`
- Size: 191 lines
- About: capture_readme_screenshots.py — Headless gameplay capture for the README.
- Class `BotKeys`: __init__, __getitem__
- Functions: save, post_key
- Uses: `src/game/states/game_state.py`, `src/game/states/main_menu_state.py`, `src/game/states/story_state.py`

### `tools/chatterbox_backend.py`
- Size: 331 lines
- About: Chatterbox TTS Generation Backend
- Functions: load_manifest, save_manifest, text_hash, get_line_status, get_generation_status, get_chatterbox_python, is_chatterbox_installed, run_generation, main
- Used by: `voiceover_editor.py`

### `voiceover_editor.py`
- Size: 770 lines
- About: Voiceover Editor — Web-based tool for managing Chatterbox TTS voice generation.
- Class `VoiceoverEditorHandler`: log_message, send_json, do_OPTIONS, do_GET, do_POST
- Functions: load_manifest, save_manifest, get_env_status, get_line_status, run_generation_thread, start_server
- Uses: `src/game/utils/atomic_save.py`, `tools/chatterbox_backend.py`
- Used by: `tests/test_editor_plugins_roundtrip_integrity.py`

### `wave_editor.py`
- Size: 658 lines
- About: Enemy Wave Designer v2 — Wizard-Style Plugin
- Class `BehaviourMapper`: __init__, auto_split, load, _smart_guess, draw, on
- Class `WaveEditorApp`: __init__, scan, load, commit, rollback, go1, go2, go3, _read, submit, simulate, delete ...
- Uses: `fcntl.py`, `level_editor.py`, `split_spritesheet.py`, `src/game/entities/hitbox_registry.py`, `src/game/utils/atomic_save.py`
- Used by: `level_editor.py`, `tests/test_editor_plugins_adversarial_m2.py`, `tests/test_editor_plugins_roundtrip_integrity.py`, `tests/test_plugin_commit_integrity.py`, `tests/test_wave_editor_behaviour_mapper.py`

### `wizard_editor.py`
- Size: 1158 lines
- About: wizard_editor.py
- Class `Slider`: __init__, get_handle_pos, draw, handle_event, update_val
- Class `Button`: __init__, draw, handle_event
- Class `WizardEditorApp`: __init__, toggle_autofit, apply_fit_to_slider, load_presets, update_preset_buttons, apply_preset_slot, save_to_active_preset, apply_recommended_difficulty, adjust_difficulty, refresh_analytics, load_config, request_save_config ...
- Uses: `src/game/boss/difficulty_manager.py`, `src/game/debug/telemetry_log_parser.py`, `src/game/editor/preview_scaler.py`, `src/game/utils/atomic_save.py`
- Used by: `tests/test_editor_plugins_roundtrip_integrity.py`
