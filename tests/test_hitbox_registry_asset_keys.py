from src.game.entities.hitbox_registry import HitboxMargins, HitboxRegistry


def test_skeleton_registry_keys_are_asset_specific_and_stable():
    assert HitboxRegistry.skeleton_registry_key(sprite_root="assets/skeleton") == "skeleton_skeleton"
    assert HitboxRegistry.skeleton_registry_key(
        spritesheet_path="assets/enemies/Plague Flies.png"
    ) == "skeleton_enemies_plague_flies"
    assert HitboxRegistry.skeleton_registry_key(
        sprite_root="assets/graphics/SkeletonZombie"
    ) == "skeleton_zombie"
    assert HitboxRegistry.skeleton_registry_key() == "skeleton"


def test_saving_one_skeleton_asset_does_not_change_another_asset():
    original_cache = HitboxRegistry._cached_config
    original_checkpoint = HitboxRegistry._rollback_checkpoint
    baseline = HitboxMargins(65, 65, 20, 0, 127, 2.0)
    try:
        HitboxRegistry._cached_config = {"skeleton": baseline}
        HitboxRegistry._rollback_checkpoint = {}

        first_key = HitboxRegistry.skeleton_registry_key(
            spritesheet_path="assets/enemies/Plague Flies.png"
        )
        second_key = HitboxRegistry.skeleton_registry_key(
            spritesheet_path="assets/enemies/Imp.png"
        )

        first_edit = HitboxMargins(12, 18, 24, 3, 40, 1.5)
        HitboxRegistry.update_margins(first_key, first_edit)

        assert HitboxRegistry.get_margins(first_key) == first_edit
        assert HitboxRegistry.get_margins(second_key) == baseline
        assert HitboxRegistry.get_margins("skeleton") == baseline
        assert HitboxRegistry.skeleton_registry_key(
            spritesheet_path="assets/other/Plague Flies.png"
        ) != first_key
    finally:
        HitboxRegistry._cached_config = original_cache
        HitboxRegistry._rollback_checkpoint = original_checkpoint
