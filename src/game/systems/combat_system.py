"""
CombatSystem — Decoupled combat processing system.

Handles player-to-enemy hit detection, enemy-to-player damage, environmental hazards,
knockback application, and combat event emission.
"""

from __future__ import annotations

import math
import os
from typing import TYPE_CHECKING, Any

import pygame as pg

from src.game.entities.enemy import Enemy
from src.game.entities.skeleton import Skeleton
from src.game.entities.dark_ronin import DarkRonin
from src.game.entities.fire_wizard import FireWizard
from src.game.entities.green_monster import GreenMonster
from src.game.effects.vfx_manager import VisualEffectManager
from v3x_zulfiqar_gideon import DamageDealt, DamageReceived, EntityDied

if TYPE_CHECKING:
    from src.game.entities.player import Player
    from src.game.states.game_state import GameState


class CombatSystem:
    """Decoupled combat resolution system for GameState."""

    def __init__(self, game_state: GameState) -> None:
        self.game = game_state

    def process_combat(self) -> None:
        """Process all combat interactions for the current frame tick."""
        player_sprite = self.game.player.sprite
        if not player_sprite or player_sprite.is_dead:
            return

        # 1. Player attacks against enemies
        self.process_player_attacks(player_sprite)

        # 2. Enemy attacks against player
        self.process_enemy_attacks(player_sprite)

    def process_player_attacks(self, player: Player) -> None:
        """Process player attacks against all active obstacles."""
        if not player.should_deal_damage():
            return

        attack_hitbox = player.get_attack_hitbox()
        if attack_hitbox is None:
            return

        colliderect = attack_hitbox.colliderect
        try_register_hit = player.try_register_hit

        for obstacle in self.game.obstacle_group:
            if getattr(obstacle, "is_dead", False) or getattr(obstacle, "is_invincible", False):
                continue

            target_hitbox = getattr(obstacle, "low_hitbox", None) or getattr(obstacle, "hitbox", obstacle.rect)
            if target_hitbox is None or not colliderect(target_hitbox):
                continue

            target_id = getattr(obstacle, "entity_id", None) or id(obstacle)
            if not try_register_hit(target_id):
                continue

            self._apply_player_damage_to_enemy(player, obstacle)

        # Allow player strikes to shatter destructible environmental traps (e.g. Hell-Skull Totems)
        env_mgr = getattr(self.game, "environment_manager", None)
        if env_mgr is not None:
            world_dist = float(getattr(self.game, "world_distance", 0.0))
            for prop in getattr(env_mgr, "props", []):
                if not (hasattr(prop, "is_destructible_trap") and prop.is_destructible_trap()):
                    continue
                prop_hitbox = prop.get_world_hitbox(world_dist)
                if not colliderect(prop_hitbox):
                    continue
                if not try_register_hit(id(prop)):
                    continue

                damage = player.get_current_attack_damage()
                VisualEffectManager.spawn_hit_vfx(prop_hitbox.centerx, prop_hitbox.centery, target_entity=player)
                banished = prop.take_trap_damage(damage)
                if self.game.audio_manager:
                    try:
                        self.game.audio_manager.play_sound("skeleton_hurt", volume=0.45)
                    except Exception:
                        pass
                if banished:
                    if getattr(prop, "proximity_explode", False):
                        self._detonate_mine_blast(prop_hitbox, float(getattr(prop, "explode_radius", 110.0)), 35.0)
                    reward = int(getattr(prop, "trap_reward_souls", 75) or 75)
                    if hasattr(self.game, "total_souls"):
                        self.game.total_souls += reward
                    if hasattr(self.game, "player_ui"):
                        self.game.player_ui.add_souls(reward)
                    if hasattr(self.game, "score"):
                        self.game.score += reward
                    if hasattr(self.game, "trippy_zoom"):
                        self.game.trippy_zoom.trigger(
                            focal_x=prop_hitbox.centerx,
                            focal_y=prop_hitbox.centery,
                            intensity=1.0,
                            target_tier="elite",
                        )
                    if self.game.audio_manager:
                        try:
                            self.game.audio_manager.play_sound("skeleton_death", volume=0.55)
                        except Exception:
                            pass

    def _apply_player_damage_to_enemy(self, player: Player, enemy: Any) -> None:
        damage = player.get_current_attack_damage()
        knockback = player.get_attack_knockback(enemy.rect.center)

        target_health_before = getattr(enemy, "_health", getattr(enemy, "health", 0.0))
        if isinstance(enemy, (Skeleton, FireWizard, Enemy)) or hasattr(enemy, 'take_damage'):
            try:
                enemy.take_damage(damage, knockback)
            except TypeError:
                enemy.take_damage(damage)
        else:
            enemy.kill()

        target_health_after = getattr(enemy, "_health", getattr(enemy, "health", 0.0))

        vfx_type = getattr(enemy, "hit_vfx_type", None)
        VisualEffectManager.spawn_hit_vfx(enemy.rect.centerx, enemy.rect.centery, entity=enemy, vfx_type=vfx_type)

        # Impact camera trigger
        is_boss = getattr(enemy, "is_boss", False)
        tier = getattr(enemy, "tier", "minion")
        target_tier = "boss" if (is_boss or tier == "boss") else ("elite" if tier == "elite" else "minion")

        midpoint_x = (player.rect.centerx + enemy.rect.centerx) // 2
        midpoint_y = (player.rect.centery + enemy.rect.centery) // 2
        self.game.trippy_zoom.trigger(
            focal_x=midpoint_x,
            focal_y=midpoint_y,
            intensity=damage / 25.0,
            target_tier=target_tier,
        )

        if self.game.tracker.enabled:
            self.game.tracker.log_event("damage_dealt", {
                "attacker": "player",
                "target": enemy.__class__.__name__,
                "target_is_boss": getattr(enemy, "is_boss", False),
                "damage": damage,
                "target_health_before": target_health_before,
                "target_health_after": target_health_after,
                "world_distance": self.game.world_distance
            })

        # Emit DamageDealt event via EventBus
        kb_mag = math.hypot(knockback[0], knockback[1]) if isinstance(knockback, tuple) else float(knockback)
        self.game.event_bus.emit(DamageDealt(
            attacker=player,
            target=enemy,
            amount=damage,
            knockback=kb_mag,
            target_health_before=target_health_before,
            target_health_after=target_health_after,
            is_boss=is_boss,
            target_tier=target_tier
        ))

        # Audio feedback & collision logging
        from src.game.audio import CombatCollisionLogger
        enemy_type = "boss" if isinstance(enemy, FireWizard) else str(getattr(enemy, "name", "enemy")).lower()
        enemy_id = getattr(enemy, "id", f"enemy_{id(enemy)}")
        is_dead = getattr(enemy, "is_dead", False)

        if is_dead and not getattr(enemy, "_death_sound_played", False):
            setattr(enemy, "_death_sound_played", True)
        elif not is_dead:
            CombatCollisionLogger.get_instance().log_collision(
                attacker="player",
                defender=enemy_type,
                defender_id=enemy_id,
                action="hit",
                defender_state="alive"
            )

        if is_dead and not getattr(enemy, "_death_event_emitted", False):
            setattr(enemy, "_death_event_emitted", True)
            soul_values = self.game._soul_harvest_config.get("soul_values", {})
            soul_reward = 0

            if getattr(enemy, "is_boss", False):
                boss_soul_value = getattr(enemy, "soul_value", 0)
                if boss_soul_value == "remaining":
                    remaining = self.game.player_ui.soul_harvest_target - self.game.player_ui.current_soul_total
                    soul_reward = max(0, remaining)
                elif isinstance(boss_soul_value, (int, float)) and boss_soul_value > 0:
                    soul_reward = int(boss_soul_value)
                else:
                    tier_val = getattr(enemy, "tier", "boss")
                    if tier_val == "boss":
                        soul_reward = soul_values.get("final_boss_remaining", 0)
                        if soul_reward is True:
                            remaining = self.game.player_ui.soul_harvest_target - self.game.player_ui.current_soul_total
                            soul_reward = max(0, remaining)
                    else:
                        soul_reward = soul_values.get("elite_boss", 150)
            else:
                tier_val = getattr(enemy, "tier", "minion")
                soul_reward = soul_values.get(f"skeleton_{tier_val}", soul_values.get("skeleton_minion", 5))

            self.game.event_bus.emit(EntityDied(
                entity=enemy,
                killer=player,
                position=(float(enemy.rect.centerx), float(enemy.rect.centery)),
                soul_value=soul_reward,
                is_boss=getattr(enemy, "is_boss", False),
                tier=getattr(enemy, "tier", "boss" if getattr(enemy, "is_boss", False) else "minion"),
                spawn_zone=getattr(enemy, "spawn_zone", None)
            ))

        self.game.score += self.game._SCORE_PER_HIT

    def process_enemy_attacks(self, player: Player) -> None:
        """Process enemy attacks against player."""
        if player.is_invincible:
            return

        for obstacle in self.game.obstacle_group:
            if isinstance(obstacle, (Skeleton, FireWizard, GreenMonster, DarkRonin)) or hasattr(obstacle, "get_attack_hitbox"):
                self._handle_skeleton_attack(player, obstacle)

    def _handle_skeleton_attack(self, player: Player, skeleton: Any) -> None:
        if self.game.is_interacting:
            return

        state = getattr(skeleton, "state", getattr(skeleton, "_state", None))
        state_name = getattr(state, "name", "")
        if state is None or not ("ATTACK" in state_name or "STRIKE" in state_name):
            return

        if not skeleton.should_deal_damage():
            return

        get_attack_hitbox = getattr(skeleton, "get_attack_hitbox", None)
        if not callable(get_attack_hitbox):
            return
        skeleton_hitbox = get_attack_hitbox()

        # The active, directional hitbox is authoritative. Never substitute the
        # enemy body rectangle: that would turn an attack into contact damage.
        if skeleton_hitbox is None or not skeleton_hitbox.colliderect(player.rect):
            return

        register_hit = getattr(skeleton, "register_hit", None)
        if not callable(register_hit) or not register_hit(id(player)):
            return

        damage = skeleton.get_current_attack_damage()
        player_health_before = player.health
        from src.game.entities.player import PlayerState
        is_gb = getattr(skeleton, "is_guard_break", False) or player.state == PlayerState.DEFEND
        damage_applied = player.take_damage(damage, is_guard_break=is_gb)
        player_health_after = player.health

        if damage_applied or player_health_after < player_health_before or damage > 0:
            VisualEffectManager.spawn_hit_vfx(
                player.rect.centerx,
                player.rect.centery,
                entity=player,
                target_entity=player,
            )

        if damage_applied and self.game.tracker.enabled:
            self.game.tracker.log_event("damage_received", {
                "attacker": skeleton.__class__.__name__,
                "attacker_is_boss": getattr(skeleton, "is_boss", False),
                "damage": damage,
                "player_health_before": player_health_before,
                "player_health_after": player.health,
                "world_distance": self.game.world_distance
            })
            self.game._logged_damage_this_tick = True

        if not damage_applied:
            return

        self.game.event_bus.emit(DamageReceived(
            target=player,
            attacker=skeleton,
            amount=damage,
            health_remaining=player.health,
            attacker_type=skeleton.__class__.__name__
        ))

        from src.game.audio import CombatCollisionLogger
        enemy_type = "boss" if isinstance(skeleton, FireWizard) else str(getattr(skeleton, "name", "skeleton")).lower()
        CombatCollisionLogger.get_instance(self.game.audio_manager).log_collision(
            attacker=enemy_type,
            defender="player",
            defender_id=getattr(skeleton, "id", f"skeleton_{id(skeleton)}"),
            action="hit",
            defender_state="alive"
        )

        knockback = skeleton.get_current_attack_knockback()
        if knockback > 0:
            knockback_direction = -1 if skeleton.rect.centerx > player.rect.centerx else 1
            self._apply_knockback_to_player(player, knockback * knockback_direction)

        trigger_flash = getattr(player, 'trigger_hit_flash', None)
        if trigger_flash:
            trigger_flash()

    def _detonate_mine_blast(self, origin_rect: pg.Rect, explode_radius: float, enemy_damage: float) -> None:
        """Apply radial Demon Mine blast damage and knockback to nearby enemies."""
        blast_rect = pg.Rect(
            origin_rect.centerx - int(explode_radius),
            origin_rect.centery - int(explode_radius),
            int(explode_radius * 2),
            int(explode_radius * 2),
        )
        for obstacle in list(getattr(self.game, "obstacle_group", [])):
            if not hasattr(obstacle, "rect") or not hasattr(obstacle, "take_damage"):
                continue
            if blast_rect.colliderect(obstacle.rect):
                kb_dir = -1.0 if obstacle.rect.centerx < origin_rect.centerx else 1.0
                try:
                    obstacle.take_damage(enemy_damage, (kb_dir * 10.0, -5.0))
                except TypeError:
                    obstacle.take_damage(enemy_damage)

    def check_environmental_hazards(self) -> None:
        """Detect collision between Player and environmental hazard props (e.g. spikes, mines, traps)."""
        player_sprite = self.game.player.sprite
        if not player_sprite or getattr(player_sprite, "health", 1) <= 0:
            return

        world_dist = float(getattr(self.game, "world_distance", 0.0))
        for prop in self.game.environment_manager.props:
            if getattr(prop, "collision_type", "solid") != "hazard":
                continue

            # Proximity Demon Mine triggers on closeness (and chains onto nearby enemies!)
            if getattr(prop, "proximity_explode", False) and hasattr(prop, "check_proximity_trigger"):
                if not player_sprite.is_invincible and prop.check_proximity_trigger(player_sprite.rect, world_dist):
                    prop_rect = prop.get_world_hitbox(world_dist) if hasattr(prop, "get_world_hitbox") else pg.Rect(int(prop.pos_x - world_dist), int(prop.pos_y), prop.width, prop.height)
                    damage = float(getattr(prop, "explode_damage", 20.0))
                    damage_applied = player_sprite.take_damage(damage)
                    if damage_applied:
                        kb_dir = -1 if player_sprite.rect.centerx < prop_rect.centerx else 1
                        self._apply_knockback_to_player(player_sprite, kb_dir * 11.0)
                        VisualEffectManager.spawn_hit_vfx(
                            player_sprite.rect.centerx,
                            player_sprite.rect.centery,
                            entity=player_sprite,
                            target_entity=player_sprite,
                        )
                    self._detonate_mine_blast(prop_rect, float(getattr(prop, "explode_radius", 110.0)), 35.0)
                    if getattr(self.game, "audio_manager", None):
                        try:
                            self.game.audio_manager.play_sound("skeleton_death", volume=0.65)
                        except Exception:
                            pass
                    break
                continue

            if player_sprite.is_invincible:
                continue
            if hasattr(prop, "is_hazard_active") and not prop.is_hazard_active():
                continue
            if hasattr(prop, "get_world_hitbox"):
                prop_rect = prop.get_world_hitbox(world_dist)
            else:
                draw_x = int(prop.pos_x - world_dist * prop.parallax_ratio)
                draw_y = int(prop.pos_y)
                prop_rect = pg.Rect(draw_x, draw_y, prop.width, prop.height)

            if player_sprite.rect.colliderect(prop_rect):
                damage = 15.0
                damage_applied = player_sprite.take_damage(damage)
                if damage_applied:
                    kb_dir = -1 if player_sprite.rect.centerx < prop_rect.centerx else 1
                    self._apply_knockback_to_player(player_sprite, kb_dir * 8.0)
                    VisualEffectManager.spawn_hit_vfx(
                        player_sprite.rect.centerx,
                        player_sprite.rect.centery,
                        entity=player_sprite,
                        target_entity=player_sprite,
                    )
                    if self.game.tracker.enabled:
                        self.game.tracker.log_event("damage_received", {
                            "attacker": f"HazardSpike_{os.path.basename(prop.texture_path)}",
                            "attacker_is_boss": False,
                            "damage": damage,
                            "health_remaining": player_sprite.health,
                            "world_distance": world_dist,
                        })
                    print(f"[HAZARD SPIKE] Player hit environmental hazard '{os.path.basename(prop.texture_path)}'! Dealt {damage} damage.")
                    break

        if hasattr(self.game, 'score'):
            self.game.score = max(0, self.game.score - 5)

    def _apply_knockback_to_player(self, player: Player, force: float) -> None:
        """Apply horizontal knockback force to the player."""
        apply_kb = getattr(player, 'apply_knockback', None)
        if apply_kb:
            apply_kb(force)
        else:
            player.rect.x += int(force)
            player.rect.left = max(player.rect.left, 0)
            screen_width = pg.display.get_surface().get_width()
            player.rect.right = min(player.rect.right, screen_width)
