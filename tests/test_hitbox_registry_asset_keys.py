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



def test_named_entities_sharing_artwork_get_independent_registry_keys():
    first = HitboxRegistry.skeleton_registry_key(
        spritesheet_path="assets/enemies/shared.png",
        entity_name="Forest Skeleton",
    )
    second = HitboxRegistry.skeleton_registry_key(
        spritesheet_path="assets/enemies/shared.png",
        entity_name="Cursed Skeleton",
    )
    assert first != second
    assert first == HitboxRegistry.skeleton_registry_key(
        spritesheet_path="assets/enemies/shared.png",
        entity_name="Forest Skeleton",
    )


def test_registry_reads_return_detached_margin_objects():
    original_cache = HitboxRegistry._cached_config
    original_checkpoint = HitboxRegistry._rollback_checkpoint
    baseline = HitboxMargins(65, 65, 20, 0, 127, 2.0)
    try:
        HitboxRegistry._cached_config = {"skeleton": baseline}
        HitboxRegistry._rollback_checkpoint = {}

        first = HitboxRegistry.get_margins("skeleton")
        first.left = 999
        first.scale = 5.0

        assert HitboxRegistry.get_margins("skeleton") == baseline
        assert HitboxRegistry.DEFAULTS["skeleton"] == baseline
    finally:
        HitboxRegistry._cached_config = original_cache
        HitboxRegistry._rollback_checkpoint = original_checkpoint


def test_named_entity_edits_do_not_change_another_entity_using_same_asset():
    original_cache = HitboxRegistry._cached_config
    original_checkpoint = HitboxRegistry._rollback_checkpoint
    baseline = HitboxMargins(65, 65, 20, 0, 127, 2.0)
    try:
        HitboxRegistry._cached_config = {"skeleton": baseline}
        HitboxRegistry._rollback_checkpoint = {}

        first_key = HitboxRegistry.skeleton_registry_key(
            spritesheet_path="assets/enemies/shared.png",
            entity_name="Forest Skeleton",
        )
        second_key = HitboxRegistry.skeleton_registry_key(
            spritesheet_path="assets/enemies/shared.png",
            entity_name="Cursed Skeleton",
        )
        first_edit = HitboxMargins(10, 20, 30, 4, 50, 1.25)
        second_edit = HitboxMargins(40, 50, 60, 8, 70, 1.75)

        HitboxRegistry.update_margins(first_key, first_edit)
        HitboxRegistry.update_margins(second_key, second_edit)

        assert HitboxRegistry.get_margins(first_key) == first_edit
        assert HitboxRegistry.get_margins(second_key) == second_edit
        assert HitboxRegistry.get_margins("skeleton") == baseline
    finally:
        HitboxRegistry._cached_config = original_cache
        HitboxRegistry._rollback_checkpoint = original_checkpoint
