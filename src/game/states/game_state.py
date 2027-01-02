"""
Game state module implementing the main gameplay loop.

This module manages the core game session including entity updates,
collision detection with frame-accurate hit detection, and state transitions.
"""

from __future__ import annotations

import os
import json
import time
from random import randint
from typing import TYPE_CHECKING, Final, Optional, Any

import pygame as pg

from src.game.entities.enemy import Enemy
from v3x_zulfiqar_gideon import WorldEventManager, InteractionPoint, WorldLoader, Sky
from src.game.entities.wizard_npc import WizardNPC
from src.game.entities.generic_npc import GenericNPC, _GenericNPCState
from src.game.entities.player import Player, PlayerState
from src.game.entities.skeleton import Skeleton, SkeletonState
from src.game.entities.hitbox_registry import HitboxRegistry
from src.game.entities.fire_wizard import FireWizard
from src.game.entities.green_monster import GreenMonster
from src.game.entities.boss_manager import BossManager
from src.game.ui import ObjectiveTriggerManager
from src.game.ui.cinematic_video_player import CinematicVideoPlayer
from src.game.ui.hud_overlay import HUDOverlay
from src.game.effects.vfx_manager import VisualEffectManager
from src.game.effects.trippy_zoom import TrIPPyZoomEffect
from src.game.effects.clean_camera_zoom import CleanCameraZoom
from src.game.states.playing_state import PlayingState
from src.game.systems.environment_manager import EnvironmentManager
from src.game.systems.world_manager import WorldManager
from src.game.systems.wave_manager import WaveManager
from src.game.systems.combat_system import CombatSystem
from src.game.systems.cutscene_manager import CutsceneManager
from src.game.systems.shadow_renderer import ShadowRenderer
from src.game.systems.corruption_manager import CorruptionManager
from src.game.systems.storyline_config_manager import StorylineConfigManager
from src.game.systems.whisperer_system import WhispererSystem
from src.game.systems.boss_encounter_manager import BossEncounterManager
from src.game.effects.particle_system import ParticleManager
from src.game.services.save_manager import SaveManager
from src.game.debug.simulation_runner import SimulationRunner
from src.game.ai import SquadCoordinator
from v3x_zulfiqar_gideon import AssetManager, State, EventBus, EntityDied, Camera

if TYPE_CHECKING:
    from v3x_zulfiqar_gideon import StateManager


# ─────────────────────────────────────────────────────────────────────────────
# Default spawn zones — ONLY used when level_1.json has no "spawn_zones" key.
# In normal gameplay, these are overridden by the JSON config.
#
# Each zone says:
#   min_dist / max_dist  — distance range this zone is active in
#   max_skeletons        — max alive at once in this zone
#   delay                — milliseconds between spawns
# ─────────────────────────────────────────────────────────────────────────────
_DEFAULT_SPAWN_ZONES: list[dict] = [
    {"min_dist": 0,    "max_dist": 1000,        "max_skeletons": 2, "delay": 6000},
    {"min_dist": 1000, "max_dist": 3000,        "max_skeletons": 3, "delay": 4000},
    {"min_dist": 3000, "max_dist": 6000,        "max_skeletons": 5, "delay": 3000},
    {"min_dist": 6000, "max_dist": float("inf"), "max_skeletons": 6, "delay": 2000},
]


class GameState(PlayingState):
    """
    Primary gameplay state managing entities, physics, and game logic.
    
    Handles player and enemy updates, collision detection with
    frame-precise combat resolution, and win/lose conditions.
    
    Combat System:
        Both player and enemy attacks use frame-based hit detection.
        Damage is only applied during specific animation frames,
        with duplicate hit prevention per attack.
    """
    
    # Score rewards
    _SCORE_PER_HIT: Final[int] = 10
    
    # Game over delay in milliseconds
    _GAME_OVER_DELAY_MS: Final[int] = 3000

    # Set by MainMenuState.continue_game() to load a saved slot on GameState init
    _pending_continue_slot: Optional[str] = None

    def __init__(self, manager: StateManager) -> None:
        """
        Initialize the game state.
        
        Args:
            manager: State machine manager for state transitions.
        """
        super().__init__(manager)
        
        display_surface = pg.display.get_surface()
        self.width: int = display_surface.get_width()
        self.height: int = display_surface.get_height()
        
        # Event Bus messaging system
        self.event_bus = EventBus()
        self.event_bus.subscribe(EntityDied, self._on_entity_died)

        # Corruption Meter (central narrative spine — Sub-task 1)
        _storyline_cfg_mgr = StorylineConfigManager()
        self._storyline_cfg: dict = _storyline_cfg_mgr.data
        self.corruption_manager = CorruptionManager(self.event_bus, self._storyline_cfg)

        # Relic Manager (Sub-task 2) — must be created after corruption_manager
        from src.game.systems.relic_manager import RelicManager
        self.relic_reveal_overlay: Optional[Any] = None
        self.relic_manager = RelicManager(
            self.event_bus,
            self.corruption_manager,
            self._storyline_cfg,
            self._show_relic_reveal,
        )

        # Decoupled Combat & Cutscene Systems
        self.combat_system = CombatSystem(self)
        self.cutscene_manager = CutsceneManager(self)
        
        # Procedural Particle Engine
        self.particle_manager = ParticleManager(self.event_bus)
        
        # Unified Camera System
        self.camera = Camera(self.width, self.height, event_bus=self.event_bus)
        
        # Simulation Runner
        self.sim_runner = SimulationRunner(self)
        
        # Gameplay Telemetry Tracker
        from src.game.debug.gameplay_tracker import GameplayTracker
        self.tracker = GameplayTracker()

        # Cloud-aggregated boss difficulty recommendation (fetched async at boss spawn)
        self._pending_difficulty_fetch: Optional[Any] = None
        self._pending_difficulty_boss: Optional[Any] = None

        self._prev_player_state: Optional[Any] = None
        self._prev_boss_state: Optional[Any] = None
        self._prev_entities_ids: set[tuple[int, str, Optional[int]]] = set()
        self._prev_player_health: Optional[float] = None
        self._logged_damage_this_tick: bool = False
        self._fps_clock: pg.time.Clock = pg.time.Clock()
        
        # Audio system
        self.audio_manager = self.manager.audio_manager
        if self.audio_manager and hasattr(self.audio_manager, "register_events"):
            self.audio_manager.register_events(self.event_bus)
        self.bg_music_channel_id: Optional[int] = None
        self._boss_defeat_count: int = 0
        self._bosses_defeated: list[str] = []
        self._resumed_from_save: bool = False
        self._death_auto_saved: bool = False
        self._current_bg_music_track: Optional[str] = None
        
        # In-game cinematic video playback (Ancient Book / BloodZombie eye relic).
        self._video_player: Optional[CinematicVideoPlayer] = None
        # BloodZombie's The Sight relic drop, deferred until the player accepts Andras's offer.
        self._pending_sight_relic: Optional[dict] = None
        
        # Attach audio manager to CombatCollisionLogger singleton
        from src.game.audio import CombatCollisionLogger
        CombatCollisionLogger.get_instance(self.audio_manager)
        
        # Entity groups
        self.player = pg.sprite.GroupSingle()
        self.player.add(
            Player(200, 222, self.audio_manager)
        )
        self.obstacle_group: pg.sprite.Group = pg.sprite.Group()
        self.ambient_group: pg.sprite.Group = pg.sprite.Group()
        
        # Initialize skeleton spawning
        
        # Interaction points (world-positioned proximity triggers)
        self.interaction_group: pg.sprite.Group = pg.sprite.Group()
        self._setup_interaction_points()

        # NPC group (animated world NPCs with dialogue)
        self.npc_group: pg.sprite.Group = pg.sprite.Group()

        # HUD Overlay System (Player UI, Boss Health Bar, Banners, Objectives, Tutorials)
        self.hud_overlay = HUDOverlay(self.width, self.height,
                                      corruption_manager=self.corruption_manager,
                                      relic_manager=self.relic_manager)
        self.hud_overlay.set_relic_config(self._storyline_cfg.get("relics", {}))
        self._health_relic_charges: int = 3
        self.hud_overlay.health_relic_charges = self._health_relic_charges
        self.player_ui = self.hud_overlay.player_ui
        self.objective_display = self.hud_overlay.objective_display
        self.notification_banner = self.hud_overlay.notification_banner
        self.side_notification = self.hud_overlay.side_notification
        self.tutorial_overlay = self.hud_overlay.tutorial_overlay
        from src.game.ui.cinematic_narrative_overlay import CinematicNarrativeOverlay
        self.cinematic_narrative_overlay = CinematicNarrativeOverlay()
        from src.game.systems.popup_scene_manager import PopupSceneManager
        self.popup_scene_manager = PopupSceneManager.get_instance()

        # Demon Time System & The EYE companion (Level 1 narrative ability)
        from src.game.systems.demon_time_system import DemonTimeSystem
        self.demon_time_system = DemonTimeSystem()
        self.demon_time_system.audio_manager = self.audio_manager
        self.demon_time_system.on_boss_defeated = self._on_demon_time_boss_defeated
        self._forest_inquiry_shown: bool = False

        # watsonx.ai Dialogue Client — disabled; AI-generated taunts stripped.
        # VoiceoverManager / WhispererSystem ENABLED flag already suppresses pop-ups.
        self.watsonx_client = None

        # Whisperer System (Sub-task 3) — reactive bark dialogue wired but silenced
        # (WhispererSystem.ENABLED = False).  Re-enable in whisperer_system.py to restore.
        self.whisperer_system = WhispererSystem(
            self.event_bus,
            self.corruption_manager,
            self._storyline_cfg,
            self.cinematic_narrative_overlay,
            watsonx_client=self.watsonx_client,
            relic_manager=self.relic_manager,
            side_notification=self.side_notification,
        )

        # Boss Encounter Manager (Sub-task 4) — pre-fight dialogue, AI freeze, stat scaling
        _boss_sequence: list = self._storyline_cfg.get("boss_dialogue_sequence") or []
        # Fall back to level_1.json boss_sequence once level_data is loaded (patched below)
        self._boss_sequence_from_level: list = []
        self.boss_encounter_manager = BossEncounterManager(
            self.event_bus,
            self.corruption_manager,
            self._storyline_cfg,
            self.cinematic_narrative_overlay,
            _boss_sequence,
        )

        # Ending Manager (Sub-task 5) — resolves endings on FinalBossDefeated
        from src.game.systems.ending_manager import EndingManager
        from src.game.systems.custom_events import FinalBossDefeated
        self.ending_manager = EndingManager(self.manager, self._storyline_cfg, SaveManager)
        self.event_bus.subscribe(FinalBossDefeated, self._on_final_boss_defeated)

        self._current_interacting_npc = None
        self.trippy_zoom = TrIPPyZoomEffect(self.width, self.height)
        self.clean_camera_zoom = CleanCameraZoom(self.width, self.height)
        self._show_objective_on_start: bool = True
        self._show_tutorial_on_start: bool = True

        # Objective trigger manager (time & flag based)
        self.trigger_manager = ObjectiveTriggerManager()
        self._setup_triggers()
        self._game_start_ticks: int = pg.time.get_ticks()

        # The Eye Observer Bridge & Boss In-Combat Taunt Tracking
        self._current_boss = None
        self._current_boss_title: str = ""
        self._boss_combat_taunt_timer: float = 12.0
        self._last_spoken_taunt: Optional[dict] = None
        self._eye_heartbeat_frame: int = 0

        # Screen Border Flame Animation Frames (Spirit of the Scythe Trance)
        self._screen_border_flames: list[pg.Surface] = []
        flame_dir = "assets/graphics/Fire Effect 2/Explosion2_frames"
        if os.path.exists(flame_dir):
            raw_flames = AssetManager.get_animation_frames(flame_dir)
            if raw_flames:
                self._screen_border_flames = [
                    pg.transform.smoothscale(f, (96, 96)) for f in raw_flames
                ]
        
        # World System (data-driven environment, parallax background, & distance events)
        self.world_system = WorldManager(self.width, self.height,
                                         notification_callback=self._show_ambient_lore)
        self.environment_manager = self.world_system.environment_manager
        self.world_manager = self.world_system.event_manager
        self.sky = self.world_system.sky

        # Wave Manager (enemy spawn zones & minion wave timers)
        self.wave_manager = WaveManager()

        # Background parallax variables
        self.bg_x1: float = 0.0
        self.bg_x2: float = float(self.width)
        self.bg_scroll_speed: float = 0.0
        self.max_bg_scroll_speed: float = 5.0
        
        # Game state
        self.score: int = 0
        self.start_time: int = int(pg.time.get_ticks() / 1000)
        self.next_bat_group_time: int = pg.time.get_ticks()
        self.next_skeleton_spawn_time: int = pg.time.get_ticks()
        self._game_over_start_time: Optional[int] = None

        # ── Soul Harvest System ──────────────────────────────────────────────
        self.total_souls: int = 0  # Souls gathered *this level*
        self._soul_harvest_config: dict = {}  # Loaded from level JSON
        self._soul_quota_reached: bool = False
        # ─────────────────────────────────────────────────────────────────────

        # ── Boss Arena System ────────────────────────────────────────────────
        self._arena_active: bool = False
        self._arena_left_boundary: int = 0  # Player can't go left of this
        # ─────────────────────────────────────────────────────────────────────

        # Travel distance tracking
        self.world_distance: float = 0.0
        self._is_simulating = False
        self._simulation_timer = 0.0
        self._simulation_duration = 5.0

        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument("--start-dist", type=float, default=None)
        parser.add_argument("--duration", type=float, default=None)
        parser.add_argument("--target-event-id", type=str, default=None)
        args, _ = parser.parse_known_args()

        self._sim_type = "level"
        if args.start_dist is not None:
            self.world_distance = args.start_dist
            self._is_simulating = True
            self._sim_start_distance = args.start_dist
            self._sim_log_counter = 0
            self._show_objective_on_start = False
            self._show_tutorial_on_start = False
            if args.target_event_id is not None:
                self._sim_type = "level"
            else:
                self._sim_type = "wave"
                self._simulation_wave_enemies = []

            # Auto-play player by simulating K_RIGHT, unless a boss is active
            class AutoPlayKeys:
                def __init__(self, state):
                    self.state = state
                def __getitem__(self, key):
                    if key == pg.K_RIGHT:
                        if self.state._is_boss_active():
                            return False
                        return True
                    return False
            pg.key.get_pressed = lambda: AutoPlayKeys(self)  # type: ignore

        if args.duration is not None:
            self._simulation_duration = args.duration

        self.max_distance_reached: float = 0.0
        self._level_end_distance: float = 8000.0
        self._level_complete: bool = False
        self._level_transitioned: bool = False
        self._level_name: str = "The Blight Begins"

        # World Event System setup
        self._setup_world_events()
        
        # Debug visualization
        self.debug_mode: bool = False
        self._last_log_time = pg.time.get_ticks()
        self._frame_count = 0
        
        # Check if MainMenuState requested resuming from a saved slot
        _continue_slot_id = GameState._pending_continue_slot
        GameState._pending_continue_slot = None
        _continue_slot = SaveManager.load(_continue_slot_id) if _continue_slot_id else None

        default_level = os.path.join("storyline", "prologue_covenant_of_ash.json")
        if not os.path.exists(default_level):
            default_level = os.path.join("game_data", "level_1.json")

        level_path = os.environ.get("GAME_LEVEL_PATH", default_level)
        if (
            _continue_slot is not None
            and not os.environ.get("GAME_LEVEL_PATH")
            and _continue_slot.level_path
            and os.path.exists(_continue_slot.level_path)
        ):
            level_path = _continue_slot.level_path
        last_level_cfg = os.path.join("game_data", ".level_default.json")
        if level_path == default_level and os.path.exists(last_level_cfg):
            try:
                with open(last_level_cfg, "r") as f:
                    cfg = json.load(f)
                cand = cfg.get("last_level", "")
                if cand and os.path.exists(cand):
                    level_path = cand
            except Exception:
                pass
        self._level_path = level_path
        self.level_data = WorldLoader.load_json(level_path)
        
        level_data = self.level_data
        if level_data:
            from src.game.entities.hitbox_registry import HitboxRegistry
            HitboxRegistry.sync_with_level_config(level_data)
            self.BAT_GROUP_MIN_DELAY = level_data.get("spawn_rate_min", 5000)
            self.BAT_GROUP_MAX_DELAY = level_data.get("spawn_rate_max", 15000)

            # Environment configuration
            if "environment" in level_data:
                self.environment_manager.load_config(level_data["environment"])
                self.sky = self.environment_manager.sky

            # Level metadata
            self._level_name = level_data.get("level_name", self._level_name)
            self._level_end_distance = float(level_data.get("level_end_distance", self._level_end_distance))

            # ── Soul Harvest config ──────────────────────────────────────────
            self._soul_harvest_config = level_data.get("soul_harvest", {})
            if self._soul_harvest_config:
                sh = self._soul_harvest_config
                self.player_ui.soul_harvest_start = sh.get("starting_souls", 9000)
                self.player_ui.soul_harvest_target = sh.get("target_souls", 10000)
                self.player_ui._soul_last_total = self.player_ui.soul_harvest_start
                # Wire the completion callback to trigger the story climax
                self.player_ui._soul_complete_callback = self._on_soul_quota_reached
            # ────────────────────────────────────────────────────────────────

            # Boss sequence from level JSON — patch into BossEncounterManager
            _level_boss_seq: list = level_data.get("boss_sequence", [])
            if _level_boss_seq:
                self.boss_encounter_manager._boss_sequence = _level_boss_seq

            # Wave Manager spawn zones & bat configuration
            self.wave_manager.load_level_config(level_data)
            self._spawn_zones = self.wave_manager.spawn_zones
            self._bat_min_count = self.wave_manager.bat_min_count
            self._bat_max_count = self.wave_manager.bat_max_count
            
            # Apply player position from level data
            player_data = next(
                (e for e in level_data.get("entities", [])
                 if e["type"] == "player"),
                None
            )
            if player_data:
                self.player.sprite.rect.midbottom = (
                    player_data["x"],
                    player_data["y"],
                )

            # Sync player ground level with the environment manager's ground_y
            env_ground_y = self.environment_manager.ground_y
            self.player.sprite.set_ground_y(env_ground_y)
            
            # Load World Events from JSON
            world_events = level_data.get("world_events", [])

            # Pre-scan: does this level have an intro NPC sequence?
            self._intro_npc_done: bool = not any(
                e.get("params", {}).get("is_intro_npc", False)
                for e in world_events
            )

            # --- Simulation Expected NPCs Setup ---
            self._simulation_npcs = {}
            self._simulation_expected_npcs = {}
            if self._is_simulating:
                from src.game.entities.hitbox_registry import HitboxRegistry
                for event in world_events:
                    etype = event.get("type")
                    if etype in ("npc", "boss"):
                        eid = event["id"]
                        params = event.get("params", {})
                        
                        if etype == "boss":
                            sprite_dir = params.get("sprite_dir", "")
                            folder_name = os.path.basename(sprite_dir.rstrip("/"))
                            npc_key = f"boss:{folder_name.lower()}" if sprite_dir else "boss"
                        elif params.get("npc_type", "generic") == "wizard":
                            npc_key = "wizard_npc"
                        else:
                            sprite_dir = params.get("sprite_dir", "")
                            folder_name = os.path.basename(sprite_dir.rstrip("/"))
                            if folder_name.lower() == "idle":
                                parent_dir = os.path.dirname(sprite_dir.rstrip("/"))
                                folder_name = os.path.basename(parent_dir)
                            npc_key = f"generic_npc_{folder_name.lower()}"
                        
                        margins = HitboxRegistry.get_margins(npc_key)
                        default_scale = margins.scale
                        
                        self._simulation_expected_npcs[eid] = {
                            "id": eid,
                            "type": etype,
                            "title": params.get("title", "NPC" if etype == "npc" else "Boss"),
                            "distance": float(event["distance"]),
                            "scale": float(params.get("scale", default_scale)),
                            "radius": float(params.get("radius", 160.0)),
                            "sprite_dir": params.get("sprite_dir", ""),
                            "registry_key": npc_key
                        }
            # ---------------------------------------

            for event in world_events:
                # Inject event metadata to params
                params = dict(event.get("params", {}))
                params["_event_id"] = event["id"]
                params["_event_distance"] = event["distance"]
                self.world_manager.add_event(
                    id=event["id"],
                    distance=event["distance"],
                    event_type=event["type"],
                    **params
                )
            # Optimize the list after loading
            self.world_manager.finalize()
        else:
            self.BAT_GROUP_MIN_DELAY = 5000
            self.BAT_GROUP_MAX_DELAY = 15000
            self._spawn_zones = _DEFAULT_SPAWN_ZONES
            self._bat_min_count = 3
            self._bat_max_count = 5
            self._intro_npc_done = True

        # Restore saved progress when launched via Main Menu -> CONTINUE
        if _continue_slot is not None and not self._is_simulating:
            self._restore_from_save(_continue_slot)

    def _restore_from_save(self, slot) -> None:
        """Restore world distance, player state, relics, souls, and skip past world events."""
        self._resumed_from_save = True
        self.world_distance = float(slot.world_distance)
        self.max_distance_reached = max(float(slot.max_distance), float(slot.world_distance))

        # Skip all distance-triggered world events at or before the resumed distance
        # so already-defeated bosses and earlier NPCs do not immediately re-spawn.
        for evt in getattr(self.world_manager, "_events", []):
            if float(evt.distance) <= self.world_distance:
                evt.triggered = True
                self.world_manager._spawned_ids.add(evt.id)

        self._intro_npc_done = True
        self._show_objective_on_start = False
        self._show_tutorial_on_start = False

        # Restore player health, mana, and enhanced pact form
        player_sprite = self.player.sprite
        if player_sprite is not None:
            max_hp = float(getattr(slot, "player_max_health", 100.0))
            if max_hp <= 0.0:
                max_hp = 100.0
            saved_hp = float(getattr(slot, "player_health", max_hp))
            if saved_hp <= 0.0:
                saved_hp = max_hp
            player_sprite.max_health = max_hp
            player_sprite._health = min(saved_hp, max_hp)
            player_sprite.is_dead = False
            player_sprite.can_move = True
            if hasattr(player_sprite, "mana"):
                player_sprite.mana = float(getattr(slot, "player_mana", 100.0))
            if getattr(slot, "is_enhanced", False):
                player_sprite.is_enhanced = True
            player_sprite.set_state(PlayerState.IDLE, force=True)

        self._demonic_pact_offered = bool(getattr(slot, "demonic_pact_offered", False))
        self._boss_defeat_count = int(getattr(slot, "boss_defeat_count", 0))
        self._bosses_defeated = list(getattr(slot, "bosses_defeated", []))

        # Restore souls & UI counter
        saved_total = int(getattr(slot, "total_souls", 0))
        if saved_total <= 0 and int(slot.souls_collected) > int(self.player_ui.soul_harvest_start):
            saved_total = int(slot.souls_collected) - int(self.player_ui.soul_harvest_start)
        self.total_souls = max(0, saved_total)
        self.player_ui.souls_collected = self.total_souls
        self.player_ui._soul_last_total = self.player_ui.current_soul_total

        # Restore corruption & relics (including Demon Time unlock if The Sight was collected)
        if hasattr(self, "corruption_manager") and self.corruption_manager is not None:
            self.corruption_manager._value = max(0.0, min(100.0, float(getattr(slot, "corruption", 0.0))))
        saved_relics = list(getattr(slot, "relics_collected", []))
        if saved_relics and hasattr(self, "relic_manager") and self.relic_manager is not None:
            self.relic_manager._collected = list(saved_relics)
            if ("the_sight" in saved_relics or "the_eye" in saved_relics) and hasattr(self, "demon_time_system"):
                self.demon_time_system.unlock()

        self._health_relic_charges = int(getattr(slot, "health_relic_charges", 3))
        self.hud_overlay.health_relic_charges = self._health_relic_charges

        # Sync active story zone so zone transition banners don't re-fire for earlier acts
        self._active_story_zone = self._get_story_zone_index()
        print(
            f"[SAVE MANAGER] Restored slot '{slot.slot_id}' at distance={self.world_distance:.0f} "
            f"(HP={player_sprite.health if player_sprite else 0:.0f}/{player_sprite.max_health if player_sprite else 0:.0f}, "
            f"souls={self.player_ui.current_soul_total}, relics={len(saved_relics)})"
        )
    
    def _setup_triggers(self) -> None:
        """Configure concise narrative triggers tied to Elderwood and Andras's influence."""
        # First kill trigger notes spreading corruption and points toward the Ancient Book
        try:
            self.trigger_manager.add_trigger(
                text="Black sap clings to these trails while the animals flee deeper inward. "
                     "Read the Ancient Book ahead — ordinary steel alone will not guide you to your father.",
                title="Andras",
                trigger_type="flag",
                flag_name="first_kill",
                icon_path="assets/graphics/magic_book_single/magic_book.png",
            )
        except TypeError:
            self.trigger_manager.add_trigger(
                text="Black sap clings to these trails while the animals flee deeper inward. "
                     "Read the Ancient Book ahead — ordinary steel alone will not guide you to your father.",
                title="Andras",
                trigger_type="flag",
                flag_name="first_kill",
            )

    def _setup_interaction_points(self) -> None:
        """Initial interaction points (none — they spawn by distance now)."""
        pass  # Entities are spawned dynamically in _spawn_world_entities()

    def _get_active_spawn_zones(self) -> list[dict]:
        """Get all active spawn zones based on current player distance."""
        return self.wave_manager.get_active_spawn_zones(self.max_distance_reached)

    def _get_spawn_zone(self) -> Optional[dict]:
        """Get primary active spawn zone (for single-zone backward compatibility)."""
        return self.wave_manager.get_spawn_zone(self.max_distance_reached)

    def _setup_world_events(self) -> None:
        """Register handlers for world events. Scheduling is handled via JSON config."""
        self.world_manager.register_handler("interaction", self._handle_interaction_spawn)
        self.world_manager.register_handler("npc", self._handle_npc_spawn)
        self.world_manager.register_handler("enemy_wave", self._handle_enemy_wave)
        self.world_manager.register_handler("boss", self._handle_boss_spawn)
        self.world_manager.register_handler("ambient_lore", self.world_system._handle_ambient_lore)

    def _handle_interaction_spawn(self, params: dict) -> None:
        """Handler for 'interaction' events."""
        pt = InteractionPoint(
            x=self.width + 50,
            y=self.height - 100,
            text=params["text"],
            title=params["title"],
            proximity_radius=params["radius"],
            font_path="assets/graphics/Darinia/Darinia.ttf"
        )
        setattr(pt, "event_id", params.get("_event_id"))
        setattr(pt, "event_distance", params.get("_event_distance"))
        self.interaction_group.add(pt)

    def _handle_npc_spawn(self, params: dict) -> None:
        """Handler for 'npc' events.

        Supported npc_types (set in level_1.json → params → npc_type):
        ──────────────────────────────────────────────────────────────
        "wizard"   → uses the dedicated WizardNPC class.
        "generic"  → uses GenericNPC with any sprite folder.
                     Requires "sprite_dir" in params.

        Example JSON for a generic NPC::

            {
                "id": 6, "distance": 5000, "type": "npc",
                "params": {
                    "npc_type": "generic",
                    "sprite_dir": "assets/graphics/Goblin/Idle",
                    "title": "Goblin Scout",
                    "radius": 160,
                    "scale": 2.0,
                    "text": "Watch your back out there..."
                }
            }
        """
        npc_type = params.get("npc_type", "generic")
        is_intro = params.get("is_intro_npc", False)
        
        # Position all NPCs on the ground level (aligned with their config feet position)
        from src.game.entities.hitbox_registry import HitboxRegistry
        if npc_type == "wizard":
            npc_key = "wizard_npc"
        else:
            sprite_dir = params.get("sprite_dir", "")
            folder_name = os.path.basename(sprite_dir.rstrip("/"))
            if folder_name.lower() == "idle":
                parent_dir = os.path.dirname(sprite_dir.rstrip("/"))
                folder_name = os.path.basename(parent_dir)
            npc_key = f"generic_npc_{folder_name.lower()}"

        margins = HitboxRegistry.get_margins(npc_key)
        ground_y = self.environment_manager.ground_y

        if npc_type == "wizard":
            npc = WizardNPC(
                x=self.width + 50,
                y=ground_y,
                text=params.get("text", ""),
                title=params["title"],
                scale=params.get("scale"),  # Respect level configuration scale
                proximity_radius=params.get("radius", 160),
                dialogue=params.get("dialogue"),
                corruption_manager=self.corruption_manager,
                relic_manager=self.relic_manager,
            )
            setattr(npc, "event_id", params.get("_event_id"))
            setattr(npc, "event_distance", params.get("_event_distance"))
            self.npc_group.add(npc)
        else:
            # Generic NPC — works with any sprite folder
            is_intro = params.get("is_intro_npc", False)
            play_death = params.get("play_death_on_interact", True)
            # Intro NPCs spawn just off right edge and walk in; normal NPCs spawn just off-screen
            spawn_x = self.width + 30 if is_intro else self.width + 50
            npc = GenericNPC(
                x=spawn_x,
                y=ground_y,
                sprite_dir=params["sprite_dir"],
                text=params.get("text", ""),
                title=params.get("title", "NPC"),
                scale=params.get("scale"),  # Respect level configuration scale
                proximity_radius=params.get("radius", 160),
                frame_duration=params.get("frame_duration", 0.15),
                play_death_on_interact=play_death,
                death_sprite_dir=params.get("death_sprite_dir"),
                walk_sprite_dir=params.get("walk_sprite_dir"),
                spawn_sprite_dir=params.get("spawn_sprite_dir"),
                is_intro_npc=is_intro,
                voice_line_id=params.get("voice_line_id"),
                dialogue=params.get("dialogue"),
                corruption_manager=self.corruption_manager,
                relic_manager=self.relic_manager,
            )
            setattr(npc, "event_id", params.get("_event_id"))
            setattr(npc, "event_distance", params.get("_event_distance"))
            # Allow JSON to override is_magic_book flag explicitly
            if params.get("is_magic_book"):
                npc.is_magic_book = True
                npc.is_intro_npc = False  # book is NOT a walking intro NPC
                npc.is_walking = False
                npc.visible = True
                print(f"[MAGIC BOOK NPC] Spawned at x={spawn_x}")
            self.npc_group.add(npc)
            if is_intro:
                print(f"[INTRO NPC] Spawned! x={spawn_x} y={ground_y} "
                      f"is_walking={npc.is_walking} state={npc.state} "
                      f"world_dist={self.world_distance:.0f}")

        spawn_lead_px = 30 if is_intro else 50
        setattr(npc, "world_x", self.world_distance + self.width + spawn_lead_px)
        setattr(npc, "spawn_world_distance", self.world_distance)

    def _handle_enemy_wave(self, params: dict) -> None:
        """Handler for 'enemy_wave' events."""
        count = params.get("count", 3)
        enemy_type = params.get("type", "bat")
        
        if enemy_type == "bat":
            for _ in range(count):
                y_pos = randint(50, self.height // 2)
                x_offset = randint(0, 175)
                bat = Enemy(audio_manager=self.audio_manager)
                bat.rect.midleft = (self.width + x_offset, y_pos)
                bat.y_base = y_pos
                self.ambient_group.add(bat)
            self.audio_manager.play_sound("bats")
        elif enemy_type == "skeleton":
            for _ in range(count):
                self.spawn_skeleton(params)

    def _handle_boss_spawn(self, params: dict) -> None:
        """Handler for 'boss' events."""
        player_sprite = self.player.sprite
        if player_sprite is None:
            return

        boss = BossManager.spawn_boss(params, player_sprite, self.width, self.height, audio_manager=self.audio_manager)
        self.obstacle_group.add(boss)

        # Store the soul_value from JSON config on the boss entity
        soul_value = params.get("soul_value", 0)
        setattr(boss, "soul_value", soul_value)

        # ── Activate Boss Arena ──────────────────────────────────────────────
        # Screen bounds ARE the boss arena bounds (left = 0, right = 1.0 / full screen)
        self._arena_active = True
        self._arena_left_boundary = 0
        player_sprite.right_bound_ratio = 1.0
        # ────────────────────────────────────────────────────────────────────

        # Draw target text banner when boss spawns
        title = params.get("title", "Boss")
        self.notification_banner.show(
            f"WARNING: {title.upper()} APPROACHING!",
            notification="yellow"
        )

        # Track active boss and timer for The Eye observer & in-combat taunts
        self._current_boss = boss
        self._current_boss_title = title
        self._boss_combat_taunt_timer = 12.0

        # Wire up boss's in-game taunts directly to SideNotification & The Eye Live Bridge
        boss.taunt_callback = lambda text, t=title: self._dispatch_in_combat_taunt(text, t)

        # Switch to high-stakes Boss Combat Music (or Final Boss Music for The Hollowed Warden / DarkRonin)
        class_name = type(boss).__name__
        _enc_key = self._resolve_boss_story_key(title, class_name)
        sounds_dict = getattr(self.audio_manager, "master_audio_config", {}).get("sounds", {})
        is_final = self.boss_encounter_manager.is_final_boss(_enc_key) or class_name == "DarkRonin"
        boss_track = "final_boss_music" if (is_final and "final_boss_music" in sounds_dict) else (
            "boss_combat_music" if "boss_combat_music" in sounds_dict else None
        )
        if boss_track and self.audio_manager:
            self._current_bg_music_track = boss_track
            self.audio_manager.play_music(boss_track, loop=True)

        # Notify whisperer system so Andras / The Ancient Book can react
        self.whisperer_system.notify_boss_spawn(_enc_key)

        # Begin boss encounter sequence — pre-fight dialogue, corruption scaling, and AI freeze
        self.boss_encounter_manager.begin_encounter(_enc_key, boss)

        # Kick off a non-blocking fetch for a cloud-aggregated difficulty
        # recommendation. The boss spawns off-screen with several seconds of
        # lead time before the fight starts, giving this time to complete; if
        # it doesn't, the boss just keeps the config it already loaded at
        # construction (see update() for where the result gets applied).
        boss_key = getattr(boss, "boss_key", None)
        if boss_key and hasattr(boss, "apply_config"):
            from src.game.services import DifficultyClient
            self._pending_difficulty_fetch = DifficultyClient.fetch_recommendation_async(boss_key)
            self._pending_difficulty_boss = boss
        if self.tracker.enabled and boss_key:
            self.tracker.set_boss_key(boss_key)

    def _dispatch_in_combat_taunt(self, text: str, speaker: str, hold: float = 6.0, icon: Optional[str] = None) -> None:
        """Dispatches an in-combat audio bark and notification card."""
        theme = "blood_bone" if "blood" in speaker.lower() else "gothic_gold"
        ic = icon or "assets/free-undead-loot-pixel-art-icons/PNG/Transperent/Icon1.png"
        self.side_notification.show(text, speaker, icon=ic, hold=hold, theme=theme)
        if hasattr(self, "audio_manager") and self.audio_manager:
            try:
                self.audio_manager.play_sound("boss_taunt")
            except Exception:
                pass
        self._last_spoken_taunt = {
            "speaker": speaker,
            "text": text,
            "timestamp": time.time(),
            "is_taunt": True,
        }

    def _dispatch_boss_combat_taunt(self) -> None:
        """Picks and triggers a periodic combat taunt from active boss."""
        if not getattr(self, "_current_boss", None) or not self._current_boss.alive():
            return
        if getattr(self._current_boss, "ai_frozen", False):
            return

        title = getattr(self, "_current_boss_title", "Boss")
        stripped = title.removeprefix("The ").strip()
        class_name = type(self._current_boss).__name__
        cfg = (
            self.boss_encounter_manager._dialogue_config.get(stripped)
            or self.boss_encounter_manager._dialogue_config.get(class_name)
            or {}
        )
        taunts = cfg.get("combat_taunts", [])
        if not taunts and hasattr(self._current_boss, "_taunts"):
            taunts = getattr(self._current_boss, "_taunts", [])

        if not taunts:
            taunts = [
                f"You cannot withstand the power of {title}!",
                "Your mortal shell will break upon my blade!",
                "Is that all the resistance you can muster?!",
            ]

        import random
        line = random.choice(taunts)
        self._dispatch_in_combat_taunt(line, title, hold=6.5)

    def _update_boss_combat_taunts(self, dt: float) -> None:
        """Ticks the in-combat taunt timer for the active encounter."""
        if not getattr(self, "_current_boss", None) or not self._current_boss.alive():
            return
        if getattr(self._current_boss, "ai_frozen", False):
            return

        self._boss_combat_taunt_timer -= dt
        if self._boss_combat_taunt_timer <= 0:
            import random
            self._boss_combat_taunt_timer = random.uniform(14.0, 18.0)
            self._dispatch_boss_combat_taunt()

    def _emit_the_eye_heartbeat(self) -> None:
        """Emits live running game state to scratch/the_eye_live_state.json for The Eye plugin."""
        try:
            player_sprite = self.player.sprite if hasattr(self, "player") else None
            p_health = float(getattr(player_sprite, "health", 100.0)) if player_sprite else 0.0
            p_max_health = float(getattr(player_sprite, "max_health", 100.0)) if player_sprite else 100.0
            dist = int(getattr(self, "world_distance", 0))
            corr = float(self.corruption_manager.value) if hasattr(self, "corruption_manager") else 0.0
            boss_name = None
            boss_hp = None
            if getattr(self, "_current_boss", None) and self._current_boss.alive():
                boss_name = getattr(self, "_current_boss_title", "Boss")
                boss_hp = float(getattr(self._current_boss, "health", 0.0))

            if dist < 3500:
                act = "Act I: The Forest Verge"
            elif dist < 10500:
                act = "Act II: Whispering Woods"
            elif dist < 16500:
                act = "Act III: Threshold of Discord"
            else:
                act = "Act IV: The Crimson Crucible"

            end_dist = getattr(self, "level_end_distance", 36000)
            live_state = {
                "timestamp": time.time(),
                "world_distance": dist,
                "level_end_distance": end_dist,
                "progress_ratio": min(1.0, max(0.0, dist / max(1, end_dist))),
                "player_health": p_health,
                "player_max_health": p_max_health,
                "corruption": corr,
                "total_souls": int(getattr(self, "total_souls", 0)),
                "active_boss": boss_name,
                "active_boss_health": boss_hp,
                "active_act": act,
                "last_spoken_taunt": getattr(self, "_last_spoken_taunt", None),
            }
            os.makedirs("scratch", exist_ok=True)
            tmp_path = os.path.join("scratch", "the_eye_live_state.json.tmp")
            out_path = os.path.join("scratch", "the_eye_live_state.json")
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(live_state, f)
            os.replace(tmp_path, out_path)
        except Exception:
            pass

    def _on_soul_quota_reached(self) -> None:
        """Triggered when the mid-run threshold is reached.

        Reveals the truth about Elderwood's guardians without stopping gameplay
        before the final confrontation beneath the Great Tree.
        """
        self._soul_quota_reached = True

        # Play ominous corruption sting while keeping level music active
        if self.audio_manager:
            sounds_dict = getattr(self.audio_manager, "master_audio_config", {}).get("sounds", {})
            cue = "corruption_drone" if "corruption_drone" in sounds_dict else (
                "boss_taunt" if "boss_taunt" in sounds_dict else None
            )
            if cue:
                try:
                    self.audio_manager.play_sound(cue, volume=0.55)
                except Exception:
                    pass

        popup = self.popup_scene_manager.get_popup("event_soul_quota_betrayal") if hasattr(self, "popup_scene_manager") else None
        if popup:
            if popup.get("enabled", True):
                self.side_notification.show(
                    popup.get("text", "Ten thousand souls sealed! Andras is forging you into his vessel - press on and break his hold!"),
                    popup.get("title", "Andras's True Design"),
                    icon=popup.get("icon", "assets/free-undead-loot-pixel-art-icons/PNG/Transperent/Icon1.png"),
                    hold=popup.get("hold", 6.0),
                    theme=popup.get("theme", "blood_bone"),
                )
        else:
            self.side_notification.show(
                "Ten thousand souls sealed! Andras is forging you into his vessel - reach the Bleeding Tree!",
                "Andras's True Design",
                icon="assets/free-undead-loot-pixel-art-icons/PNG/Transperent/Icon1.png",
                hold=6.0,
                theme="blood_bone",
            )

    def _show_ambient_lore(self, text: str, duration: float = 5.0) -> None:
        """Callback used by WorldManager to display concise ambient lore cards."""
        if not text:
            return
        if "|" in text:
            title_part, body_part = text.split("|", 1)
            title = title_part.strip() or "Echo of the Elderwood"
            body = body_part.strip()
        else:
            title = "Echo of the Elderwood"
            body = text.strip()

        target_notif = getattr(self, "side_notification", None) or (
            getattr(self.hud_overlay, "side_notification", None) if hasattr(self, "hud_overlay") else None
        )
        if target_notif is not None:
            hold_secs = max(4.2, min(float(duration), 5.5))
            try:
                target_notif.show(
                    body,
                    title,
                    icon="assets/graphics/magic_book_single/magic_book.png",
                    hold=hold_secs,
                    theme="grimoire_leather",
                )
            except TypeError:
                target_notif.show(body, title, hold=hold_secs)

    def _get_story_zone_index(self, dist: Optional[float] = None) -> int:
        """Return 0..3 corresponding to the 4 Visual Story Zones across 0..36,000px."""
        d = float(self.world_distance if dist is None else dist)
        if d < 9000.0:
            return 0
        if d < 18000.0:
            return 1
        if d < 27000.0:
            return 2
        return 3

    def _get_zone_music_track(self, zone_idx: Optional[int] = None) -> str:
        """Resolve the music track key for the given Story Zone."""
        z = self._get_story_zone_index() if zone_idx is None else zone_idx
        sounds_dict = getattr(self.audio_manager, "master_audio_config", {}).get("sounds", {})
        zone_keys = ["zone_1_music", "zone_2_music", "zone_3_music", "zone_4_music"]
        if 0 <= z < len(zone_keys) and zone_keys[z] in sounds_dict:
            return zone_keys[z]
        seq = getattr(self.audio_manager, "master_audio_config", {}).get("boss_music_sequence", ["game_loop"])
        if seq:
            cand = seq[min(z, len(seq) - 1)]
            if cand in sounds_dict:
                return cand
        return "game_loop" if "game_loop" in sounds_dict else "background_music"

    def _update_story_zones_and_props(self) -> None:
        """Handle 4-Zone music/banner progression, corruption undertones, and interactive prop lore."""
        # 1. Story Zone Transitions (0-9000, 9000-18000, 18000-27000, 27000-36000)
        curr_zone = self._get_story_zone_index()
        last_zone = getattr(self, "_active_story_zone", 0)
        if curr_zone != last_zone:
            self._active_story_zone = curr_zone
            zone_banners = {
                1: ("ACT II: THE ANCIENT GUARDIANS", "Wardens wake among mossy stones to bar your bloodline."),
                2: ("ACT III: THE BURIED SETTLEMENT", "Ruins of the ancient civilisation stir beneath creeping roots."),
                3: ("ACT IV: BENEATH THE GREAT TREE", "The final chamber and Andras's prison await ahead."),
            }
            if curr_zone in zone_banners:
                banner_title, _ = zone_banners[curr_zone]
                self.notification_banner.show(banner_title, notification="yellow")
            if not self._is_boss_active() and self.audio_manager:
                next_track = self._get_zone_music_track(curr_zone)
                if next_track != getattr(self, "_current_bg_music_track", None):
                    self._current_bg_music_track = next_track
                    self.audio_manager.play_music(next_track, loop=True)

        # 2. Corruption-Driven Dark Undertones (33% and 66% crossings)
        corr = float(self.corruption_manager.value) if hasattr(self, "corruption_manager") else 0.0
        corr_band = 2 if corr >= 66.0 else (1 if corr >= 33.0 else 0)
        last_corr_band = getattr(self, "_last_audio_corruption_band", 0)
        if corr_band > last_corr_band:
            self._last_audio_corruption_band = corr_band
            if self.audio_manager:
                sounds_dict = getattr(self.audio_manager, "master_audio_config", {}).get("sounds", {})
                undertone_key = "corruption_drone" if "corruption_drone" in sounds_dict else "night_sounds"
                try:
                    self.audio_manager.play_sound(undertone_key, volume=0.28 if corr_band == 1 else 0.42)
                except Exception:
                    pass
        elif corr_band < last_corr_band:
            self._last_audio_corruption_band = corr_band

        # Prop proximity cues (audio aura; keep popups clean unless no popup is active)
        player_sprite = self.player.sprite if hasattr(self, "player") else None
        if player_sprite and hasattr(self.environment_manager, "check_prop_story_triggers"):
            player_world_x = float(player_sprite.rect.centerx + self.world_distance)
            triggered_props = self.environment_manager.check_prop_story_triggers(player_world_x, corr)
            for p_lore in triggered_props:
                sfx = p_lore.get("ambient_sfx")
                if sfx and self.audio_manager:
                    try:
                        self.audio_manager.play_sound(sfx, volume=0.30)
                    except Exception:
                        pass
                if (
                    hasattr(self, "side_notification")
                    and self.side_notification
                    and not self.side_notification.is_active
                ):
                    theme = "gothic_gold" if p_lore.get("is_fire") else "grimoire_leather"
                    try:
                        self.side_notification.show(
                            p_lore["text"],
                            p_lore["title"],
                            icon="assets/graphics/magic_book_single/magic_book.png",
                            hold=4.6,
                            theme=theme,
                        )
                    except TypeError:
                        self.side_notification.show(p_lore["text"], p_lore["title"])

    # ─────────────────────────────────────────────────────────────────────────
    # State Lifecycle
    # ─────────────────────────────────────────────────────────────────────────
    
    def on_enter(self) -> None:
        """Initialize state when entering gameplay."""
        self.audio_manager.stop_music()
        self.audio_manager.stop_all_sounds()
        
        # Dynamically resolve background music track from master audio config (boss_music_sequence)
        # Always use play_music() so it routes through the dedicated music Channel 0,
        # respects music_volume bus scaling, and doesn't consume SFX channels.
        sounds_dict = getattr(self.audio_manager, "master_audio_config", {}).get("sounds", {})
        seq = getattr(self.audio_manager, "master_audio_config", {}).get("boss_music_sequence", ["game_loop", "game_loop_2"])
        
        if self._resumed_from_save:
            bg_track_key = self._get_zone_music_track()
        else:
            idx = min(self._boss_defeat_count, len(seq) - 1) if seq else 0
            bg_track_key = seq[idx] if (seq and idx < len(seq) and seq[idx] in sounds_dict) else ("game_loop" if "game_loop" in sounds_dict else "background_music")
        
        self._current_bg_music_track = bg_track_key
        self.audio_manager.play_music(bg_track_key, loop=True)
        self.bg_music_channel_id = 0  # music always on channel 0
        self.player_ui.start_timer()

        # Show level notification banner on first entry
        if self._show_objective_on_start:
            self.notification_banner.show(self._level_name, notification="yellow")
            self._show_objective_on_start = False

        # Prologue / Awakening side notification if configured and enabled (skip on Continue)
        if not self._resumed_from_save:
            prologue_popup = self.popup_scene_manager.get_popup("event_prologue_awakening") if hasattr(self, "popup_scene_manager") else None
            if prologue_popup and prologue_popup.get("enabled", True):
                self.side_notification.show(
                    prologue_popup.get("text", "With his adoptive father missing, Dain enters Elderwood armed with an ordinary scythe as black sap bleeds from the ancient trees."),
                    prologue_popup.get("title", "The Search Begins"),
                    icon=prologue_popup.get("icon", "assets/graphics/UI/PNG/Exclamation_Yellow.png"),
                    hold=prologue_popup.get("hold", 6.0),
                    theme=prologue_popup.get("theme", "gothic_gold"),
                )

        # Start tutorial on first entry
        if self._show_tutorial_on_start:
            self.tutorial_overlay.start()
            self._show_tutorial_on_start = False
        
    def on_exit(self) -> None:
        """Cleanup when leaving gameplay state."""
        self._stop_cinematic_video()
        if self.bg_music_channel_id is not None:
            self.audio_manager.stop_sound(self.bg_music_channel_id)
            self.bg_music_channel_id = None
        if self.tracker is not None:
            self.tracker.close()
        if getattr(self, "watsonx_client", None) is not None:
            self.watsonx_client.shutdown()
        
    def _show_relic_reveal(self, reveal_state) -> None:
        """Display a relic lore cutscene as an in-game overlay without breaking GameState lifecycle."""
        self.relic_reveal_overlay = reveal_state
        reveal_state.manager = self.manager
        reveal_state._on_dismiss = self._on_relic_reveal_dismissed
        reveal_state.on_enter()

    def _on_relic_reveal_dismissed(self) -> None:
        self.relic_reveal_overlay = None

    def handle_event(self, event: pg.event.Event) -> None:
        """
        Process input events.
        
        Args:
            event: Pygame event to process.
        """
        # While a fullscreen cinematic video is playing, only skip input is captured.
        if self._video_player is not None and self._video_player.is_playing:
            if self._video_player.handle_event(event):
                return

        # While relic reveal cutscene overlay is active, capture input (keyboard, mouse, gamepad)
        if hasattr(self, "relic_reveal_overlay") and self.relic_reveal_overlay and self.relic_reveal_overlay.is_active:
            if self.relic_reveal_overlay.handle_event(event):
                return

        # While cinematic narrative overlay is active, capture keypress choices [1] or [2]
        if hasattr(self, "cinematic_narrative_overlay") and self.cinematic_narrative_overlay.is_active:
            if self.cinematic_narrative_overlay.handle_event(event):
                return

        # Check for Demon Time & The EYE QTE Void Strike input
        if hasattr(self, "demon_time_system") and hasattr(self, "player") and self.player.sprite:
            player_sp = self.player.sprite
            target_x = player_sp.rect.centerx + 400.0
            target_y = float(player_sp.rect.centery)
            if getattr(self, "_current_boss", None) and self._current_boss.alive():
                target_x = float(self._current_boss.rect.centerx)
                target_y = float(self._current_boss.rect.centery)
            elif len(self.obstacle_group) > 0:
                first_obs = next(iter(self.obstacle_group))
                if hasattr(first_obs, "rect"):
                    target_x = float(first_obs.rect.centerx)
                    target_y = float(first_obs.rect.centery)

            if self.demon_time_system.handle_input(
                event,
                player_x=player_sp.rect.centerx,
                player_y=player_sp.rect.centery,
                target_x=target_x,
                target_y=target_y,
            ):
                return

        # While tutorial overlay is active, capture its input
        if self.tutorial_overlay.is_active:
            self.tutorial_overlay.handle_event(event)
            return

        # While objective overlay is active, delegate event to objective display
        if self.objective_display.is_active:
            dismissed = self.objective_display.handle_event(event)
            if dismissed:
                if hasattr(self, "_current_interacting_npc") and self._current_interacting_npc is not None:
                    if hasattr(self._current_interacting_npc, "trigger_death"):
                        if getattr(self._current_interacting_npc, "play_death_on_interact", False):
                            self._current_interacting_npc.trigger_death()
                    self._current_interacting_npc = None
            return

        # Check for cutscene dialogue advance input
        if self.cutscene_manager.handle_advance_input(event):
            return

        # Check for interaction input (ENTER / X / gamepad btn 6).
        interact_pressed = (
            (event.type == pg.KEYDOWN and event.key in (pg.K_RETURN, pg.K_x)) or
            (event.type == pg.JOYBUTTONDOWN and event.button == 6)
        )
        if interact_pressed:
            for point in self.interaction_group:
                if point.can_interact:
                    eid = getattr(point, "event_id", None)
                    epop = self.popup_scene_manager.get_popup_by_entity(eid) if (hasattr(self, "popup_scene_manager") and eid is not None) else None
                    if epop:
                        if epop.get("enabled", True):
                            self.side_notification.show(
                                epop.get("text", point.text),
                                epop.get("title", point.title),
                                icon=epop.get("icon"),
                                hold=epop.get("hold"),
                                theme=epop.get("theme"),
                            )
                    else:
                        self.side_notification.show(point.text, point.title)
                    self._last_spoken_taunt = {
                        "speaker": point.title,
                        "text": point.text,
                        "timestamp": time.time(),
                        "is_taunt": False,
                    }
                    self._current_interacting_npc = point
                    point.mark_interacted()
                    break
            else:
                # Check NPC group if no interaction point was triggered
                for npc in self.npc_group:
                    if npc.can_interact:
                        # Use get_dialogue() if available for corruption/relic-aware text
                        if hasattr(npc, "get_dialogue"):
                            corruption = (
                                self.corruption_manager.value
                                if hasattr(self, "corruption_manager")
                                else 0.0
                            )
                            relics = (
                                list(self.relic_manager.collected_ids())
                                if hasattr(self, "relic_manager")
                                else []
                            )
                            dialogue_text = npc.get_dialogue(corruption, relics)
                        else:
                            dialogue_text = npc.text

                        eid = getattr(npc, "event_id", None)
                        epop = self.popup_scene_manager.get_popup_by_entity(eid) if (hasattr(self, "popup_scene_manager") and eid is not None) else None
                        if epop:
                            if epop.get("enabled", True):
                                self.side_notification.show(
                                    epop.get("text", dialogue_text),
                                    epop.get("title", npc.title),
                                    icon=epop.get("icon"),
                                    hold=epop.get("hold"),
                                    theme=epop.get("theme"),
                                )
                        else:
                            self.side_notification.show(dialogue_text, npc.title)
                        self._last_spoken_taunt = {
                            "speaker": npc.title,
                            "text": dialogue_text,
                            "timestamp": time.time(),
                            "is_taunt": False,
                        }
                        self._current_interacting_npc = npc
                        npc.mark_interacted()
                        break

        if event.type == pg.KEYDOWN:
            if event.key == pg.K_d:
                self.debug_mode = not self.debug_mode
            elif event.key == pg.K_l:
                from src.game.effects.lightning_effect import LightningEffect
                LightningEffect.get_instance().trigger(duration=1.0)
            elif event.key == pg.K_h:
                self._try_activate_health_relic()
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            slot_r = getattr(self.hud_overlay, "health_relic_slot_rect", None)
            popup_r = getattr(self.hud_overlay, "health_relic_popup_rect", None)
            if (slot_r and slot_r.collidepoint(event.pos)) or (popup_r and popup_r.collidepoint(event.pos)):
                self._try_activate_health_relic()

    def _try_activate_health_relic(self) -> bool:
        """Consume 1 Ruby Elixir charge to restore +60 HP + 1.5s invincibility when HP <= 30%."""
        player_sprite = self.player.sprite if hasattr(self, "player") else None
        if not player_sprite or self._health_relic_charges <= 0:
            return False
        cur_hp = float(getattr(player_sprite, "health", 0.0))
        max_hp = float(getattr(player_sprite, "max_health", 100.0)) or 100.0
        if cur_hp <= 0.0 or cur_hp > max_hp * 0.30:
            return False

        self._health_relic_charges -= 1
        player_sprite._health = min(int(max_hp), int(cur_hp + 60.0))
        player_sprite._invincibility_timer = max(
            float(getattr(player_sprite, "_invincibility_timer", 0.0)), 1.5
        )
        self.hud_overlay.health_relic_charges = self._health_relic_charges
        self.player_ui.current_health = player_sprite.health
        self.player_ui.max_health = player_sprite.max_health
        self.hud_overlay.trigger_heal_showcase()
        VisualEffectManager.spawn_hit_vfx(
            player_sprite.rect.centerx, player_sprite.rect.centery, target_entity=player_sprite
        )
        if self.audio_manager:
            try:
                self.audio_manager.play_sound("reveal", volume=0.65)
            except Exception:
                pass
        return True
    
    # ─────────────────────────────────────────────────────────────────────────
    # Entity Spawning
    # ─────────────────────────────────────────────────────────────────────────
    
    def spawn_enemies(self, current_time: int) -> None:
        """
        Spawn enemy groups based on time and distance-scaled difficulty.
        
        Args:
            current_time: Current game time in milliseconds.
        """
        zone = self._get_spawn_zone()

        # Spawn bats
        if current_time >= self.next_bat_group_time:
            from v3x_zulfiqar_gideon import SettingsManager
            quality = SettingsManager().get("graphics_quality")
            if quality == "low":
                bat_count = 0
            elif quality == "medium":
                bat_count = max(1, randint(self._bat_min_count, self._bat_max_count) // 2)
            else:
                bat_count = randint(self._bat_min_count, self._bat_max_count)
                
            for _ in range(bat_count):
                y_pos = randint(50, self.height // 2)
                x_offset = randint(0, 175)
                
                bat = Enemy(audio_manager=self.audio_manager)
                bat.rect.midleft = (self.width + x_offset, y_pos)
                bat.y_base = y_pos
                self.ambient_group.add(bat)
                
            if bat_count > 0:
                self.audio_manager.play_sound("bats")
            self.next_bat_group_time = current_time + randint(
                self.BAT_GROUP_MIN_DELAY,
                self.BAT_GROUP_MAX_DELAY,
            )
        
        # Spawn skeletons (distance-scaled) — blocked until intro NPC sequence finishes
        active_zones = self._get_active_spawn_zones()
        if self._intro_npc_done and active_zones:
            for active_z in active_zones:
                next_spawn = active_z.get("_next_spawn_time", 0)
                if current_time >= next_spawn:
                    zone_skeletons = sum(
                        1 for sprite in self.obstacle_group
                        if isinstance(sprite, Skeleton) and getattr(sprite, "spawn_zone", None) is active_z
                    )
                    
                    required_kills = active_z.get("required_kills", 0)
                    killed_count = active_z.get("killed_count", 0)
                    
                    if required_kills == 0 or killed_count < required_kills:
                        if zone_skeletons < active_z.get("max_skeletons", 0):
                            self.spawn_skeleton(active_z)
                            delay = active_z.get("delay", 6000)
                            active_z["_next_spawn_time"] = current_time + delay
                            print(f"[SPAWN] Skeleton spawned! "
                                  f"zone='{active_z.get('sprite_root', 'default')}' "
                                  f"alive={zone_skeletons + 1}/{active_z.get('max_skeletons', 0)} "
                                  f"delay={delay}ms "
                                  f"dist={int(self.max_distance_reached)} "
                                  f"kills={killed_count}/{required_kills if required_kills > 0 else 'inf'}")
    
    def spawn_skeleton(self, zone: Optional[dict] = None) -> None:
        """Spawn a new enemy at a random position on the right side of the screen."""
        # Calculate spawn position (off-screen right, but not too far)
        spawn_x = self.width + randint(100, 300)
        spawn_y = self.height - 50  # Same as initial spawn height

        # Get player sprite from GroupSingle
        player_sprite = self.player.sprite
        if player_sprite is None:
            return  # Can't spawn skeleton without player

        # Support zone-level variants list for mixed Damned / Skeleton encounters
        spec: dict = dict(zone) if zone else {}
        variants = zone.get("variants") if zone else None
        if variants:
            total_w = sum(max(1, int(v.get("weight", 1))) for v in variants)
            roll = randint(1, total_w)
            acc = 0
            for v in variants:
                acc += max(1, int(v.get("weight", 1)))
                if roll <= acc:
                    spec.update(v)
                    break

        sprite_root = spec.get("sprite_root")
        behaviour_map = spec.get("behaviour_map")
        tier = spec.get("tier", "minion")
        enemy_type = spec.get("enemy_type", "skeleton")

        if enemy_type in ("dark_ronin", "ronin"):
            from src.game.entities.dark_ronin import DarkRonin
            enemy = DarkRonin(
                x=spawn_x,
                y=spawn_y,
                player=player_sprite,
                audio_manager=self.audio_manager,
            )
            print(f"[SPAWN] Dark Ronin elite spawned! dist={int(self.max_distance_reached)}")
        else:
            is_flying = bool(spec.get("is_flying", False))
            hover_y = spec.get("hover_y")
            if is_flying:
                spawn_y = int(hover_y) if hover_y is not None else randint(280, 410)
            enemy = Skeleton(
                x=spawn_x,
                y=spawn_y,
                player=player_sprite,
                sprite_root=sprite_root,
                behaviour_map=behaviour_map,
                tier=tier,
                custom_scale=spec.get("scale"),
                custom_health=spec.get("health"),
                audio_manager=self.audio_manager,
                spritesheet_path=spec.get("spritesheet_path"),
                sheet_grid=spec.get("sheet_grid"),
                row_map=spec.get("row_map"),
                tint_color=spec.get("tint_color"),
                shadow_outline_color=spec.get("shadow_outline_color"),
                custom_speed=spec.get("speed"),
                explode_on_proximity=bool(spec.get("explode_on_proximity", False)),
                explode_trigger_range=int(spec.get("explode_trigger_range", 85)),
                explode_radius=int(spec.get("explode_radius", 110)),
                explode_damage=float(spec.get("explode_damage", 20.0)),
                is_flying=is_flying,
                hover_y=hover_y,
                enemy_name=spec.get("enemy_name"),
                hitbox_key=HitboxRegistry.skeleton_registry_key(
                    sprite_root=sprite_root,
                    spritesheet_path=spec.get("spritesheet_path"),
                    entity_name=spec.get("enemy_name"),
                    entity_id=spec.get("hitbox_id"),
                ),
            )
        self.obstacle_group.add(enemy)
        if zone is not None:
            setattr(enemy, "spawn_zone", zone)
        self.audio_manager.play_sound(sound_name="skeleton_spawn", volume=0.15)
    
    # ─────────────────────────────────────────────────────────────────────────
    # Background Parallax
    # ─────────────────────────────────────────────────────────────────────────
    
    def update_background(self, scroll_delta: float) -> None:
        """
        Update parallax background positions.
        
        Args:
            scroll_delta: Horizontal scroll amount this frame.
        """
        self.bg_x1 -= scroll_delta
        self.bg_x2 -= scroll_delta
        
        # Wrap background images for infinite scroll, maintaining perfect contiguity
        if scroll_delta > 0:
            if self.bg_x1 <= -self.width:
                self.bg_x1 = self.bg_x2 + self.width
            if self.bg_x2 <= -self.width:
                self.bg_x2 = self.bg_x1 + self.width
        elif scroll_delta < 0:
            if self.bg_x1 >= self.width:
                self.bg_x1 = self.bg_x2 - self.width
            if self.bg_x2 >= self.width:
                self.bg_x2 = self.bg_x1 - self.width
    
    # ─────────────────────────────────────────────────────────────────────────
    # Combat Collision Detection
    # ─────────────────────────────────────────────────────────────────────────
    
    def _handle_combat_collisions(self) -> None:
        """
        Process combat interactions between player and enemies.
        Delegates to CombatSystem.
        """
        self.combat_system.process_combat()

    def reset_player_bound_ratio(self):
        """Reset the player's sprite's right_bound_ratio to the original value."""
        player_sprite = self.player.sprite
        if player_sprite is not None:
            original_ratio = getattr(player_sprite, "_RUN_RIGHT_BOUND_RATIO", 0.65)
            player_sprite.right_bound_ratio = original_ratio

    def _on_entity_died(self, event: EntityDied) -> None:
        """Event handler invoked via EventBus when an entity dies."""
        enemy = event.entity
        soul_reward = event.soul_value

        if event.is_boss:
            # ── Deactivate Boss Arena ─────────────────────────────────
            self._arena_active = False
            self.reset_player_bound_ratio()
            # ─────────────────────────────────────────────────────────

            # ── Dynamic Boss Music Transition ────────────────────────
            self._boss_defeat_count += 1
            next_track = self._get_zone_music_track()
            if self.audio_manager and next_track:
                self._current_bg_music_track = next_track
                self.audio_manager.play_music(next_track, loop=True)
                print(f"[GameState] Boss defeated! Restored zone music track '{next_track}'")
            # ─────────────────────────────────────────────────────────

            if getattr(enemy, "tier", "boss") == "boss":
                if not self._soul_quota_reached:
                    pass
                else:
                    self._level_complete = True
            else:
                self.notification_banner.show(
                    f"VICTORY: {getattr(enemy, 'boss_title', 'Mini-boss').upper()} DEFEATED!",
                    notification="green"
                )

            # Track defeated boss class name & auto-save progress upon boss defeat
            _defeated_cls = type(enemy).__name__
            if _defeated_cls not in self._bosses_defeated:
                self._bosses_defeated.append(_defeated_cls)
            SaveManager.auto_save(self)

            # ── Boss death line & sequence advance (Sub-task 4) ──────────────
            _boss_title: str = getattr(enemy, "boss_title", "")
            _class_name = type(enemy).__name__
            _death_key = self._resolve_boss_story_key(_boss_title, _class_name)
            self.boss_encounter_manager.advance_sequence()

            # Clear active boss & record death line for The Eye live bridge
            self._current_boss = None
            self._current_boss_title = ""
            death_cfg = self.boss_encounter_manager._dialogue_config.get(_death_key, {})
            if death_cfg and death_cfg.get("death_line"):
                self._last_spoken_taunt = {
                    "speaker": _boss_title or _death_key,
                    "text": death_cfg.get("death_line"),
                    "timestamp": time.time(),
                    "is_taunt": False,
                }

            # ── First Boss → Andras intro cutscene after death bark ─────────────
            if (
                _class_name == "BloodZombie"
                and not getattr(self, "_andras_intro_shown", False)
                and hasattr(self, "cinematic_narrative_overlay")
            ):
                self._andras_intro_shown = True
                # Defer The Sight relic drop until the player accepts Andras's offer,
                # so automatic collection cannot interrupt the eye-relic video or choice.
                self._pending_sight_relic = {
                    "relic_id": "the_sight",
                    "corruption_delta": 10.0,
                    "boss_name": "BloodZombie",
                }
                _sprite_path = (
                    getattr(enemy, "_base_path", None)
                    or getattr(enemy, "sprite_root", None)
                    or None
                )
                self.cinematic_narrative_overlay.activate(
                    {
                        "dialogue_text": death_cfg.get("death_line", ""),
                        "speaker_name": _boss_title or _death_key,
                        "avatar_sprite": _sprite_path,
                        "option_1_label": "[SPACE] Continue",
                    },
                    self._on_first_boss_death_complete,
                )
            else:
                self.boss_encounter_manager.on_boss_died(_death_key)
            # ─────────────────────────────────────────────────────────────────

            # ── Relic Drop ───────────────────────────────────────────────────
            # BloodZombie's The Sight is deferred until the player accepts Andras's
            # offer (granted via _grant_bloodzombie_sight). All other bosses keep
            # their normal automatic drop behaviour.
            if _class_name == "BloodZombie" and self._pending_sight_relic is not None:
                pass  # Deferred — emitted on sight acceptance.
            else:
                self._emit_relic_drops(enemy)
            # ─────────────────────────────────────────────────────────────────

            # ── Final Boss → queue FinalBossDefeated after all relics resolve ─
            if self.boss_encounter_manager.is_final_boss(_death_key):
                _class_name_for_evt = type(enemy).__name__
                self.relic_manager.set_final_boss_pending(_class_name_for_evt)
            # ─────────────────────────────────────────────────────────────────

        if soul_reward > 0:
            self.total_souls += soul_reward
            self.player_ui.add_souls(soul_reward)

        zone = event.spawn_zone
        if zone is not None:
            zone["killed_count"] = zone.get("killed_count", 0) + 1
            print(f"[KILL] Enemy from zone killed! "
                  f"kills={zone['killed_count']}/{zone.get('required_kills', 0)} "
                  f"souls+={soul_reward} total={self.player_ui.current_soul_total}")

        self.trigger_manager.set_flag("first_kill")

    def _on_demon_time_boss_defeated(self, boss):
        soul_values = self._soul_harvest_config.get("soul_values", {})

        boss_soul_value = getattr(boss, "soul_value", 0)

        if boss_soul_value == "remaining": 
            remaining = self.player_ui.soul_harvest_target - self.player_ui.current_soul_total
            soul_reward = max(0, remaining)
        
        elif isinstance(boss_soul_value, (int, float)) and boss_soul_value > 0:
            soul_reward = int(boss_soul_value)

        else:
            tier = getattr(boss, "tier", "boss")

            if tier == "boss":
                soul_reward = soul_values.get("final_boss_remaining", 0)

                if soul_reward is True:
                    remaining = self.player_ui.soul_harvest_target - self.player_ui.current_soul_total
                    soul_reward = soul_values.get("elite_boss", 150)
        self.event_bus.emit(EntityDied(
            entity=boss,
            killer=self.player.sprite,
            position=(float(boss.rect.centerx), float(boss.rect.centery)),
            soul_value=soul_reward,
            is_boss=getattr(boss, "is_boss", False),
            tier=getattr(boss, "tier", "boss"),
            spawn_zone=getattr(boss, "spawn_zone", None)
        ))

    def _resolve_boss_story_key(self, title: str, class_name: str) -> str:
        """Resolve renamed Level 1 boss titles to their canonical story/config keys.

        The Root Below renames the GreenMonster encounter to Stone-Root Guardian,
        while its established dialogue and relic key remains Gatekeeper.
        """
        dialogue_keys = set(getattr(self, "_storyline_cfg", {}).get("boss_dialogue", {}))
        relic_keys = set(getattr(self, "_storyline_cfg", {}).get("relic_boss_map", {}))
        valid_keys = dialogue_keys | relic_keys

        stripped_title = title.removeprefix("The ").strip()
        if stripped_title in valid_keys:
            return stripped_title
        if title in valid_keys:
            return title

        class_aliases = {
            "GreenMonster": "Gatekeeper",
        }
        alias = class_aliases.get(class_name)
        if alias in valid_keys:
            return alias
        return class_name

    # ── Cinematic video playback ──────────────────────────────────────

    def _load_cinematic_config(self) -> dict:
        """Load video/audio paths from game_data/cinematic_videos.json."""
        import json

        try:
            with open(os.path.join("game_data", "cinematic_videos.json"), "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _play_cinematic_video(self, key: str, on_complete) -> None:
        """Start fullscreen playback of the configured cinematic (or fail silently)."""
        self._stop_cinematic_video()
        config = self._load_cinematic_config()
        entry = config.get(key, {}) if isinstance(config, dict) else {}
        video_path = entry.get("video")
        audio_path = entry.get("audio")
        if not video_path:
            print(f"[GameState] No video configured for cinematic key '{key}'")
            if on_complete is not None:
                try:
                    on_complete()
                except Exception:
                    pass
            return
        self._video_player = CinematicVideoPlayer(
            (self.width, self.height),
            on_complete=on_complete,
        )
        if not self._video_player.play(video_path, audio_path):
            print(f"[GameState] Failed to start cinematic video '{key}'")
            self._video_player = None
            if on_complete is not None:
                try:
                    on_complete()
                except Exception:
                    pass

    def _stop_cinematic_video(self) -> None:
        """Stop any active cinematic playback and release its resources."""
        if self._video_player is not None:
            self._video_player.stop()
            self._video_player = None

    def _on_ancient_book_video_complete(self) -> None:
        """Ancient Book video finished or was skipped: clear the void and resume."""
        self.in_magic_void = False
        self._stop_cinematic_video()

    def _on_bloodzombie_video_complete(self) -> None:
        """BloodZombie eye-relic video finished or was skipped: show the Andras choice."""
        self.in_magic_void = False
        self._stop_cinematic_video()
        self._show_andras_sight_choice()

    def _grant_bloodzombie_sight(self) -> None:
        """Grant The Sight through the existing relic system (called on acceptance)."""
        pending = self._pending_sight_relic
        if pending is None or self.relic_manager.is_collected("the_sight"):
            self._pending_sight_relic = None
            return
        from src.game.systems.custom_events import RelicDropped

        self.event_bus.emit(
            RelicDropped(
                relic_id=pending["relic_id"],
                corruption_delta=float(pending["corruption_delta"]),
                boss_name=pending.get("boss_name", "BloodZombie"),
            )
        )
        self._pending_sight_relic = None

    def _show_andras_sight_choice(self) -> None:
        """Display the existing Andras offer of The Sight after the eye-relic video."""
        self.in_magic_void = True
        andras_event = {
            "speaker_name": "Andras",
            "avatar_sprite": "assets/Agis",
            "dialogue_text": (
                "An ordinary scythe carried you further than most, Dain. "
                "Yet deeper in Elderwood wait things no farm blade will stop — including guardians who distrust your blood. "
                "Take The Sight before your father's trail disappears."
            ),
            "option_1_label": "[1] Accept The Sight",
            "option_1_buff": {"accept_sight": True},
            "option_2_label": "[2] Refuse His Aid",
            "option_2_buff": {"refuse_sight": True},
        }
        self.cinematic_narrative_overlay.activate(andras_event, self._on_sight_choice_made)

    def _emit_relic_drops(self, enemy) -> None:
        """Emit RelicDropped events for every relic bound to the defeated boss.

        Lookup order:
          1. ``boss_title`` attribute stripped of a leading ``"The "`` prefix
             (handles titles like ``"The Gatekeeper"`` → ``"Gatekeeper"``).
          2. Python class name of the boss instance (e.g. ``"GreenMonster"``).
        """
        from src.game.systems.custom_events import RelicDropped
        relic_boss_map: dict = getattr(self, "_storyline_cfg", {}).get("relic_boss_map", {})
        if not relic_boss_map:
            return

        # Build lookup keys in priority order.
        boss_title: str = getattr(enemy, "boss_title", "")
        class_name = type(enemy).__name__
        story_key = self._resolve_boss_story_key(boss_title, class_name)

        relics: list[dict] = (
            relic_boss_map.get(story_key)
            or relic_boss_map.get(boss_title)
            or relic_boss_map.get(class_name)
            or []
        )

        for relic_entry in relics:
            self.event_bus.emit(RelicDropped(
                relic_id=relic_entry["relic_id"],
                corruption_delta=float(relic_entry["corruption_delta"]),
                boss_name=class_name,
            ))
            print(f"[GameState] RelicDropped emitted: '{relic_entry['relic_id']}' "
                  f"(boss={class_name}, title='{boss_title}')")

    def _on_final_boss_defeated(self, event) -> None:
        """Ask Dain to choose the fate of Andras after all five relics are revealed."""
        if not getattr(self, "cinematic_narrative_overlay", None):
            # Defensive fallback for headless/legacy integrations without the choice UI.
            self.ending_manager.resolve(event)
            return

        choice_event = {
            "dialogue_text": (
                "The five relics are in place. The Ancient Book has shown you how the first "
                "binding was made. Andras waits beneath the Great Tree. The next choice is yours."
            ),
            "speaker_name": "THE ANCIENT BOOK",
            "option_1_label": "Restore the original binding",
            "option_2_label": "Choose another fate",
            "option_1_buff": {"ending_choice": "light"},
            "option_2_buff": {"ending_choice": "continue"},
        }
        self.cinematic_narrative_overlay.activate(
            choice_event,
            lambda selection: self._handle_final_ending_choice(event, selection),
        )

    def _handle_final_ending_choice(self, event, selection: dict) -> None:
        """Resolve the three-way ending choice through two clear two-option prompts."""
        choice = (selection or {}).get("ending_choice")
        if choice == "continue":
            second_choice_event = {
                "dialogue_text": (
                    "The old binding cannot be restored by stone alone. A living custodian "
                    "can take its place — or you can break the prison and release Andras."
                ),
                "speaker_name": "THE ANCIENT BOOK",
                "option_1_label": "Become the Last Warden",
                "option_2_label": "Release Andras",
                "option_1_buff": {"ending_choice": "ambiguous"},
                "option_2_buff": {"ending_choice": "dark"},
            }
            self.cinematic_narrative_overlay.activate(
                second_choice_event,
                lambda final_selection: self._handle_final_ending_choice(event, final_selection),
            )
            return

        if choice in {"light", "ambiguous", "dark"}:
            self.ending_manager.resolve(event, choice)
        else:
            # Unknown or interrupted selection should not strand the player.
            self.ending_manager.resolve(event)

    def _is_boss_active(self) -> bool:
        """Check if any boss is currently active and alive in the scene."""
        return BossManager.is_boss_active(self.obstacle_group)
    
    # ─────────────────────────────────────────────────────────────────────────
    # Main Update Loop
    # ─────────────────────────────────────────────────────────────────────────
    def _write_simulation_report(self) -> None:
        """Delegates simulation report writing to SimulationRunner."""
        self.sim_runner.write_simulation_report()

    @property
    def is_interacting(self) -> bool:
        """Whether player is currently locked in NPC dialogue, cutscene, or Spirit trance."""
        return self.cutscene_manager.is_interacting

    def update(self, dt: float) -> None:
        """
        Main game update tick.
        
        Args:
            dt: Delta time since last update in seconds.
        """

        # Apply 10% slow motion combat speed while cinematic narrative overlay is active
        if hasattr(self, "cinematic_narrative_overlay") and self.cinematic_narrative_overlay.is_active:
            self.cinematic_narrative_overlay.update(dt)
            dt = dt * 0.10
        else:
            try:
                from src.game.services.ai_director_client import AiDirectorClient
                directive = AiDirectorClient.get_active_directive()
                if directive and directive.get("narrative_event") and hasattr(self, "cinematic_narrative_overlay"):
                    evt = directive["narrative_event"]
                    # Clear active event from directive buffer so it only fires once per trigger
                    directive["narrative_event"] = None
                    self.cinematic_narrative_overlay.activate(evt, self._apply_narrative_choice_buff)
            except Exception:
                pass

        # Freeze gameplay while a fullscreen cinematic video is playing.
        if self._video_player is not None and self._video_player.is_playing:
            self._video_player.update(dt)
            return

        # Freeze gameplay while tutorial, objective, or relic reveal overlay is active
        if hasattr(self, "relic_reveal_overlay") and self.relic_reveal_overlay and self.relic_reveal_overlay.is_active:
            self.relic_reveal_overlay.update(dt)
            return

        if self.tutorial_overlay.is_active:
            self.tutorial_overlay.update(dt)
            return

        # Update notification banners (runs independently of gameplay freeze)
        self.notification_banner.update(dt)
        self.side_notification.update(dt)

        # Corruption meter frame update (reserved for future decay mechanics)
        self.corruption_manager.update(dt)

        # Relic Manager — tick pending drop timers and trigger reveals (Sub-task 2)
        self.relic_manager.update(dt)

        # Whisperer System — bark cooldown and threshold polling (Sub-task 3)
        self.whisperer_system.update(dt)

        # Boss Encounter Manager — dialogue phase timer (Sub-task 4)
        self.boss_encounter_manager.update(dt)

        # Boss in-combat taunts — disabled to reduce notification noise.
        # Uncomment the line below to restore periodic boss taunt pop-ups.
        # self._update_boss_combat_taunts(dt)

        # The Eye Live State Observer Heartbeat (The Eye Live Bridge)
        self._eye_heartbeat_frame += 1
        if self._eye_heartbeat_frame % 10 == 0:
            self._emit_the_eye_heartbeat()

        from src.game.systems.item_lore_system import ItemLoreSystem
        ItemLoreSystem.get_instance().update(dt)

        from src.game.effects.lightning_effect import LightningEffect
        LightningEffect.get_instance().update(dt)

        # Apply a cloud-aggregated difficulty recommendation once it's ready
        # (kicked off in _handle_boss_spawn). Fails silently -- if it's not
        # ready or the fetch failed, the boss just keeps its current config.
        if self._pending_difficulty_fetch is not None:
            if self._pending_difficulty_fetch.is_done():
                result = self._pending_difficulty_fetch.result()
                boss = self._pending_difficulty_boss
                if result is not None and boss is not None and hasattr(boss, "apply_config"):
                    boss.apply_config(result)
                    if hasattr(boss, "_max_mana"):
                        boss._mana = boss._max_mana
                self._pending_difficulty_fetch = None
                self._pending_difficulty_boss = None

        current_time = pg.time.get_ticks()
        
        is_cinematic_active = hasattr(self, "cinematic_narrative_overlay") and self.cinematic_narrative_overlay.is_active

        # Enemy spawning
        if not self.is_interacting and not is_cinematic_active:
            self.spawn_enemies(current_time)
        
        # ── Intro & Spirit NPC Sequence Movement Lock ──────────────────────────
        player_sprite = self.player.sprite
        if self.is_interacting or is_cinematic_active:
            player_sprite.can_move = False
            self.bg_scroll_speed = 0
            if is_cinematic_active:
                player_sprite.invulnerable = True
        else:
            # If we had an intro NPC and it finished, unlock skeleton spawning
            if not self._intro_npc_done:
                intro_npcs = [n for n in self.npc_group if getattr(n, "is_intro_npc", False)]
                # Only flip if there ARE intro NPCs and they've all finished dying
                if intro_npcs and all(getattr(n, "is_death_complete", False) for n in intro_npcs):
                    self._intro_npc_done = True
                    print("[INTRO NPC] Sequence complete → Skeletons unlocked")
            player_sprite.can_move = True
            if not self._is_boss_active():
                if player_sprite.direction > 0:
                    self.bg_scroll_speed = self.max_bg_scroll_speed
                elif player_sprite.direction < 0 and self.world_distance > 0:
                    self.bg_scroll_speed = -self.max_bg_scroll_speed
                else:
                    self.bg_scroll_speed = 0.0
            else:
                self.bg_scroll_speed = 0.0

        # ── Boss Arena Boundary Enforcement ──────────────────────────────────
        if self._arena_active:
            if player_sprite.rect.left < 0:
                player_sprite.rect.left = 0
            if player_sprite.rect.right > self.width:
                player_sprite.rect.right = self.width
        # ────────────────────────────────────────────────────────────────────

        # ── Music Playback Safety Guard ──────────────────────────────────────
        # If music channel finishes or stops during active gameplay, auto-restart current sequence track
        if (
            self.audio_manager
            and hasattr(self.audio_manager, "channels")
            and self.audio_manager.channels
            and not self.audio_manager.channels[0].get_busy()
            and not self._soul_quota_reached
            and player_sprite
            and not getattr(player_sprite, "is_dead", False)
        ):
            track = getattr(self, "_current_bg_music_track", None) or "game_loop"
            self.audio_manager.play_music(track, loop=True)
        # ────────────────────────────────────────────────────────────────────

        # Temporal time scale & effective world scroll
        world_scale = self.demon_time_system.get_world_time_scale() if hasattr(self, "demon_time_system") else 1.0
        effective_scroll = self.bg_scroll_speed * world_scale

        # Track travel distance (strictly scaled by effective_scroll to prevent background & prop desynchronization)
        self.world_distance += effective_scroll
        if self.world_distance > self.max_distance_reached:
            self.max_distance_reached = self.world_distance

        # Update world events (distance-triggered) and 4-Zone story/prop/music progression
        self.world_manager.update(self.world_distance)
        self._update_story_zones_and_props()

        # Check level endpoint
        if not self._level_complete and self.world_distance >= self._level_end_distance:
            self._level_complete = True
            popup = self.popup_scene_manager.get_popup("event_level_complete") if hasattr(self, "popup_scene_manager") else None
            if popup:
                if popup.get("enabled", True):
                    self.side_notification.show(
                        popup.get("text", "You have reached the end of this land."),
                        popup.get("title", "Level Complete"),
                        icon=popup.get("icon", "assets/graphics/ui/relic_icon.png"),
                        hold=popup.get("hold", 9.0),
                        theme=popup.get("theme", "gothic_gold"),
                    )
            else:
                self.side_notification.show(
                    "You have reached the end of this land. "
                    "The undead have been pushed back... for now. "
                    "Well fought, warrior!",
                    "Level Complete",
                )
            next_path = self.level_data.get("next_level") if isinstance(self.level_data, dict) else None
            if next_path and os.path.exists(next_path):
                os.environ["GAME_LEVEL_PATH"] = os.path.abspath(next_path)
                try:
                    self.manager.set(GameState(self.manager))
                except Exception:
                    pass
            elif next_path:
                print(f"[WARN] next_level '{next_path}' not found; staying on current state.")
        
        # Dynamically evaluate solid ground prop surfaces for Player and Obstacles/Enemies
        player_world_x = player_sprite.rect.centerx + self.world_distance
        foot_span = max(10.0, float(player_sprite.rect.width) * 0.25)
        p_ground = self.environment_manager.get_ground_y_at(
            (player_world_x - foot_span, player_world_x + foot_span),
            current_y=float(player_sprite.rect.bottom)
        )
        player_sprite.set_ground_y(int(p_ground) if p_ground is not None else None)

        for enemy in self.obstacle_group:
            raw_wx = getattr(enemy, "world_x", None)
            e_world_x = float(raw_wx) if raw_wx is not None else float(enemy.rect.centerx + self.world_distance)
            e_ground = self.environment_manager.get_ground_y_at(
                e_world_x,
                current_y=float(enemy.rect.bottom) if hasattr(enemy, "rect") else None
            )
            if hasattr(enemy, "set_ground_y"):
                enemy.set_ground_y(int(e_ground) if e_ground is not None else None)

        # Update systems
        self.environment_manager.update((dt / 1000.0) * world_scale, float(effective_scroll * 60.0))
        self.update_background(effective_scroll)
        self.hud_overlay.update(dt)
        self.player.update()
        if not self.is_interacting:
            self.combat_system.check_environmental_hazards()
            if player_sprite and hasattr(player_sprite, "rect"):
                active_enemies_list = [
                    (id(e), e.rect, bool(getattr(e, "alive", True) and getattr(e, "_health", 1.0) > 0))
                    for e in self.obstacle_group.sprites()
                ]
                p_facing_left = getattr(player_sprite, "facing_left", False)
                SquadCoordinator.get_instance().update_squad_roles(active_enemies_list, player_sprite.rect, p_facing_left)

            # Enemies and combat slow down during Demon Time (0.15x)!
            enemy_dt = dt * (self.demon_time_system.get_enemy_time_scale() if hasattr(self, "demon_time_system") else 1.0)
            self.obstacle_group.update(enemy_dt, effective_scroll)

        # Demon Time System & The Sight update
        if hasattr(self, "demon_time_system"):
            if not self.demon_time_system.is_unlocked and hasattr(self, "relic_manager"):
                if self.relic_manager.is_collected("the_sight") or self.relic_manager.is_collected("the_eye"):
                    self.demon_time_system.unlock()
                    if hasattr(self, "side_notification") and self.side_notification:
                        dt_popup = self.popup_scene_manager.get_popup("event_demon_time_unlocked") if hasattr(self, "popup_scene_manager") else None
                        if dt_popup:
                            if dt_popup.get("enabled", True):
                                self.side_notification.show(
                                    dt_popup.get("text", "Press [V] to pierce the veil of time and reveal hidden paths across Elderwood."),
                                    dt_popup.get("title", "THE SIGHT AWAKENS"),
                                    icon=dt_popup.get("icon", "assets/graphics/eye monster single frame.png"),
                                    hold=dt_popup.get("hold", 7.5),
                                    theme=dt_popup.get("theme", "arcane_void"),
                                )
                        else:
                            self.side_notification.show(
                                "Press [V] to pierce the veil of time and reveal hidden paths across Elderwood.",
                                "THE SIGHT AWAKENS",
                            )

            p_face_right = not getattr(player_sprite, "facing_left", False) if player_sprite else True
            px = player_sprite.rect.centerx if player_sprite else 0.0
            py = player_sprite.rect.centery if player_sprite else 0.0
            self.demon_time_system.update(
                dt / 1000.0,
                player_x=px,
                player_y=py,
                facing_right=p_face_right,
                enemies=list(self.obstacle_group),
                boss=getattr(self, "_current_boss", None),
            )

        self.ambient_group.update(dt * world_scale, effective_scroll)
        self.interaction_group.update(dt, effective_scroll)
        VisualEffectManager.update(dt * world_scale, int(effective_scroll))
        self.particle_manager.update((dt / 1000.0) * world_scale, float(effective_scroll))
        if self.player.sprite:
            self.camera.follow(self.player.sprite.rect, dt / 1000.0)
        self.camera.update(dt / 1000.0)
        self.trippy_zoom.update(dt / 1000.0)  # dt is in ms, effect expects seconds

        # Automated Simulation Tracking
        if getattr(self, "_is_simulating", False):
            self.sim_runner.update_simulation(dt)

        # Clean Camera Zoom & Focus during cutscene phases (delegated to CutsceneManager)
        self.cutscene_manager.update(dt)
        for npc in self.npc_group:
            is_intro_walking = (
                getattr(npc, "is_intro_npc", False)
                and getattr(npc, "is_walking", False)
            )
            if is_intro_walking and hasattr(npc, "world_x"):
                # Move NPC in world space so its movement is physically bound to the scrolling ground tiles
                delta_seconds = (dt / 1000.0) * world_scale
                curr_world_x = getattr(npc, "world_x")
                new_world_x = curr_world_x + getattr(npc, "walk_speed", -150.0) * delta_seconds
                setattr(npc, "world_x", new_world_x)
                npc.rect.x = int(new_world_x - self.world_distance)
                npc.update(dt * world_scale, scroll_speed=0)
            elif hasattr(npc, "world_x"):
                npc.rect.x = int(getattr(npc, "world_x") - self.world_distance)
                npc.update(dt * world_scale, scroll_speed=0)
            else:
                npc.update(dt * world_scale, scroll_speed=effective_scroll)

        # Player fall off-screen (trigger proper game-over death transition)
        if player_sprite.rect.top > self.height + 200 and not getattr(player_sprite, "is_dead", False):
            print("[FALL DEATH] Player fell off the world grid — triggering game-over transition.")
            player_sprite.take_damage(99999)

        # Enemy fall off-screen (reap soul award & remove from memory)
        soul_values = self._soul_harvest_config.get("soul_values", {})
        for enemy in list(self.obstacle_group):
            if enemy.rect.top > self.height + 200:
                tier = getattr(enemy, "tier", "minion")
                soul_reward = soul_values.get(f"skeleton_{tier}", soul_values.get("skeleton_minion", 5))
                self.event_bus.emit(EntityDied(
                    entity=enemy,
                    killer=None,
                    position=(float(enemy.rect.centerx), float(enemy.rect.centery)),
                    soul_value=soul_reward,
                    is_boss=getattr(enemy, "is_boss", False),
                    tier=tier,
                    spawn_zone=getattr(enemy, "spawn_zone", None)
                ))
                print(f"[FALL KILL] Enemy {enemy} fell off world grid — reaped +{soul_reward} souls and removed from memory.")
                enemy.kill()

        # Check proximity for interaction points
        for point in self.interaction_group:
            point.check_proximity(player_sprite.rect)

        # Check proximity for NPCs
        min_magic_book_dist = 9999.0
        for npc in self.npc_group:
            npc.check_proximity(player_sprite.rect)
            # Only darken towards book if it is still alive and hasn't been triggered yet
            if getattr(npc, "is_magic_book", False) and not getattr(npc, "_interacted", True) and getattr(npc, "visible", True):
                dx = abs(npc.rect.centerx - player_sprite.rect.centerx)
                dy = abs(npc.rect.centery - player_sprite.rect.centery)
                min_magic_book_dist = min(min_magic_book_dist, (dx * dx + dy * dy) ** 0.5)
                
        # Only use distance darkening if we are NOT in the full void (void overrides)
        if not getattr(self, "in_magic_void", False):
            self.magic_book_dist = min_magic_book_dist

        for npc in self.npc_group:
            if getattr(npc, "trigger_cinematic_now", False):
                npc.trigger_cinematic_now = False
                if hasattr(self, "cinematic_narrative_overlay"):
                    if getattr(npc, "is_magic_book", False):
                        # ── The Magic Book: Ancient Book cinematic video ──
                        self.in_magic_void = True  # Screen void darkness
                        npc.kill()  # Despawn book entity from the world
                        self._play_cinematic_video(
                            "ancient_book",
                            self._on_ancient_book_video_complete,
                        )
                        # ─────────────────────────────────────────────────────
                    else:
                        # Regular Andras encounter (or old intro fallback)
                        pact_event = {
                            "speaker_name": npc.title,
                            "avatar_sprite": "assets/Agis",
                            "dialogue_text": npc.text,
                            "option_1_label": "[1] Submit to the Void",
                            "option_1_buff": {"trigger_transformation": True},
                            "option_2_label": "[2] Resist the Darkness",
                            "option_2_buff": {"kill_player": True}
                        }
                        self.cinematic_narrative_overlay.activate(pact_event, self._on_pact_choice)
                        self._andras_npc_ref = npc

        # Check first encounter flag when any enemy is in scene
        if not getattr(self, "_first_encounter_flagged", False) and len(self.obstacle_group) > 0:
            self._first_encounter_flagged = True
            self.trigger_manager.set_flag("first_encounter")

        # Check time/flag triggers
        elapsed = (current_time - self._game_start_ticks) / 1000.0
        self.trigger_manager.update(elapsed)
        pending = self.trigger_manager.get_pending()
        if pending:
            p_flag = getattr(pending, "flag", None)
            flag_popup = None
            if hasattr(self, "popup_scene_manager"):
                if p_flag:
                    flag_popup = self.popup_scene_manager.get_popup_by_flag(p_flag)
                if not flag_popup:
                    title_lower = getattr(pending, "title", "").lower()
                    text_lower = getattr(pending, "text", "").lower()
                    if "encounter" in title_lower or "encounter" in text_lower:
                        flag_popup = self.popup_scene_manager.get_popup("event_first_encounter")
                    elif "kill" in title_lower or "kill" in text_lower or "blood" in title_lower:
                        flag_popup = self.popup_scene_manager.get_popup("event_first_kill")

            if flag_popup:
                if flag_popup.get("enabled", True):
                    self.side_notification.show(
                        flag_popup.get("text", pending.text),
                        flag_popup.get("title", pending.title),
                        icon=flag_popup.get("icon", getattr(pending, "icon_path", None)),
                        hold=flag_popup.get("hold", 5.5),
                        theme=flag_popup.get("theme", "blood_bone"),
                    )
            else:
                icon_path = getattr(pending, "icon_path", None)
                self.side_notification.show(pending.text, pending.title, icon=icon_path)

            if self.audio_manager and hasattr(self.audio_manager, "play_sound"):
                self.audio_manager.play_sound("reveal")
        
        # Sync UI with player state
        self.player_ui.current_health = player_sprite.health
        self.player_ui.max_health = player_sprite.max_health
        self.hud_overlay.health_relic_charges = getattr(self, "_health_relic_charges", 3)
        self.player_ui.distance = self.max_distance_reached
        self.player_ui.current_mana = player_sprite.mana
        self.player_ui.max_mana = player_sprite.max_mana
        self.player_ui.current_stamina = player_sprite.stamina
        self.player_ui.max_stamina = player_sprite.max_stamina
        
        # Combat resolution
        self._handle_combat_collisions()
        
        # State transitions
        self._check_game_over()

        if self._is_simulating:
            self._sim_log_counter += 1
            
            if getattr(self, "_sim_type", "level") == "wave":
                # Track dynamic spawned skeletons (enemies)
                for obstacle in self.obstacle_group:
                    if isinstance(obstacle, Skeleton) and not getattr(obstacle, "is_boss", False):
                        if not getattr(obstacle, "_sim_tracked", False):
                            setattr(obstacle, "_sim_tracked", True)
                            enemy_id = len(self._simulation_wave_enemies) + 1
                            setattr(obstacle, "_sim_id", enemy_id)
                            self._simulation_wave_enemies.append({
                                "id": enemy_id,
                                "type": "skeleton",
                                "spawn_distance": float(self.world_distance),
                                "initial_x": obstacle.rect.x,
                                "initial_y": obstacle.rect.y,
                                "first_physical_collision": None,
                                "positions": []
                            })
                            print(f"[SIM] Dynamic enemy #{enemy_id} (Skeleton) SPAWNED at world_dist={self.world_distance:.0f} screen=({obstacle.rect.x},{obstacle.rect.y})")
                
                # Update positions and collisions for tracked wave enemies
                for obstacle in self.obstacle_group:
                    if isinstance(obstacle, Skeleton) and getattr(obstacle, "_sim_tracked", False):
                        enemy_id = getattr(obstacle, "_sim_id")
                        enemy_data = self._simulation_wave_enemies[enemy_id - 1]
                        
                        if enemy_data["first_physical_collision"] is None:
                            if player_sprite.rect.colliderect(obstacle.rect):
                                enemy_data["first_physical_collision"] = {
                                    "world_distance": float(self.world_distance),
                                    "screen_x": obstacle.rect.x,
                                    "screen_y": obstacle.rect.y
                                }
                                print(f"[SIM] Dynamic enemy #{enemy_id} (Skeleton) PHYSICAL COLLISION at world_dist={self.world_distance:.0f}")
                        
                        enemy_data["positions"].append((obstacle.rect.x, obstacle.rect.y))
                
                # Real-time frame logging for wave mode
                active_enemies = [
                    f"#{getattr(s, '_sim_id')}@({s.rect.x},{s.rect.y})"
                    for s in self.obstacle_group
                    if isinstance(s, Skeleton) and getattr(s, "_sim_tracked", False)
                ]
                print(f"[SIM] frame={self._sim_log_counter} dist={self.world_distance:.0f} player@({player_sprite.rect.x},{player_sprite.rect.y}) | {' '.join(active_enemies)}")
            
            else:
                # 1. Track any NPCs and Bosses currently in the scene
                sim_targets = []
                for npc in self.npc_group:
                    eid = getattr(npc, "event_id", None)
                    if eid is not None:
                        sim_targets.append((npc, "npc"))
                for obstacle in self.obstacle_group:
                    if getattr(obstacle, "is_boss", False):
                        eid = getattr(obstacle, "event_id", None)
                        if eid is not None:
                            sim_targets.append((obstacle, "boss"))

                for target, ttype in sim_targets:
                    eid = getattr(target, "event_id")
                    if eid not in self._simulation_npcs:
                        self._simulation_npcs[eid] = {
                            "id": eid,
                            "type": ttype if ttype == "boss" else ("wizard" if target.__class__.__name__ == "WizardNPC" else "generic"),
                            "title": getattr(target, "title" if ttype == "npc" else "boss_title", "Entity"),
                            "spawn_distance": self.world_distance,
                            "actual_scale": float(getattr(target, "scale", 1.0)),
                            "actual_radius": float(getattr(target, "proximity_radius", 160.0)),
                            "actual_width": target.image.get_width() if target.image else 0,
                            "actual_height": target.image.get_height() if target.image else 0,
                            "initial_x": target.rect.x,
                            "initial_y": target.rect.y,
                            "world_x": getattr(target, "world_x", None),
                            "positions": [],
                            "first_physical_collision": None,
                            "first_proximity_collision": None
                        }
                        # Log spawn event
                        print(f"[SIM] NPC #{eid} '{self._simulation_npcs[eid]['title']}' SPAWNED "
                              f"at world_dist={self.world_distance:.0f} "
                              f"screen=({target.rect.x},{target.rect.y}) "
                              f"scale={self._simulation_npcs[eid]['actual_scale']} "
                              f"radius={self._simulation_npcs[eid]['actual_radius']} "
                              f"img={self._simulation_npcs[eid]['actual_width']}x"
                              f"{self._simulation_npcs[eid]['actual_height']}")
                    
                    # Track collisions in real-time
                    sim_npc = self._simulation_npcs[eid]
                    if sim_npc["first_physical_collision"] is None:
                        if player_sprite.rect.colliderect(target.rect):
                            event_dist = float(getattr(target, "event_distance", 0.0))
                            sim_npc["first_physical_collision"] = {
                                "world_distance": float(self.world_distance),
                                "trigger_distance": event_dist,
                                "delta": float(self.world_distance - event_dist)
                            }
                            print(f"[SIM] NPC #{eid} '{sim_npc['title']}' PHYSICAL COLLISION at world_dist={self.world_distance:.0f} (delta={self.world_distance - event_dist:.0f})")
                    
                    if sim_npc["first_proximity_collision"] is None:
                        if ttype == "npc" and getattr(target, "_in_range", False):
                            event_dist = float(getattr(target, "event_distance", 0.0))
                            sim_npc["first_proximity_collision"] = {
                                "world_distance": float(self.world_distance),
                                "trigger_distance": event_dist,
                                "delta": float(self.world_distance - event_dist)
                            }
                            print(f"[SIM] NPC #{eid} '{sim_npc['title']}' PROXIMITY COLLISION at world_dist={self.world_distance:.0f} (delta={self.world_distance - event_dist:.0f})")
                    
                    # Append coordinate history
                    self._simulation_npcs[eid]["positions"].append((target.rect.x, target.rect.y))
                
                # Real-time log every frame
                npc_info = []
                for target, ttype in sim_targets:
                    eid = getattr(target, "event_id")
                    npc_info.append(f"#{eid}@({target.rect.x},{target.rect.y})")
                print(f"[SIM] frame={self._sim_log_counter} dist={self.world_distance:.0f} player@({player_sprite.rect.x},{player_sprite.rect.y}) | {' '.join(npc_info)}")

                # 2. Check for early exit condition:
                # If we have expected NPCs in range, and all triggered expected NPCs have spawned and are off-screen or dead:
                triggered_expected_eids = [
                    eid for eid, exp in self._simulation_expected_npcs.items()
                    if exp["distance"] <= self.world_distance
                ]
                if triggered_expected_eids:
                    all_spawned = all(eid in self._simulation_npcs for eid in triggered_expected_eids)
                    all_offscreen = False
                    if all_spawned:
                        all_offscreen = True
                        for npc in self.npc_group:
                            eid = getattr(npc, "event_id", None)
                            if eid in triggered_expected_eids:
                                if npc.rect.right >= 0:
                                    all_offscreen = False
                                    break
                        if all_offscreen:
                            for obstacle in self.obstacle_group:
                                eid = getattr(obstacle, "event_id", None)
                                if eid in triggered_expected_eids:
                                    if getattr(obstacle, "is_boss", False):
                                        state = getattr(obstacle, "state", None)
                                        if state != SkeletonState.DEATH and getattr(obstacle, "_health", 0) > 0:
                                            all_offscreen = False
                                            break
                    if all_spawned and all_offscreen:
                        self._write_simulation_report()
                        pg.quit()
                        exit(0)

            # 3. Safety timeout check
            self._simulation_timer += dt
            if self._simulation_timer >= self._simulation_duration * 1000:
                self._write_simulation_report()
                pg.quit()
                exit(0)
                
        # ─────────────────────────────────────────────────────────────────────
        # Telemetry Tracking & Logging System
        # ─────────────────────────────────────────────────────────────────────
        if self.tracker.enabled:
            self.tracker.last_world_distance = self.world_distance
            if getattr(self.tracker, "damage_logged_this_frame", False):
                self._logged_damage_this_tick = True
                self.tracker.damage_logged_this_frame = False
                
            # 1. Update FPS clock
            self._fps_clock.tick()
            fps = self._fps_clock.get_fps()
            
            # 2. Check player state change & boss state transitions
            active_boss = BossManager.get_active_boss(self.obstacle_group)
            if active_boss:
                curr_b_state = getattr(getattr(active_boss, "state", None), "name", "").lower() or str(getattr(active_boss, "state", "")).lower()
                if self._prev_boss_state != curr_b_state:
                    if self._prev_boss_state is not None:
                        self.tracker.log_event("boss_state_changed", {
                            "old_state": self._prev_boss_state,
                            "new_state": curr_b_state,
                            "new": curr_b_state,
                            "boss_class": active_boss.__class__.__name__
                        })
                    self._prev_boss_state = curr_b_state
            else:
                self._prev_boss_state = None

            # 3. Periodic frame sampling
            sample_n = self.tracker.config["sample_every_n_frames"]
            if self._frame_count % sample_n == 0:
                self.tracker.sample_frame(
                    frame=self._frame_count,
                    dt=dt,
                    fps=fps,
                    game_state_name=self.__class__.__name__,
                    player=player_sprite,
                    boss=active_boss,
                    world_distance=self.world_distance
                )
                
        self._frame_count += 1
    
    # ─────────────────────────────────────────────────────────────────────────
    # Rendering
    # ─────────────────────────────────────────────────────────────────────────
    
    def _on_pact_choice(self, buff_data: dict) -> None:
        if buff_data.get("trigger_transformation"):
            # Trigger SpaceExplosion over Andras when accepted
            from src.game.effects.vfx_manager import VisualEffectManager
            if hasattr(self, "_andras_npc_ref") and self._andras_npc_ref:
                npc = self._andras_npc_ref
                VisualEffectManager.spawn_hit_vfx(
                    x=npc.rect.centerx,
                    y=npc.rect.centery,
                    vfx_type="space_explosion",
                    scale=3.0
                )
                npc.kill() # Disappear
                self._andras_npc_ref = None
            
            # Revive the player and grant them the demonic power in-place!
            player_sprite = self.player.sprite
            if player_sprite:
                player_sprite.max_health = 200
                player_sprite._health = 200
                player_sprite.is_dead = False
                player_sprite.is_enhanced = True
                player_sprite.set_state(PlayerState.IDLE, force=True)
                player_sprite.can_move = True
                player_sprite._invincibility_duration = 2.0
                player_sprite._invincibility_timer = 0.0
                
                # Dark transformation burst on the player
                VisualEffectManager.spawn_hit_vfx(
                    x=player_sprite.rect.centerx,
                    y=player_sprite.rect.centery,
                    vfx_type="space_explosion",
                    scale=4.0
                )
                
            self._game_over_start_time = None
            self._demonic_pact_offered = True
            self._death_auto_saved = False
            
        elif buff_data.get("kill_player"):
            self._pact_rejected = True
            
        if buff_data.get("clear_magic_void"):
            self.in_magic_void = False

        # ── Book Ponder: Player wonders about the demon ──────────────────
        if buff_data.get("book_ponder"):
            # Delayed player reflection after the Andras book encounter
            bp_popup = self.popup_scene_manager.get_popup("event_book_ponder") if hasattr(self, "popup_scene_manager") else None
            if bp_popup:
                if bp_popup.get("enabled", True):
                    self.side_notification.show(
                        bp_popup.get("text", "What does this demon want with me...?"),
                        bp_popup.get("title", "The Runner Wonders"),
                        icon=bp_popup.get("icon", "assets/graphics/UI/PNG/Exclamation_Yellow.png"),
                        hold=bp_popup.get("hold", 6.0),
                        theme=bp_popup.get("theme", "grimoire_leather"),
                    )
            else:
                self.side_notification.show(
                    "What does this demon want with me...?",
                    "The Runner Wonders",
                    icon="assets/graphics/UI/PNG/Exclamation_Yellow.png",
                    hold=6.0,
                )
        # ─────────────────────────────────────────────────────────────────

    def _on_first_boss_death_complete(self, buff_data: dict) -> None:
        """After Boss 1 falls, play the eye-relic cinematic, then offer The Sight."""
        self.in_magic_void = True
        self._play_cinematic_video(
            "bloodzombie_eye_relic",
            self._on_bloodzombie_video_complete,
        )

    def _on_sight_choice_made(self, buff_data: dict) -> None:
        """Handle the player's response to Andras's offer of The Sight."""
        if buff_data.get("accept_sight") or buff_data.get("accept_eye"):
            # Grant The Sight through the existing relic system (corruption + Demon Time
            # are applied once by the relic manager). Do not show a second relic cinematic.
            self._grant_bloodzombie_sight()
            self.in_magic_void = False
        else:
            self.in_magic_void = True
            refuse_event = {
                "speaker_name": "DAIN",
                "dialogue_text": (
                    "I don't need borrowed strength to find my father. "
                    "Whatever rests beneath Elderwood can stay buried."
                ),
                "option_1_label": "[SPACE] Continue",
                "option_1_buff": {"refuse_complete": True},
            }
            self.cinematic_narrative_overlay.activate(refuse_event, self._on_refuse_complete)

    def _on_refuse_complete(self, buff_data: dict) -> None:
        """After the player's refusal cutscene, clear the void and resume gameplay."""
        self.in_magic_void = False

    def _show_sight_binding_ritual(self) -> None:
        """Book opens to reveal how The Sight strengthens perception and deepens connection."""
        # Corruption for The Sight is applied once by the relic manager on collection
        # (see _grant_bloodzombie_sight); do not add it here again.
        ritual_event = {
            "is_book_ritual": True,
            "book_image_path": "assets/graphics/Magic Books interface/book interface7.png",
            "speaker_name": "THE ANCIENT BOOK",
            "runic_text": "— THE SIGHT —",
            "dialogue_text": (
                "Press [V] when danger closes in. "
                "Hidden trails and fractures in time now sharpen before you — "
                "binding your breath one step closer to the Great Tree."
            ),
            "option_1_label": "[SPACE] Continue",
            "option_1_buff": {"binding_complete": True},
            "duration": 5.0,
        }
        self.cinematic_narrative_overlay.activate(ritual_event, self._on_binding_complete)

    def _on_binding_complete(self, buff_data: dict) -> None:
        """After the binding ritual, clear the void and resume gameplay."""
        self.in_magic_void = False

    def _check_game_over(self) -> None:
        """Check if game over conditions are met and handle transition."""
        player = self.player.sprite

        # Auto-save current position & progress the moment the player dies so
        # they can close the game and press CONTINUE to resume from this spot.
        if player.is_dead and not self._death_auto_saved:
            self._death_auto_saved = True
            SaveManager.auto_save(self)
        
        # Demonic Pact Injection
        if player.is_dead and not getattr(self, "_demonic_pact_offered", False):
            self._demonic_pact_offered = True
            
            pact_event = {
                "speaker_name": "Andras",
                "avatar_sprite": "assets/Agis",
                "dialogue_text": "Ordinary grit brought you this far, Dain, yet it will not carry you to your father alone. Take what the binding offers.",
                "option_1_label": "[1] Accept the Power",
                "option_1_buff": {"trigger_transformation": True},
                "option_2_label": "[2] Refuse and Fall",
                "option_2_buff": {"kill_player": True}
            }
            
            self.cinematic_narrative_overlay.activate(pact_event, self._on_pact_choice)
            return

        # Normal game over sequence, only triggered if pact was rejected
        if player.is_dead and getattr(self, "_pact_rejected", False) and self._game_over_start_time is None:
            self._game_over_start_time = pg.time.get_ticks()
        
        # Wait for the game over delay before transitioning
        if (self._game_over_start_time is not None and 
            pg.time.get_ticks() - self._game_over_start_time >= self._GAME_OVER_DELAY_MS):
            print("Game Over!")
            self._game_over_start_time = None
            self._death_auto_saved = False
            player.reset()
    
    def draw(self, surface: pg.Surface) -> None:
        """
        Render the game state.
        """
        if self.trippy_zoom.is_active:
            target = self.trippy_zoom.buffer
        else:
            target = surface

        # ── Interleaved Depth Background & Parallax Layers ─────────────────────
        # 1. Draw Layer 1 (Sky & Far Parallax) and Layer 1 Bats (if any)
        self.environment_manager.draw(target, cam_x=self.world_distance, max_layer=1, clear_bg=True)
        for amb in self.ambient_group:
            if getattr(amb, "bg_layer_depth", 4) <= 1:
                amb.draw(target)

        # 2. Draw Layer 2 (Mid-Background) and Layer 2 Bats (behind L2/L3 terrain)
        self.environment_manager.draw(target, cam_x=self.world_distance, min_layer=2, max_layer=2, clear_bg=False)
        for amb in sorted(self.ambient_group, key=lambda a: getattr(a, 'depth_scale_factor', 1.0)):
            if getattr(amb, "bg_layer_depth", 4) == 2:
                amb.draw(target)

        # 3. Draw Layer 3 (Ground & Terrain) and Layer 3 Bats (behind ground/terrain)
        self.environment_manager.draw(target, cam_x=self.world_distance, min_layer=3, max_layer=3, clear_bg=False)
        for amb in sorted(self.ambient_group, key=lambda a: getattr(a, 'depth_scale_factor', 1.0)):
            if getattr(amb, "bg_layer_depth", 4) == 3:
                amb.draw(target)

        # 4. Draw Layers 4-6 (Background Props, Objects, Road, behind player)
        self.environment_manager.draw(target, cam_x=self.world_distance, min_layer=4, max_layer=6, clear_bg=False, foreground_pass=False)
        
        # UI layer
        self.hud_overlay.draw_world_ui(target)

        # ── Ground Shadows (Rendered directly onto ground plane before entities) ──
        # 1. Airborne ambient creatures (Bats - shadows projected onto ground)
        for ambient in self.ambient_group:
            amb_wx = ambient.rect.centerx + self.world_distance
            amb_ground = self.environment_manager.get_ground_y_at(amb_wx)
            ShadowRenderer.render_entity_shadow(target, ambient, amb_ground)

        # 2. NPCs (intro NPC, shopkeeper, spirit, gatekeeper, etc.)
        for npc in self.npc_group:
            # For floating Spirit of the Scythe (eyeball), project shadow down to terrain
            if getattr(npc, "is_spirit_of_scythe", False):
                npc_wx = npc.rect.centerx + self.world_distance
                npc_ground = self.environment_manager.get_ground_y_at(npc_wx)
            # For Sky-Fall Gatekeeper while falling from the sky in Phase 1
            elif getattr(npc, "is_sky_fall_npc", False) and getattr(npc, "_sky_fall_phase", 0) == 1:
                npc_wx = npc.rect.centerx + self.world_distance
                npc_ground = self.environment_manager.get_ground_y_at(npc_wx)
            else:
                npc_ground = None

            ShadowRenderer.render_entity_shadow(target, npc, npc_ground)

        # 3. Enemies / Obstacles (Skeletons, Bosses, etc.)
        for enemy in self.obstacle_group:
            raw_wx = getattr(enemy, "world_x", None)
            e_wx = float(raw_wx) if raw_wx is not None else float(enemy.rect.centerx + self.world_distance)
            e_ground = getattr(enemy, "_ground_y", None)
            if e_ground is None:
                e_ground = self.environment_manager.get_ground_y_at(e_wx)
            ShadowRenderer.render_entity_shadow(target, enemy, e_ground)

        # 4. Player
        if self.player.sprite:
            player_sprite = self.player.sprite
            p_wx = player_sprite.rect.centerx + self.world_distance
            p_ground = getattr(player_sprite, "_ground_y", None)
            if p_ground is None:
                p_ground = self.environment_manager.get_ground_y_at(p_wx)
            ShadowRenderer.render_entity_shadow(target, player_sprite, p_ground)

        # ── Character Sprites & Entities ─────────────────────────────────────
        # NPCs
        for npc in self.npc_group:
            npc.draw(target)

        # Interaction point prompts ("Talk" indicators)
        for point in self.interaction_group:
            point.draw(target)

        # Ambient creatures (Foreground bats: bg_layer_depth >= 4)
        for ambient in sorted(self.ambient_group, key=lambda a: getattr(a, 'depth_scale_factor', 1.0)):
            if getattr(ambient, "bg_layer_depth", 4) >= 4:
                ambient.draw(target)

        # ── Combat Z-Layering: Player vs Enemies & Bosses ────────────────────
        # - Regular enemies receive a persistent random front/back layer so slices
        #   appear both over and behind the player.
        # - Bosses draw IN FRONT of the player by default (so boss slashes land
        #   over the player), EXCEPT when the player is attacking — then the
        #   player draws OVER the boss so player hits cut across the boss!
        player_sprite = self.player.sprite
        player_attacking = bool(player_sprite and getattr(player_sprite, "is_attacking", False))
        behind_enemies = []
        front_enemies = []
        for enemy in self.obstacle_group:
            if getattr(enemy, "is_boss", False):
                if player_attacking:
                    behind_enemies.append(enemy)
                else:
                    front_enemies.append(enemy)
            else:
                z_pref = getattr(enemy, "_combat_z_pref", None)
                if z_pref is None:
                    z_pref = "front" if randint(0, 1) == 1 else "back"
                    setattr(enemy, "_combat_z_pref", z_pref)
                if z_pref == "back":
                    behind_enemies.append(enemy)
                else:
                    front_enemies.append(enemy)

        for enemy in behind_enemies:
            enemy.draw(target)

        if player_sprite:
            player_sprite.draw(target)

        for enemy in front_enemies:
            enemy.draw(target)

        # The EYE familiar companion & Demon Time projectiles
        if hasattr(self, "demon_time_system"):
            self.demon_time_system.draw(target, 0.0)

        # 5. Foreground Environment Pass (Props in front of player & Layers 7+)
        self.environment_manager.draw(target, cam_x=self.world_distance, min_layer=7, clear_bg=False, foreground_pass=True)
            
        # Hit Visual Effects
        VisualEffectManager.draw(target)
        self.particle_manager.draw(target)
        
        # Debug visualization
        if self.debug_mode:
            self._draw_debug_info(target)

        # Boss Health Bar overlay
        self.hud_overlay.draw_boss_health_bar(target, self.obstacle_group)

        # ── Apply Engine Camera ──────────────────────────────────────────────
        target = self.camera.apply(target)

        # ── Apply Clean Camera Zoom & Focus ──────────────────────────────────
        if self.clean_camera_zoom.is_active:
            self.clean_camera_zoom.apply(target, target)

        # ── Apply trippy zoom post-processing ──────────────────────────────
        if self.trippy_zoom.is_active:
            result = self.trippy_zoom.apply(target)
            surface.blit(result, (0, 0))
            
        # ── Magic Book Darkness ──
        if getattr(self, "in_magic_void", False):
            surface.fill((0, 0, 0))
        elif getattr(self, "magic_book_dist", 9999.0) < 800.0:
            alpha = max(0, min(255, int(255.0 * (1.0 - (self.magic_book_dist - 100) / 700.0))))
            if alpha > 0:
                if not hasattr(self, "_dark_overlay_surf") or self._dark_overlay_surf is None or self._dark_overlay_surf.get_size() != surface.get_size():
                    self._dark_overlay_surf = pg.Surface(surface.get_size(), pg.SRCALPHA)
                self._dark_overlay_surf.fill((0, 0, 0, alpha))
                surface.blit(self._dark_overlay_surf, (0, 0))
        # ── Transformation Corruption Screen Vignette ──
        player_sprite = self.player.sprite
        if player_sprite and getattr(player_sprite, "is_enhanced", False):
            self.player_ui.render_corruption_vignette(surface, 1.0)

        # ── Item Lore & Flashback Screen Overlay ──
        from src.game.systems.item_lore_system import ItemLoreSystem
        ItemLoreSystem.get_instance().render_flashback_overlay(surface)

        # ── Necromancer Staff Strike Lightning Effect Overlay ──
        from src.game.effects.lightning_effect import LightningEffect
        LightningEffect.get_instance().render(surface)

        # ── Cutscene Dialogue Overlay ────────────────────────────────────────
        self.cutscene_manager.draw_dialogue_overlay(surface)

        # Screen-space HUD Overlays (Objectives, Notifications, Tutorials)
        self.hud_overlay.draw_screen_overlays(surface)

        # Demon Time slow-motion atmospheric vignette & QTE prompt
        if hasattr(self, "demon_time_system"):
            self.demon_time_system.draw_overlay(
                surface,
                enemies=list(self.obstacle_group),
                boss=getattr(self, "_current_boss", None),
            )

        # Draw Cinematic Narrative Overlay (Slow-Motion Vignette & Dialogue Prompt UI)
        if hasattr(self, "cinematic_narrative_overlay") and self.cinematic_narrative_overlay.is_active:
            self.cinematic_narrative_overlay.draw(surface)

        # Draw Relic Reveal Cutscene Overlay (Lore Panel & Dim Backdrop)
        if hasattr(self, "relic_reveal_overlay") and self.relic_reveal_overlay and self.relic_reveal_overlay.is_active:
            self.relic_reveal_overlay.draw(surface)

        # Draw fullscreen cinematic video on top of everything while playing.
        if self._video_player is not None:
            self._video_player.draw(surface)

    def _apply_narrative_choice_buff(self, buff_data: dict) -> None:
        """Apply narrative choice stat modifications selected in CinematicNarrativeOverlay."""
        if not buff_data or not hasattr(self, "player"):
            return
        p = self.player.sprite if hasattr(self.player, "sprite") else self.player
        if not p:
            return
        if "dmg_mult" in buff_data and hasattr(p, "_damage_multiplier"):
            p._damage_multiplier = getattr(p, "_damage_multiplier", 1.0) * buff_data["dmg_mult"]
        if "hp_cost_pct" in buff_data and hasattr(p, "max_health") and hasattr(p, "_health"):
            cost = int(p.max_health * buff_data["hp_cost_pct"])
            p._health = max(1, p._health - cost)
        if "hp_restore" in buff_data and hasattr(p, "max_health") and hasattr(p, "_health"):
            p._health = min(p.max_health, p._health + buff_data["hp_restore"])
        if "mana_restore" in buff_data and hasattr(p, "_mana"):
            max_m = getattr(p, "_max_mana", 100)
            p._mana = min(max_m, getattr(p, "_mana", 0) + buff_data["mana_restore"])


    
    def _draw_debug_info(self, surface: pg.Surface) -> None:
        """
        Render debug visualization overlays.
        
        Args:
            surface: Target surface for debug rendering.
        """
        player_sprite = self.player.sprite
        
        # Player bounding rect (blue)
        pg.draw.rect(surface, (0, 100, 255), player_sprite.rect, 2)
        
        # Player attack hitbox (red, when active)
        if player_sprite.should_deal_damage():
            attack_hitbox = player_sprite.get_attack_hitbox()
            if attack_hitbox:
                # Semi-transparent fill
                hitbox_surface = pg.Surface(
                    (attack_hitbox.width, attack_hitbox.height),
                    pg.SRCALPHA,
                )
                hitbox_surface.fill((255, 0, 0, 80))
                surface.blit(hitbox_surface, attack_hitbox.topleft)
                
                # Solid outline
                pg.draw.rect(surface, (255, 0, 0), attack_hitbox, 2)
        
        # Player state info
        self._draw_player_debug(surface, player_sprite)
        
        # Enemy hitboxes and state info
        for sprite in self.obstacle_group:
            # Hitbox (green)
            pg.draw.rect(surface, (0, 255, 0), sprite.rect, 2)
            
            # Skeleton-specific debug info
            if isinstance(sprite, (Skeleton, FireWizard)):
                self._draw_skeleton_debug(surface, sprite)

        # Distance debug info (top-right)
        zone = self._get_spawn_zone()
        max_skel = zone["max_skeletons"] if zone else "N/A"
        delay = zone["delay"] if zone else "N/A"
        dist_font = pg.font.SysFont("monospace", 18)
        dist_lines = [
            f"Distance: {int(self.world_distance)} / {int(self._level_end_distance)}",
            f"Max reached: {int(self.max_distance_reached)}",
            f"Zone: max_skel={max_skel} delay={delay}ms",
        ]
        for i, line in enumerate(dist_lines):
            surf = dist_font.render(line, True, (255, 255, 100))
            surface.blit(surf, (surface.get_width() - surf.get_width() - 10, 10 + i * 22))
    
    def _draw_player_debug(
        self,
        surface: pg.Surface,
        player: Player,
    ) -> None:
        """
        Render player-specific debug information.
        
        Displays current state, animation frame, and attack info.
        
        Args:
            surface: Target surface for debug rendering.
            player: Player instance to debug.
        """
        font = pg.font.Font(None, 24)
        
        state_text = f"State: {player.state.name if player.state else 'None'}"
        frame_text = f"Frame: {player.current_frame_index}"
        
        # Color based on attack phase
        if player.is_attacking:
            from src.game.entities.player import PlayerState

            # Safe fallback — combat_system module may not exist
            phase = getattr(player, 'attack_phase', None)
            if phase is not None:
                color = (255, 50, 50)    # Red for active attacks
                phase_text = f"Phase: {getattr(phase, 'name', str(phase))}"
            else:
                color = (255, 150, 50)   # Orange fallback
                phase_text = "Phase: ATTACKING"
            
            phase_surface = font.render(phase_text, True, color)
            surface.blit(
                phase_surface,
                (player.rect.x, player.rect.top - 55),
            )
        else:
            color = (255, 255, 255)
        
        state_surface = font.render(state_text, True, color)
        frame_surface = font.render(frame_text, True, (200, 200, 200))
        
        surface.blit(state_surface, (player.rect.x, player.rect.top - 40))
        surface.blit(frame_surface, (player.rect.x, player.rect.top - 25))
        
        # Hit frame indicator
        if player.should_deal_damage():
            hit_text = font.render("ACTIVE HIT FRAME!", True, (255, 50, 50))
            surface.blit(
                hit_text,
                (player.rect.centerx - 60, player.rect.top - 70),
            )
    
    def _draw_skeleton_debug(
        self,
        surface: pg.Surface,
        skeleton: Skeleton | FireWizard,
    ) -> None:
        """
        Render skeleton-specific debug information.
        
        Displays current state, animation frame, and hit frame indicators.
        
        Args:
            surface: Target surface for debug rendering.
            skeleton: Skeleton instance to debug.
        """
        font = pg.font.Font(None, 24)
        
        state_text = f"State: {skeleton.state.name if skeleton.state else 'None'}"
        frame_text = f"Frame: {skeleton.current_frame_index}"
        
        state_surface = font.render(state_text, True, (255, 255, 255))
        frame_surface = font.render(frame_text, True, (255, 255, 255))
        
        surface.blit(state_surface, (skeleton.rect.x, skeleton.rect.top - 40))
        surface.blit(frame_surface, (skeleton.rect.x, skeleton.rect.top - 25))
        
        # Hit frame indicator (yellow border when in hit frame)
        if skeleton.is_in_hit_frame():
            pg.draw.rect(surface, (255, 255, 0), skeleton.rect, 3)
            
            # Draw attack range reach (red box)
            if hasattr(skeleton, "get_attack_hitbox"):
                atk_hitbox = skeleton.get_attack_hitbox()
                if atk_hitbox:
                    pg.draw.rect(surface, (255, 0, 0), atk_hitbox, 2)
            
            hit_text = font.render("HIT FRAME!", True, (255, 255, 0))
            surface.blit(
                hit_text,
                (skeleton.rect.centerx - 40, skeleton.rect.top - 55),
            )