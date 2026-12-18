import math
from pathlib import Path
import random
import time
import arcade
from config import (
    BARREL_COLOR,
    BARREL_SPRITE,
    BED_COLOR,
    BED_SPRITE,
    BEEHIVE_SPRITE,
    BENCH_COLOR,
    BENCH_SPRITE,
    BERRY_BUSH_COLOR,
    BERRY_BUSH_SPRITE,
    BOULDER_COLOR,
    BOULDER_SPRITE,
    BOX_COLOR,
    BOX_SPRITE,
    BRAMBLE_SPRITE,
    BUILDING_WALL_COLOR,
    BUILDING_WALL_SPRITE,
    BUSH_COLOR,
    BUSH_SPRITE,
    CAMERA_ZOOM,
    CAR_SPEED_STEP_PER_LEVEL,
    CHAIR_COLOR,
    CHAIR_SPRITE,
    CHARACTERS,
    COCKROACH_COLOR,
    COCKROACH_DURATION,
    COCKROACH_HEIGHT,
    COCKROACH_SPEED_MULT,
    COCKROACH_SPRITE,
    COCKROACH_WIDTH,
    COUNTER_COLOR,
    COUNTER_SPRITE,
    CRYSTAL_COLOR,
    CRYSTAL_SPRITE,
    DOG_BROWN_SPRITE,
    DOG_CHASE_STEP_PER_LEVEL,
    DOG_COLOR,
    DOG_DARK_SPRITE,
    DOG_HEIGHT,
    DOG_SPEED_STEP_PER_LEVEL,
    DOG_SPRITE,
    DOG_WIDTH,
    FALLEN_LOG_COLOR,
    FALLEN_LOG_SPRITE,
    FOREST_TREE_COLOR,
    FOREST_TREE_SPRITE,
    FPS_UPDATE_INTERVAL,
    FURNITURE_ELEVATION_RATIO,
    GAME_BG_COLOR,
    GIANT_MUSHROOM_COLOR,
    GIANT_MUSHROOM_SPRITE,
    HEART_SIZE,
    HEART_SPACING,
    HORNET_SPRITE,
    HYDRANT_COLOR,
    HYDRANT_SPRITE,
    LEVEL_TRANSITION_CLOSE_DURATION,
    LEVEL_TRANSITION_HOLD_DURATION,
    LEVEL_TRANSITION_OPEN_DURATION,
    MAX_DELTA_TIME,
    OVEN_COLOR,
    OVEN_SPRITE,
    PIXELATED_SPRITES,
    PLASTIC_AIR_FACTOR,
    PLASTIC_AURA_COLOR,
    PLAYER_ACCELERATION,
    PLAYER_FRICTION,
    PLAYER_HURT_FLASH_DURATION,
    PLAYER_HURT_INVINCIBLE_DURATION,
    PLAYER_JUMP_CLEAR_HEIGHT,
    PLAYER_JUMP_COOLDOWN,
    PLAYER_JUMP_GRAVITY,
    PLAYER_JUMP_SCALE_BOOST,
    PLAYER_JUMP_SPEED,
    PLAYER_MAX_LIVES,
    PLAYER_SIZE,
    PLAYER_SPEED,
    POWERUP_GLOW_COLOR,
    QUICKSAND_SPRITE,
    SEWER_GATOR_SPRITE,
    SEWER_PIPE_COLOR,
    SEWER_PIPE_SPRITE,
    SEWER_WALL_COLOR,
    SEWER_WALL_SPRITE,
    SEWER_WISP_SPRITE,
    SEWER_WORM_SPRITE,
    SLIME_MONSTER_SPRITE,
    SNAKE_SPRITE,
    SOFA_COLOR,
    SOFA_SPRITE,
    SPORE_BLOCKER_SPRITE,
    TABLE_COLOR,
    TABLE_SPRITE,
    TILE_SIZE,
    TITLE_FONT_NAME,
    TOXIC_SLIME_SPRITE,
    TRASHCAN_COLOR,
    TRASHCAN_SPRITE,
    TREAT_BAR_HEIGHT,
    TREAT_BAR_ICON_SIZE,
    TREAT_BAR_ICON_SPRITE,
    TREAT_BAR_WIDTH,
    TREAT_COLOR,
    TREAT_SIZE,
    TREAT_SPRITE,
    TREAT_SPRITES,
    TREE_STUMP_COLOR,
    TREE_STUMP_SPRITE,
    VIRTUAL_HEIGHT,
    VIRTUAL_WIDTH,
    WALL_COLOR,
    WALL_SPRITE,
    WATER_CURRENT_AIR_FACTOR,
    WATER_CURRENT_SPEED,
    WHIRLPOOL_SPRITE,
    WILD_BOAR_SPRITE,
    WOLF_SPRITE,
)
from gamepad import gamepad
from settings import settings
from sprites import (
    WallGrid,
    build_baked_floor_texture,
    clear_texture_cache,
    create_car_sprite,
    create_cat_target_sprite,
    create_cockroach_sprite,
    create_dog_sprite,
    create_entity_shadow,
    create_player_sprite,
    create_sprite,
    find_decor_blocks,
    get_dog_animation_textures,
    get_glow_texture,
    get_heart_textures,
    get_iris_mask_texture,
    get_nature_water_cells,
    get_player_animation_textures,
    get_ring_texture,
    get_water_animation_textures,
    get_water_cells,
    sync_entity_shadow,
)
from ui import OutlinedText, create_virtual_camera, update_virtual_camera
from worlds import (
    get_all_world_levels,
    get_level_path,
    get_next_world_level,
    get_world,
    get_world_levels,
    get_world_slides,
)


def load_level_map(level_file: Path) -> list[str]:
    lines = level_file.read_text(encoding="utf-8").splitlines()
    return [line for line in lines if line]


def get_available_levels(world_id: int = 1) -> list[int]:
    return get_world_levels(world_id)


class GameView(arcade.View):
    def __init__(
        self,
        character: dict | None = None,
        return_to_editor: tuple[int, int] | None = None,
        world_number: int = 1,
    ):
        super().__init__()
        self.character = character or CHARACTERS[0]
        self.return_to_editor = return_to_editor
        self.camera = create_virtual_camera(self.window, zoom=CAMERA_ZOOM)
        self.gui_camera = create_virtual_camera(self.window, zoom=1.0)

        self.bg_texture: arcade.Texture | None = None
        self.bg_atlas: arcade.DefaultTextureAtlas | None = None
        self.bg_rect: arcade.Rect | None = None
        self.water_frame_lists: list[arcade.SpriteList] = []
        self._water_anim_time = 0.0
        self._water_anim_fps = 16.0
        self.aura_sprites = arcade.SpriteList()
        self.glow_sprites = arcade.SpriteList()
        self.furniture_shadows = arcade.SpriteList()
        self.entity_shadows = arcade.SpriteList()
        self.player_list = arcade.SpriteList()
        self.walls = arcade.SpriteList(use_spatial_hash=True)
        self.furniture = arcade.SpriteList(use_spatial_hash=True)
        self.puddles = arcade.SpriteList(use_spatial_hash=True)
        self.treats = arcade.SpriteList(use_spatial_hash=True)
        self.cockroaches = arcade.SpriteList()
        self.dogs = arcade.SpriteList()

        self.player = None
        self.player_visual = None
        self.player_glow = None
        self.player_shadow = None
        self.dog_shadow_pairs: list[tuple[arcade.Sprite, arcade.Sprite]] = []
        self.plastic_aura_pairs: list[tuple[arcade.Sprite, arcade.Sprite, arcade.Sprite]] = []
        self.cockroach_shadow_pairs: list[tuple[arcade.Sprite, arcade.Sprite]] = []
        self.cat_target_pairs: list[tuple[arcade.Sprite, arcade.Sprite]] = []
        self.treat_shadows: dict[arcade.Sprite, arcade.Sprite] = {}
        self.water_stream_cells: set[tuple[int, int]] = set()
        self.map_rows = 0
        self.wall_grid: WallGrid | None = None
        self.ground_physics = None
        self.air_physics = None
        self._perf_upd_ms = 0.0
        self._perf_drw_ms = 0.0
        self.world_number = world_number
        self.level_number = 1
        self.total_levels = len(get_world_levels(world_number)) or 1
        self.state = "playing"  # playing | transition | victory | game_over
        self._transition_phase = ""  # closing | hold | opening
        self._transition_timer = 0.0
        self._transition_next_world = world_number
        self._transition_next_level = 1
        self._transition_center = (VIRTUAL_WIDTH / 2, VIRTUAL_HEIGHT / 2)
        iris_tex, self._iris_hole_ratio = get_iris_mask_texture()
        self._iris_sprite = arcade.Sprite(
            iris_tex,
            center_x=VIRTUAL_WIDTH / 2,
            center_y=VIRTUAL_HEIGHT / 2,
        )
        self._iris_sprites = arcade.SpriteList()
        self._iris_sprites.append(self._iris_sprite)
        self.map_width = 0
        self.map_height = 0
        self.score = 0
        self.total_treats = 0
        self.lives = PLAYER_MAX_LIVES

        self.held_keys = set()
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.jump_z = 0.0
        self.jump_vz = 0.0
        self.jump_cooldown = 0.0
        self.jump_peak = (PLAYER_JUMP_SPEED ** 2) / (2.0 * PLAYER_JUMP_GRAVITY)
        self.on_furniture = False
        self._furniture_elev = 0.0
        self._player_idle_frames: list[arcade.Texture] = []
        self._player_walk_frames: list[arcade.Texture] = []
        self._anim_phase = 0.0
        self._idle_phase = 0.0
        self._anim_waddle_deg = 0.0
        self._anim_squash_x = 1.0
        self._anim_squash_y = 1.0
        self._anim_bob_y = 0.0
        self.powerup_timer = 0.0
        self._powerup_pulse = 0.0
        self.invincible_timer = 0.0
        self.hurt_flash_timer = 0.0
        self._heart_pulse = 0.0
        self.heart_sprites = arcade.SpriteList()
        self._heart_full_tex: arcade.Texture | None = None
        self._heart_empty_tex: arcade.Texture | None = None
        self._treat_bar_fill = 0.0
        self._treat_pop_timer = 0.0
        self.treat_icon_sprites = arcade.SpriteList()
        self.treat_bar_icon: arcade.Sprite | None = None
        self._treat_icon_base_scale = (1.0, 1.0)
        self.powerup_icon_sprites = arcade.SpriteList()
        self.powerup_bar_icon: arcade.Sprite | None = None
        self._powerup_icon_base_scale = (1.0, 1.0)
        self._build_heart_bar()
        self._build_treat_bar_icon()
        self._build_powerup_bar_icon()

        self.dev_text = OutlinedText(
            "",
            30,
            VIRTUAL_HEIGHT - 92,
            arcade.color.GOLD,
            font_size=20,
        )
        self.fps_text = OutlinedText(
            "FPS: --",
            VIRTUAL_WIDTH - 30,
            VIRTUAL_HEIGHT - 92,
            arcade.color.LIGHT_GRAY,
            font_size=22,
            anchor_x="right",
        )
        self._fps_timer = 0.0
        self._fps_frames = 0
        self.banner_text = OutlinedText(
            "",
            VIRTUAL_WIDTH / 2,
            VIRTUAL_HEIGHT / 2 + 24,
            arcade.color.GOLD,
            font_size=48,
            font_name=TITLE_FONT_NAME,
            anchor_x="center",
        )
        self.sub_banner_text = OutlinedText(
            "",
            VIRTUAL_WIDTH / 2,
            VIRTUAL_HEIGHT / 2 - 42,
            arcade.color.WHITE,
            font_size=28,
            anchor_x="center",
        )

    @property
    def is_in_gameplay(self) -> bool:
        return self.state == "playing"

    @property
    def is_undefeatable(self) -> bool:
        return settings.dev_mode and settings.dev_undefeatable

    def _build_heart_bar(self):
        self._heart_full_tex, self._heart_empty_tex = get_heart_textures()
        self.heart_sprites = arcade.SpriteList()
        start_x = 30 + HEART_SIZE / 2
        y = VIRTUAL_HEIGHT - 44
        for i in range(PLAYER_MAX_LIVES):
            heart = arcade.Sprite(
                self._heart_full_tex,
                center_x=start_x + i * HEART_SPACING,
                center_y=y,
            )
            self.heart_sprites.append(heart)
        self._sync_hearts()

    def _build_treat_bar_icon(self, is_sewer: bool = False):
        self.treat_icon_sprites = arcade.SpriteList()
        bar_left = VIRTUAL_WIDTH - 30 - TREAT_BAR_WIDTH
        icon_cx = bar_left - 10 - TREAT_BAR_ICON_SIZE / 2
        if is_sewer:
            icon_path = CHARACTERS[0]["sprite"]
            fallback_color = CHARACTERS[0]["color"]
            fallback_angle = 0
        else:
            icon_path = TREAT_BAR_ICON_SPRITE if TREAT_BAR_ICON_SPRITE.is_file() else TREAT_SPRITE
            fallback_color = TREAT_COLOR
            fallback_angle = 45
        icon = create_sprite(
            icon_path,
            TREAT_BAR_ICON_SIZE,
            TREAT_BAR_ICON_SIZE,
            icon_cx,
            VIRTUAL_HEIGHT - 44,
            fallback_color,
            fallback_angle=fallback_angle,
        )
        self.treat_bar_icon = icon
        self._treat_icon_base_scale = icon.scale
        self.treat_icon_sprites.append(icon)

    def _build_powerup_bar_icon(self):
        self.powerup_icon_sprites = arcade.SpriteList()
        icon_h = 40
        icon_w = max(16, round(icon_h * (COCKROACH_WIDTH / max(1, COCKROACH_HEIGHT))))
        bar_w = 360
        gap = 12
        total_w = icon_w + gap + bar_w
        icon_cx = (VIRTUAL_WIDTH - total_w) / 2 + icon_w / 2
        icon = create_sprite(
            COCKROACH_SPRITE,
            icon_w,
            icon_h,
            icon_cx,
            VIRTUAL_HEIGHT - 44,
            COCKROACH_COLOR,
        )
        self.powerup_bar_icon = icon
        self._powerup_icon_base_scale = icon.scale
        self.powerup_icon_sprites.append(icon)

    def _sync_hearts(self):
        if not self.heart_sprites or self._heart_full_tex is None or self._heart_empty_tex is None:
            return
        for i, heart in enumerate(self.heart_sprites):
            tex = self._heart_full_tex if i < self.lives else self._heart_empty_tex
            if heart.texture is not tex:
                heart.texture = tex
            heart.scale = (HEART_SIZE / tex.width, HEART_SIZE / tex.height)

    def _update_heart_animation(self, dt: float):
        if not self.heart_sprites:
            return
        needs_anim = self.hurt_flash_timer > 0.0 or (self.lives == 1 and self.state == "playing")
        if not needs_anim:
            return
        self._heart_pulse += dt * 7.0
        hurt_ratio = (
            max(0.0, min(1.0, self.hurt_flash_timer / PLAYER_HURT_FLASH_DURATION))
            if self.hurt_flash_timer > 0.0
            else 0.0
        )
        for i, heart in enumerate(self.heart_sprites):
            tex = heart.texture
            mult = 1.0
            if hurt_ratio > 0.0 and i == self.lives:
                # Brief shrink-pop on the heart that was just lost
                mult = 1.0 + 0.35 * hurt_ratio
            elif self.lives == 1 and i == 0 and self.state == "playing":
                # Subtle heartbeat pulse when on the last life
                mult = 1.0 + 0.12 * abs(math.sin(self._heart_pulse))
            heart.scale = ((HEART_SIZE / tex.width) * mult, (HEART_SIZE / tex.height) * mult)

    def _update_hud(self):
        if settings.dev_mode:
            self.dev_text.text = (
                "[DEV | UNDEFEATABLE]" if settings.dev_undefeatable else "[DEV]"
            )
        else:
            self.dev_text.text = ""
        self._sync_hearts()

    def setup(
        self,
        level_number: int = 1,
        reset_lives: bool = False,
        world_number: int | None = None,
    ):
        clear_texture_cache()
        if world_number is not None:
            self.world_number = world_number
        if reset_lives:
            self.lives = PLAYER_MAX_LIVES
        self._treat_bar_fill = 0.0
        self._treat_pop_timer = 0.0
        world_info = get_world(self.world_number)
        world_theme = world_info.get("theme", "house")
        is_city = world_theme == "city"
        is_sewer = world_theme == "sewer"
        is_nature = world_theme == "nature"
        self._build_heart_bar()
        self._build_treat_bar_icon(is_sewer=is_sewer)
        self._build_powerup_bar_icon()
        available_levels = get_world_levels(self.world_number)
        self.total_levels = len(available_levels) or 1
        self.level_number = level_number
        self.state = "playing"
        self._transition_phase = ""
        self._transition_timer = 0.0

        self.aura_sprites = arcade.SpriteList()
        self.glow_sprites = arcade.SpriteList()
        self.furniture_shadows = arcade.SpriteList()
        self.entity_shadows = arcade.SpriteList()
        self.player_list = arcade.SpriteList()
        self.walls = arcade.SpriteList(use_spatial_hash=True)
        self.furniture = arcade.SpriteList(use_spatial_hash=True)
        self.puddles = arcade.SpriteList(use_spatial_hash=True)
        self.treats = arcade.SpriteList(use_spatial_hash=True)
        self.cockroaches = arcade.SpriteList()
        self.dogs = arcade.SpriteList()
        self.player_visual = None
        self.player_glow = None
        self.player_shadow = None
        self.dog_shadow_pairs = []
        self.plastic_aura_pairs = []
        self.cockroach_shadow_pairs = []
        self.cat_target_pairs = []
        self.treat_shadows = {}
        self.water_stream_cells = set()
        self.score = 0
        self.held_keys.clear()
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.jump_z = 0.0
        self.jump_vz = 0.0
        self.jump_cooldown = 0.0
        self.on_furniture = False
        self._furniture_elev = 0.0
        self._anim_phase = 0.0
        self._idle_phase = 0.0
        self._anim_waddle_deg = 0.0
        self._anim_squash_x = 1.0
        self._anim_squash_y = 1.0
        self._anim_bob_y = 0.0
        self.powerup_timer = 0.0
        self._powerup_pulse = 0.0
        self.invincible_timer = 0.0
        self.hurt_flash_timer = 0.0
        self._heart_pulse = 0.0

        difficulty_tier = max(0, (self.world_number - 1) * 5 + level_number - 2)
        dog_speed_mult = 1.0 + difficulty_tier * DOG_SPEED_STEP_PER_LEVEL
        dog_chase_mult = 1.0 + difficulty_tier * DOG_CHASE_STEP_PER_LEVEL
        car_speed_mult = 1.0 + max(0, level_number - 1) * CAR_SPEED_STEP_PER_LEVEL

        level_map = load_level_map(get_level_path(self.world_number, level_number))
        rows = len(level_map)
        cols = max(len(row) for row in level_map)
        self.map_rows = rows
        self.map_width = cols * TILE_SIZE
        self.map_height = rows * TILE_SIZE
        self.wall_grid = WallGrid(level_map, TILE_SIZE)
        self.water_stream_cells = get_nature_water_cells(level_map) if is_nature else set()
        self.water_frame_lists = []
        self._water_anim_time = 0.0
        self._water_anim_fps = 18.0 if is_nature else 10.0

        animated_water_cells = (
            get_water_cells(level_map, world_theme) if (is_nature or is_sewer) else set()
        )
        if animated_water_cells:
            water_frames = get_water_animation_textures(world_theme)
            for tex in water_frames:
                frame_list = arcade.SpriteList()
                sx = TILE_SIZE / tex.width
                sy = TILE_SIZE / tex.height
                for r, c in animated_water_cells:
                    wx = c * TILE_SIZE + TILE_SIZE / 2
                    wy = (rows - 1 - r) * TILE_SIZE + TILE_SIZE / 2
                    frame_list.append(
                        arcade.Sprite(tex, scale=(sx, sy), center_x=wx, center_y=wy)
                    )
                self.water_frame_lists.append(frame_list)

        # Bake static floor + riverbanks/curbs + wall shadows (transparent over animated water)
        self.bg_texture = build_baked_floor_texture(
            level_map,
            theme=world_theme,
            transparent_water=bool(self.water_frame_lists),
        )
        self.bg_atlas = arcade.DefaultTextureAtlas(
            (self.map_width + 4, self.map_height + 4),
            border=0,
            auto_resize=False,
            capacity=1,
        )
        self.bg_rect = arcade.LBWH(0, 0, self.map_width, self.map_height)

        ring_tex = get_ring_texture()
        glow_tex = get_glow_texture()
        r_a, g_a, b_a = PLASTIC_AURA_COLOR
        treat_pool = [p for p in TREAT_SPRITES if p.is_file()] or [TREAT_SPRITE]
        if is_sewer:
            wall_sprite_path = SEWER_WALL_SPRITE
            wall_fallback_color = SEWER_WALL_COLOR
        elif is_nature:
            wall_sprite_path = FOREST_TREE_SPRITE
            wall_fallback_color = FOREST_TREE_COLOR
        elif is_city:
            wall_sprite_path = BUILDING_WALL_SPRITE
            wall_fallback_color = BUILDING_WALL_COLOR
        else:
            wall_sprite_path = WALL_SPRITE
            wall_fallback_color = WALL_COLOR
        car_counter = 0
        dog_counter = 0
        cat_counter = 0

        def _cell_at(r: int, c: int) -> str:
            if 0 <= r < rows and 0 <= c < len(level_map[r]):
                return level_map[r][c]
            return ""

        if is_sewer:
            n_spec = (SEWER_PIPE_SPRITE, SEWER_PIPE_COLOR)
            a_spec = (BARREL_SPRITE, BARREL_COLOR)
            y_spec = (GIANT_MUSHROOM_SPRITE, GIANT_MUSHROOM_COLOR)
            q_spec = (CRYSTAL_SPRITE, CRYSTAL_COLOR)
        elif is_nature:
            n_spec = (FALLEN_LOG_SPRITE, FALLEN_LOG_COLOR)
            a_spec = (TREE_STUMP_SPRITE, TREE_STUMP_COLOR)
            y_spec = (BERRY_BUSH_SPRITE, BERRY_BUSH_COLOR)
            q_spec = (BOULDER_SPRITE, BOULDER_COLOR)
        else:
            n_spec = (BENCH_SPRITE, BENCH_COLOR)
            a_spec = (TRASHCAN_SPRITE, TRASHCAN_COLOR)
            y_spec = (BUSH_SPRITE, BUSH_COLOR)
            q_spec = (HYDRANT_SPRITE, HYDRANT_COLOR)

        furniture_spec = {
            "D": (BED_SPRITE, BED_COLOR),
            "T": (TABLE_SPRITE, TABLE_COLOR),
            "K": (CHAIR_SPRITE, CHAIR_COLOR),
            "F": (SOFA_SPRITE, SOFA_COLOR),
            "X": (BOX_SPRITE, BOX_COLOR),
            "O": (OVEN_SPRITE, OVEN_COLOR),
            "M": (COUNTER_SPRITE, COUNTER_COLOR),
            "N": n_spec,
            "A": a_spec,
            "Y": y_spec,
            "Q": q_spec,
        }

        _, furniture_blocks = find_decor_blocks(level_map)
        for ch, r, c, wt, ht in furniture_blocks:
            f_path, f_color = furniture_spec[ch]
            cx = (c + wt / 2.0) * TILE_SIZE
            cy = (rows - r - ht / 2.0) * TILE_SIZE

            if ch == "D" and (wt, ht) == (2, 1):
                # Horizontal bed: rotate portrait 1x2 bed sprite cleanly
                furniture = create_sprite(f_path, TILE_SIZE, TILE_SIZE * 2, cx, cy, f_color)
                furniture.angle = -90.0
            elif ch in ("T", "F", "N") and (wt, ht) == (1, 2):
                # Vertical table/sofa/bench: rotate landscape 2x1 sprite cleanly
                furniture = create_sprite(f_path, TILE_SIZE * 2, TILE_SIZE, cx, cy, f_color)
                furniture.angle = 90.0
            else:
                furniture = create_sprite(f_path, wt * TILE_SIZE, ht * TILE_SIZE, cx, cy, f_color)

            if ch == "K":
                # Auto-face an adjacent table if one is next to this chair
                if _cell_at(r + 1, c) == "T":
                    furniture.angle = 0.0
                elif _cell_at(r - 1, c) == "T":
                    furniture.angle = 180.0
                elif _cell_at(r, c + 1) == "T":
                    furniture.angle = -90.0
                elif _cell_at(r, c - 1) == "T":
                    furniture.angle = 90.0
            self.furniture.append(furniture)
            self.furniture_shadows.append(create_entity_shadow(furniture))

        for row_idx, row in enumerate(level_map):
            # Flip Y so row 0 of the level file is at the top of the map
            y = (rows - 1 - row_idx) * TILE_SIZE + TILE_SIZE / 2
            for col_idx, cell in enumerate(row):
                x = col_idx * TILE_SIZE + TILE_SIZE / 2

                if cell == "#":
                    wall = create_sprite(
                        wall_sprite_path,
                        TILE_SIZE,
                        TILE_SIZE,
                        x,
                        y,
                        wall_fallback_color,
                    )
                    self.walls.append(wall)
                elif cell == "P":
                    if is_sewer:
                        char_names = [c["name"] for c in CHARACTERS]
                        char_idx = (
                            char_names.index(self.character["name"])
                            if self.character["name"] in char_names
                            else 0
                        )
                        dog_roster = (
                            DOG_SPRITE,
                            DOG_BROWN_SPRITE,
                            DOG_DARK_SPRITE,
                            DOG_SPRITE,
                            DOG_BROWN_SPRITE,
                        )
                        player_dog_path = dog_roster[char_idx % len(dog_roster)]
                        self.player = create_player_sprite(
                            center_x=x,
                            center_y=y,
                            sprite_path=player_dog_path,
                            fallback_color=DOG_COLOR,
                            width=DOG_WIDTH,
                            height=DOG_HEIGHT,
                        )
                        dog_frames = get_dog_animation_textures(player_dog_path)
                        self._player_walk_frames = dog_frames
                        self._player_idle_frames = (
                            [dog_frames[1]] if len(dog_frames) > 1 else dog_frames
                        )
                    else:
                        self.player = create_player_sprite(
                            center_x=x,
                            center_y=y,
                            sprite_path=self.character["sprite"],
                            fallback_color=self.character["color"],
                        )
                        self._player_idle_frames, self._player_walk_frames = (
                            get_player_animation_textures(self.character["sprite"])
                        )
                    self.player_visual = arcade.Sprite(
                        self.player.texture,
                        scale=self.player.scale,
                        center_x=x,
                        center_y=y,
                        angle=self.player.angle,
                    )
                    self.player_visual.color = self.player.color
                    self.player_list.append(self.player_visual)
                    self.player_glow = arcade.Sprite(
                        glow_tex,
                        center_x=x,
                        center_y=y,
                    )
                    self.player_glow.color = (*POWERUP_GLOW_COLOR, 180)
                    self.player_glow.visible = False
                    self.glow_sprites.append(self.player_glow)
                    self.player_shadow = create_entity_shadow(self.player)
                    self.entity_shadows.append(self.player_shadow)
                elif cell == "G":
                    if is_sewer:
                        cat_char = CHARACTERS[cat_counter % len(CHARACTERS)]
                        cat_counter += 1
                        cat_target = create_cat_target_sprite(
                            center_x=x,
                            center_y=y,
                            sprite_path=cat_char["sprite"],
                            fallback_color=cat_char["color"],
                            speed_multiplier=1.0 + max(0, level_number - 1) * 0.05,
                        )
                        self.treats.append(cat_target)
                        cat_shadow = create_entity_shadow(cat_target)
                        self.entity_shadows.append(cat_shadow)
                        self.treat_shadows[cat_target] = cat_shadow
                        self.cat_target_pairs.append((cat_target, cat_shadow))
                    else:
                        treat = create_sprite(
                            random.choice(treat_pool),
                            TREAT_SIZE,
                            TREAT_SIZE,
                            x,
                            y,
                            TREAT_COLOR,
                            fallback_angle=45,
                        )
                        self.treats.append(treat)
                        treat_shadow = create_entity_shadow(treat, offset_x=2, offset_y=-2)
                        self.entity_shadows.append(treat_shadow)
                        self.treat_shadows[treat] = treat_shadow
                elif cell == "C":
                    cockroach = create_cockroach_sprite(center_x=x, center_y=y)
                    self.cockroaches.append(cockroach)
                    cockroach_shadow = create_entity_shadow(cockroach)
                    self.entity_shadows.append(cockroach_shadow)
                    self.cockroach_shadow_pairs.append((cockroach, cockroach_shadow))
                elif cell in ("Z", "W"):
                    charger_sprite = (
                        SEWER_WORM_SPRITE
                        if is_sewer
                        else (WILD_BOAR_SPRITE if is_nature else None)
                    )
                    car = create_car_sprite(
                        x,
                        y,
                        axis="horizontal" if cell == "Z" else "vertical",
                        speed_multiplier=car_speed_mult,
                        variant_index=car_counter,
                        sprite_path=charger_sprite,
                    )
                    car_counter += 1
                    self.dogs.append(car)
                    car_shadow = create_entity_shadow(car)
                    self.entity_shadows.append(car_shadow)
                    self.dog_shadow_pairs.append((car, car_shadow))
                elif cell == "J":
                    hazard_floor_sprite = (
                        TOXIC_SLIME_SPRITE
                        if is_sewer
                        else (BRAMBLE_SPRITE if is_nature else None)
                    )
                    puddle = create_dog_sprite(
                        x,
                        y,
                        behavior="puddle",
                        sprite_path=hazard_floor_sprite,
                    )
                    self.puddles.append(puddle)
                elif cell in ("H", "V", "E", "R", "S", "B"):
                    behavior = {
                        "H": "horizontal",
                        "V": "vertical",
                        "E": "roam",
                        "R": "random",
                        "S": "plastic",
                        "B": "lemon",
                    }[cell]
                    dog_sprite_override = None
                    breed_speed_mult = dog_speed_mult
                    if is_sewer:
                        if behavior in ("horizontal", "vertical"):
                            dog_sprite_override = SLIME_MONSTER_SPRITE
                        elif behavior == "roam":
                            dog_sprite_override = SEWER_GATOR_SPRITE
                            breed_speed_mult = dog_speed_mult * 1.08
                        elif behavior == "random":
                            dog_sprite_override = SEWER_WISP_SPRITE
                        elif behavior == "plastic":
                            dog_sprite_override = WHIRLPOOL_SPRITE
                        elif behavior == "lemon":
                            dog_sprite_override = SPORE_BLOCKER_SPRITE
                    elif is_nature:
                        if behavior in ("horizontal", "vertical"):
                            dog_sprite_override = SNAKE_SPRITE
                        elif behavior == "roam":
                            dog_sprite_override = WOLF_SPRITE
                            breed_speed_mult = dog_speed_mult * 1.10
                        elif behavior == "random":
                            dog_sprite_override = HORNET_SPRITE
                        elif behavior == "plastic":
                            dog_sprite_override = QUICKSAND_SPRITE
                        elif behavior == "lemon":
                            dog_sprite_override = BEEHIVE_SPRITE
                    elif is_city and behavior not in ("plastic", "lemon"):
                        if behavior == "roam":
                            dog_sprite_override = DOG_DARK_SPRITE
                            breed_speed_mult = dog_speed_mult * 1.12
                        elif behavior == "random":
                            dog_sprite_override = DOG_BROWN_SPRITE
                        else:
                            dog_breeds = (DOG_BROWN_SPRITE, DOG_SPRITE, DOG_DARK_SPRITE)
                            dog_sprite_override = dog_breeds[dog_counter % len(dog_breeds)]
                        dog_counter += 1
                    dog = create_dog_sprite(
                        x,
                        y,
                        behavior=behavior,
                        speed_multiplier=breed_speed_mult,
                        chase_multiplier=dog_chase_mult,
                        sprite_path=dog_sprite_override,
                    )
                    self.dogs.append(dog)
                    dog_shadow = create_entity_shadow(dog)
                    self.entity_shadows.append(dog_shadow)
                    self.dog_shadow_pairs.append((dog, dog_shadow))
                    if behavior == "plastic":
                        outer_scale = (dog.pull_radius * 2) / ring_tex.width
                        outer_ring = arcade.Sprite(
                            ring_tex,
                            scale=outer_scale,
                            center_x=x,
                            center_y=y,
                        )
                        outer_ring.color = (r_a, g_a, b_a, 50)
                        pulse_ring = arcade.Sprite(
                            ring_tex,
                            scale=outer_scale,
                            center_x=x,
                            center_y=y,
                        )
                        pulse_ring.color = (r_a, g_a, b_a, 120)
                        self.aura_sprites.append(outer_ring)
                        self.aura_sprites.append(pulse_ring)
                        self.plastic_aura_pairs.append((dog, outer_ring, pulse_ring))

        self.total_treats = len(self.treats)
        self._update_hud()

        self.ground_physics = arcade.PhysicsEngineSimple(
            self.player,
            walls=[self.walls, self.furniture],
        )
        self.air_physics = arcade.PhysicsEngineSimple(
            self.player,
            walls=self.walls,
        )
        self._center_camera_on_player()

    def on_show_view(self):
        self.window.background_color = GAME_BG_COLOR
        update_virtual_camera(self.camera, self.window)
        update_virtual_camera(self.gui_camera, self.window)

    def on_resize(self, width: int, height: int):
        update_virtual_camera(self.camera, self.window)
        update_virtual_camera(self.gui_camera, self.window)

    def _update_player_velocity(self, dt: float) -> tuple[float, float]:
        dx = 0.0
        dy = 0.0

        if arcade.key.LEFT in self.held_keys or arcade.key.A in self.held_keys:
            dx -= 1.0
        if arcade.key.RIGHT in self.held_keys or arcade.key.D in self.held_keys:
            dx += 1.0
        if arcade.key.UP in self.held_keys or arcade.key.W in self.held_keys:
            dy += 1.0
        if arcade.key.DOWN in self.held_keys or arcade.key.S in self.held_keys:
            dy -= 1.0

        # Normalize keyboard input, or fall back to Xbox controller analog/D-pad
        if dx != 0 or dy != 0:
            length = math.hypot(dx, dy)
            dx /= length
            dy /= length
        else:
            dx, dy = gamepad.get_movement()

        speed_mult = COCKROACH_SPEED_MULT if self.powerup_timer > 0.0 else 1.0
        if dx != 0 or dy != 0:
            target_vx = dx * PLAYER_SPEED * speed_mult
            target_vy = dy * PLAYER_SPEED * speed_mult
            diff_x = target_vx - self.vel_x
            diff_y = target_vy - self.vel_y
            dist = math.hypot(diff_x, diff_y)
            max_delta = PLAYER_ACCELERATION * speed_mult * dt
            if dist <= max_delta:
                self.vel_x = target_vx
                self.vel_y = target_vy
            else:
                self.vel_x += (diff_x / dist) * max_delta
                self.vel_y += (diff_y / dist) * max_delta
        else:
            # Apply friction smoothly toward zero
            speed = math.hypot(self.vel_x, self.vel_y)
            decel = PLAYER_FRICTION * dt
            if speed <= decel:
                self.vel_x = 0.0
                self.vel_y = 0.0
            else:
                scale = (speed - decel) / speed
                self.vel_x *= scale
                self.vel_y *= scale

        # Apply pull forces from stationary plastics (ignored while invincible or on furniture)
        if self.powerup_timer <= 0.0 and self.invincible_timer <= 0.0 and not self.on_furniture:
            pull_scale = PLASTIC_AIR_FACTOR if self.jump_z >= PLAYER_JUMP_CLEAR_HEIGHT else 1.0
            for hazard in self.dogs:
                ax, ay = hazard.get_pull_force(self.player)
                if ax != 0.0 or ay != 0.0:
                    self.vel_x += ax * pull_scale * dt
                    self.vel_y += ay * pull_scale * dt

        step_x = self.vel_x * dt
        step_y = self.vel_y * dt

        # Flowing nature river streams pull the player upward (+Y) unless perched on a log/rock
        if self.water_stream_cells and not self.on_furniture:
            grid_c = int(self.player.center_x // TILE_SIZE)
            grid_r = self.map_rows - 1 - int(self.player.center_y // TILE_SIZE)
            if (grid_r, grid_c) in self.water_stream_cells:
                air_factor = (
                    WATER_CURRENT_AIR_FACTOR
                    if self.jump_z >= PLAYER_JUMP_CLEAR_HEIGHT
                    else 1.0
                )
                if self.powerup_timer > 0.0:
                    air_factor *= 0.45
                step_y += WATER_CURRENT_SPEED * air_factor * dt

        self.player.change_x = step_x
        self.player.change_y = step_y
        if dx != 0 or dy != 0:
            self.player.update_facing(self.vel_x or dx, self.vel_y or dy, dt)
        return step_x, step_y

    def _center_camera_on_player(self):
        half_w = (VIRTUAL_WIDTH / 2) / self.camera.zoom
        half_h = (VIRTUAL_HEIGHT / 2) / self.camera.zoom

        if self.map_width <= half_w * 2:
            cam_x = self.map_width / 2
        else:
            cam_x = max(half_w, min(self.player.center_x, self.map_width - half_w))

        if self.map_height <= half_h * 2:
            cam_y = self.map_height / 2
        else:
            cam_y = max(half_h, min(self.player.center_y, self.map_height - half_h))

        # Snap to whole world pixels so 2x pixel art stays crisp with no sub-pixel shimmer
        self.camera.position = (round(cam_x), round(cam_y))

    def _try_jump(self):
        if self.jump_z <= 0.0 and self.jump_cooldown <= 0.0:
            self.jump_vz = PLAYER_JUMP_SPEED

    def _update_jump(self, dt: float) -> float:
        if self.jump_cooldown > 0.0:
            self.jump_cooldown = max(0.0, self.jump_cooldown - dt)

        if self.jump_z > 0.0 or self.jump_vz > 0.0:
            self.jump_z += self.jump_vz * dt
            self.jump_vz -= PLAYER_JUMP_GRAVITY * dt
            if self.jump_z <= 0.0:
                self.jump_z = 0.0
                self.jump_vz = 0.0
                self.jump_cooldown = PLAYER_JUMP_COOLDOWN
                gamepad.rumble_weak(0.18, 0.05)

        return min(1.0, self.jump_z / self.jump_peak) if self.jump_peak > 0 else 0.0

    def _update_player_animation(self, dt: float) -> None:
        """Animate walking (paw stride, tail wag, subtle waddle/bob) and standing (tail wag & breathing)."""
        if self.player_visual is None:
            return

        speed = math.hypot(self.vel_x, self.vel_y)
        is_airborne = self.jump_z > 0.0
        is_walking = (not is_airborne) and speed > 22.0

        if is_airborne:
            # Slight dynamic forward stretch while mid-jump
            self._anim_waddle_deg = 0.0
            self._anim_squash_x = 0.96
            self._anim_squash_y = 1.05
            self._anim_bob_y = 0.0
            if self._player_walk_frames:
                tex = self._player_walk_frames[0]
                if self.player_visual.texture is not tex:
                    self.player_visual.texture = tex
                if self.player_shadow is not None and self.player_shadow.texture is not tex:
                    self.player_shadow.texture = tex
            return

        if is_walking:
            speed_ratio = max(0.35, min(1.8, speed / max(1.0, PLAYER_SPEED)))
            self._anim_phase += dt * 10.0 * speed_ratio
            if self._player_walk_frames:
                idx = int(self._anim_phase) % len(self._player_walk_frames)
                tex = self._player_walk_frames[idx]
                if self.player_visual.texture is not tex:
                    self.player_visual.texture = tex
                if self.player_shadow is not None and self.player_shadow.texture is not tex:
                    self.player_shadow.texture = tex

            # Subtle rhythmic waddle, stride stretch, and tiny paw-step bob
            stride_angle = self._anim_phase * (math.pi / 2.0)
            amp = min(1.0, speed / max(1.0, PLAYER_SPEED * 0.7))
            self._anim_waddle_deg = math.sin(stride_angle) * 4.5 * amp
            stretch = math.sin(stride_angle * 2.0) * 0.035 * amp
            self._anim_squash_x = 1.0 - stretch
            self._anim_squash_y = 1.0 + stretch
            self._anim_bob_y = abs(math.sin(stride_angle)) * 1.8 * amp
        else:
            # Standing idle: gentle tail wag + soft breathing squash/stretch
            self._idle_phase += dt
            if self._player_idle_frames:
                idx = int(self._idle_phase * 4.0) % len(self._player_idle_frames)
                tex = self._player_idle_frames[idx]
                if self.player_visual.texture is not tex:
                    self.player_visual.texture = tex
                if self.player_shadow is not None and self.player_shadow.texture is not tex:
                    self.player_shadow.texture = tex

            breath = math.sin(self._idle_phase * 3.0)
            self._anim_waddle_deg = math.sin(self._idle_phase * 1.8) * 1.2
            self._anim_squash_x = 1.0 + breath * 0.025
            self._anim_squash_y = 1.0 - breath * 0.020
            self._anim_bob_y = 0.0

    def _sync_player_visual(self, height_ratio: float):
        if self.player_visual is None:
            return
        scale_mult = 1.0 + PLAYER_JUMP_SCALE_BOOST * height_ratio
        base_sx, base_sy = self.player.scale
        self.player_visual.scale = (
            base_sx * scale_mult * self._anim_squash_x,
            base_sy * scale_mult * self._anim_squash_y,
        )
        self.player_visual.center_x = self.player.center_x
        self.player_visual.center_y = (
            self.player.center_y + (self.jump_peak * height_ratio) * 0.45 + self._anim_bob_y
        )
        self.player_visual.angle = self.player.angle + self._anim_waddle_deg
        if self.invincible_timer > 0.0:
            blink = int(self.invincible_timer * 12) % 2 == 0
            self.player_visual.alpha = 90 if blink else 255
        else:
            self.player_visual.alpha = 255

    def _set_banner(self, title: str, subtitle: str, color=arcade.color.GOLD):
        self.banner_text.text = title
        self.banner_text.color = color
        self.sub_banner_text.text = subtitle

    def _switch_dev_level(self, delta: int) -> None:
        all_levels = get_all_world_levels()
        if not all_levels:
            return
        current = (self.world_number, self.level_number)
        idx = all_levels.index(current) if current in all_levels else 0
        next_world, next_level = all_levels[(idx + delta) % len(all_levels)]
        self.setup(next_level, world_number=next_world)

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ESCAPE:
            if self.return_to_editor is not None:
                from level_editor import LevelEditorView

                ed_world, ed_level = self.return_to_editor
                self.window.show_view(
                    LevelEditorView(level_number=ed_level, world_number=ed_world)
                )
            else:
                from menu import MenuView

                self.window.show_view(MenuView())
            return

        if settings.dev_mode:
            if arcade.key.KEY_1 <= key <= arcade.key.KEY_9:
                target = key - arcade.key.KEY_1 + 1
                if get_level_path(self.world_number, target).is_file():
                    self.setup(target, world_number=self.world_number)
                    return
            elif key in (arcade.key.BRACKETLEFT, arcade.key.PAGEUP):
                self._switch_dev_level(-1)
                return
            elif key in (arcade.key.BRACKETRIGHT, arcade.key.PAGEDOWN):
                self._switch_dev_level(1)
                return
            elif key == arcade.key.U:
                settings.dev_undefeatable = not settings.dev_undefeatable
                settings.save()
                self._update_hud()
                return

        if self.state == "transition":
            # Allow holding movement keys as the new level opens, ignore other gameplay actions
            if key in (
                arcade.key.LEFT,
                arcade.key.RIGHT,
                arcade.key.UP,
                arcade.key.DOWN,
                arcade.key.W,
                arcade.key.A,
                arcade.key.S,
                arcade.key.D,
            ):
                self.held_keys.add(key)
            return

        if self.state == "victory":
            if key in (arcade.key.R, arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
                self.setup(1, reset_lives=True, world_number=1)
            return

        if self.state == "game_over":
            if key in (arcade.key.R, arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
                if self.return_to_editor is not None or settings.dev_mode:
                    self.setup(self.level_number, reset_lives=True, world_number=self.world_number)
                else:
                    self.setup(1, reset_lives=True, world_number=1)
            return

        if key == arcade.key.R:
            self.setup(self.level_number)
            return

        if key == arcade.key.SPACE:
            self._try_jump()
            return

        self.held_keys.add(key)

    def on_key_release(self, key, modifiers):
        self.held_keys.discard(key)

    def on_update(self, delta_time):
        t_upd0 = time.perf_counter()
        if settings.show_fps:
            self._fps_timer += delta_time
            self._fps_frames += 1
            if self._fps_timer >= FPS_UPDATE_INTERVAL:
                fps = self._fps_frames / self._fps_timer
                if settings.dev_mode:
                    self.fps_text.text = (
                        f"FPS: {fps:.0f} | upd {self._perf_upd_ms:.1f}ms drw {self._perf_drw_ms:.1f}ms"
                    )
                else:
                    self.fps_text.text = f"FPS: {fps:.0f}"
                self._fps_timer = 0.0
                self._fps_frames = 0

        if self.water_frame_lists:
            self._water_anim_time += min(delta_time, MAX_DELTA_TIME)

        if self.hurt_flash_timer > 0.0:
            self.hurt_flash_timer = max(0.0, self.hurt_flash_timer - delta_time)
            if self.hurt_flash_timer == 0.0:
                self._sync_hearts()
        self._update_heart_animation(delta_time)

        # Smoothly fill the treat bar and animate icon pop even on level completion
        target_fill = (self.score / self.total_treats) if self.total_treats > 0 else 0.0
        if abs(self._treat_bar_fill - target_fill) > 0.001:
            self._treat_bar_fill += (target_fill - self._treat_bar_fill) * min(1.0, delta_time * 14.0)
        else:
            self._treat_bar_fill = target_fill

        if self._treat_pop_timer > 0.0:
            self._treat_pop_timer = max(0.0, self._treat_pop_timer - delta_time)
            if self.treat_bar_icon is not None:
                pop = 1.0 + 0.30 * (self._treat_pop_timer / 0.18)
                bx, by = self._treat_icon_base_scale
                self.treat_bar_icon.scale = (bx * pop, by * pop)

        if self.state == "transition":
            self._update_level_transition(min(delta_time, MAX_DELTA_TIME))
            return

        if self.state != "playing":
            return

        dt = min(delta_time, MAX_DELTA_TIME)
        if self.invincible_timer > 0.0:
            self.invincible_timer = max(0.0, self.invincible_timer - dt)

        height_ratio = self._update_jump(dt)
        prev_x, prev_y = self.player.center_x, self.player.center_y
        step_x, step_y = self._update_player_velocity(dt)

        # Only jumping (or already being perched on furniture) lets the player move over furniture
        can_pass_furniture = self.jump_z > 0.0 or self.on_furniture
        active_physics = self.air_physics if can_pass_furniture else self.ground_physics
        hit_walls = active_physics.update()

        # Cancel velocity along any axis blocked by a wall/furniture
        if hit_walls:
            if step_x != 0 and abs(self.player.center_x - prev_x) < abs(step_x) * 0.5:
                self.vel_x = 0.0
            if step_y != 0 and abs(self.player.center_y - prev_y) < abs(step_y) * 0.5:
                self.vel_y = 0.0

        # Track perched state strictly from airborne entry; walking on the floor can never climb up
        if can_pass_furniture:
            self.on_furniture = bool(
                arcade.check_for_collision_with_list(self.player, self.furniture)
            )
        else:
            self.on_furniture = False

        # Smoothly elevate/scale the player while perched on top of furniture
        target_elev = FURNITURE_ELEVATION_RATIO if self.on_furniture else 0.0
        if abs(self._furniture_elev - target_elev) > 0.002:
            self._furniture_elev += (target_elev - self._furniture_elev) * min(1.0, dt * 16.0)
        else:
            self._furniture_elev = target_elev
        effective_height = max(height_ratio, self._furniture_elev)

        if self.powerup_timer > 0.0:
            self.powerup_timer = max(0.0, self.powerup_timer - dt)
            pulse_speed = 10.0 if self.powerup_timer <= 2.0 else 5.0
            self._powerup_pulse += dt * pulse_speed
            if self.powerup_bar_icon is not None:
                pulse = 1.0 + 0.12 * (0.5 + 0.5 * math.sin(self._powerup_pulse))
                bx, by = self._powerup_icon_base_scale
                self.powerup_bar_icon.scale = (bx * pulse, by * pulse)

        self._update_player_animation(dt)
        self._sync_player_visual(effective_height)

        # Update player, dog/plastic/lemon, and cockroach shadows
        if self.player_shadow is not None:
            sync_entity_shadow(self.player_shadow, self.player, height_ratio=effective_height)

        remaining_dogs = []
        for dog, dog_shadow in self.dog_shadow_pairs:
            dog.update_ai(dt, self.wall_grid, self.player)
            sync_entity_shadow(dog_shadow, dog)
            if (
                self.powerup_timer > 0.0
                and dog.defeatable_with_powerup
                and arcade.check_for_collision(self.player, dog)
            ):
                dog.remove_from_sprite_lists()
                dog_shadow.remove_from_sprite_lists()
                gamepad.rumble_strong(0.5, 0.14)
            else:
                remaining_dogs.append((dog, dog_shadow))
        self.dog_shadow_pairs = remaining_dogs

        remaining_cockroaches = []
        for cockroach, cockroach_shadow in self.cockroach_shadow_pairs:
            cockroach.update_ai(dt, self.wall_grid, self.player)
            sync_entity_shadow(cockroach_shadow, cockroach)
            if arcade.check_for_collision(self.player, cockroach):
                cockroach.remove_from_sprite_lists()
                cockroach_shadow.remove_from_sprite_lists()
                self.powerup_timer = COCKROACH_DURATION
                self._powerup_pulse = 0.0
                gamepad.rumble_weak(0.6, 0.15)
            else:
                remaining_cockroaches.append((cockroach, cockroach_shadow))
        self.cockroach_shadow_pairs = remaining_cockroaches

        if (
            self.powerup_timer <= 0.0
            and self.invincible_timer <= 0.0
            and not self.is_undefeatable
            and not self.on_furniture
            and self.jump_z < PLAYER_JUMP_CLEAR_HEIGHT
            and (
                arcade.check_for_collision_with_list(self.player, self.dogs)
                or arcade.check_for_collision_with_list(self.player, self.puddles)
            )
        ):
            self.lives -= 1
            self._update_hud()
            self.hurt_flash_timer = PLAYER_HURT_FLASH_DURATION

            if self.lives <= 0:
                self.state = "game_over"
                gamepad.rumble_strong(0.9, 0.35)
                self._set_banner(
                    "Game Over!",
                    "Out of lives! Press R / Enter / A to play again  |  Esc / B for menu",
                    color=arcade.color.SALMON,
                )
                return

            self.invincible_timer = PLAYER_HURT_INVINCIBLE_DURATION
            gamepad.rumble_strong(0.7, 0.18)

        # Update fleeing cats (World 3 targets) before collision check
        if self.cat_target_pairs:
            remaining_cats = []
            for cat, cat_shadow in self.cat_target_pairs:
                if cat in self.treats:
                    cat.update_ai(dt, self.wall_grid, self.player)
                    sync_entity_shadow(cat_shadow, cat)
                    remaining_cats.append((cat, cat_shadow))
            self.cat_target_pairs = remaining_cats

        # Collect treats (or catch fleeing cats in World 3)
        hit_treats = arcade.check_for_collision_with_list(self.player, self.treats)
        for treat in hit_treats:
            treat.remove_from_sprite_lists()
            treat_shadow = self.treat_shadows.pop(treat, None)
            if treat_shadow is not None:
                treat_shadow.remove_from_sprite_lists()
            self.score += 1
            self._treat_pop_timer = 0.18
            self._update_hud()
            gamepad.rumble_weak(0.35, 0.08)
        if hit_treats and self.cat_target_pairs:
            caught = set(hit_treats)
            self.cat_target_pairs = [
                pair for pair in self.cat_target_pairs if pair[0] not in caught
            ]

        if self.score == self.total_treats:
            next_target = get_next_world_level(self.world_number, self.level_number)
            if next_target is not None:
                next_world, next_level = next_target
                self._center_camera_on_player()
                self._start_level_transition(next_world, next_level)
                return
            else:
                self.state = "victory"
                self._set_banner(
                    "O  Rei  do  Petisquinho!",
                    "You cleared all worlds! Press R / A to play again  |  Esc / B for menu",
                    color=arcade.color.GOLD,
                )

        self._center_camera_on_player()
        self._update_effect_sprites()
        self._perf_upd_ms = (time.perf_counter() - t_upd0) * 1000.0

    def _update_effect_sprites(self):
        # Update only on-screen plastic aura pulse rings (zero unbuffered GL shape calls)
        if self.plastic_aura_pairs:
            cam_x, cam_y = self.camera.position
            half_w = (VIRTUAL_WIDTH / 2) / self.camera.zoom
            half_h = (VIRTUAL_HEIGHT / 2) / self.camera.zoom
            ring_w = get_ring_texture().width

            for plastic, outer_ring, pulse_ring in self.plastic_aura_pairs:
                r = plastic.pull_radius
                visible = (
                    abs(plastic.center_x - cam_x) <= half_w + r
                    and abs(plastic.center_y - cam_y) <= half_h + r
                )
                outer_ring.visible = visible
                if not visible:
                    pulse_ring.visible = False
                    continue

                pulse_radius = r * (1.0 - plastic._pulse_phase)
                if pulse_radius > 12.0:
                    pulse_ring.visible = True
                    pulse_ring.scale = (pulse_radius * 2) / ring_w
                    pulse_ring.alpha = int(125 * math.sin(plastic._pulse_phase * math.pi))
                else:
                    pulse_ring.visible = False

        # Update player yellow glow sprite when cockroach power-up is active
        if self.player_glow is not None:
            if self.powerup_timer > 0.0 and self.player_visual is not None:
                pulse = 0.5 + 0.5 * math.sin(self._powerup_pulse)
                glow_diam = PLAYER_SIZE * (1.75 + 0.25 * pulse)
                self.player_glow.visible = True
                self.player_glow.position = self.player_visual.position
                self.player_glow.scale = glow_diam / self.player_glow.texture.width
                self.player_glow.alpha = int(160 + 60 * pulse)
            else:
                self.player_glow.visible = False

    def _draw_treat_bar(self):
        ratio = max(0.0, min(1.0, self._treat_bar_fill))
        bar_w = TREAT_BAR_WIDTH
        bar_h = TREAT_BAR_HEIGHT
        left = VIRTUAL_WIDTH - 30 - bar_w
        bottom = (VIRTUAL_HEIGHT - 44) - bar_h / 2

        # Dark background + golden fill with subtle top sheen + crisp border
        arcade.draw_lbwh_rectangle_filled(left, bottom, bar_w, bar_h, (20, 20, 24, 210))
        fill_w = max(0.0, (bar_w - 6) * ratio)
        if fill_w > 0.0:
            arcade.draw_lbwh_rectangle_filled(
                left + 3,
                bottom + 3,
                fill_w,
                bar_h - 6,
                TREAT_COLOR,
            )
            arcade.draw_lbwh_rectangle_filled(
                left + 3,
                bottom + bar_h - 9,
                fill_w,
                6,
                (255, 245, 160, 170),
            )
        arcade.draw_lbwh_rectangle_outline(
            left, bottom, bar_w, bar_h, arcade.color.BLACK, border_width=4
        )
        arcade.draw_lbwh_rectangle_outline(
            left + 2, bottom + 2, bar_w - 4, bar_h - 4, arcade.color.GOLD, border_width=2
        )
        self.treat_icon_sprites.draw(pixelated=PIXELATED_SPRITES)

    def _draw_powerup_bar(self):
        if self.powerup_timer <= 0.0:
            return
        ratio = max(0.0, min(1.0, self.powerup_timer / COCKROACH_DURATION))
        icon_h = 40
        icon_w = max(16, round(icon_h * (COCKROACH_WIDTH / max(1, COCKROACH_HEIGHT))))
        bar_w = 360
        bar_h = 26
        gap = 12
        total_w = icon_w + gap + bar_w
        left = (VIRTUAL_WIDTH - total_w) / 2 + icon_w + gap
        bottom = (VIRTUAL_HEIGHT - 44) - bar_h / 2

        # Dark background + yellow/orange fill with subtle sheen + crisp border
        arcade.draw_lbwh_rectangle_filled(left, bottom, bar_w, bar_h, (20, 20, 24, 210))
        fill_w = max(0.0, (bar_w - 6) * ratio)
        if fill_w > 0.0:
            fill_color = (255, 120, 40) if self.powerup_timer <= 2.0 else POWERUP_GLOW_COLOR
            arcade.draw_lbwh_rectangle_filled(
                left + 3,
                bottom + 3,
                fill_w,
                bar_h - 6,
                fill_color,
            )
            arcade.draw_lbwh_rectangle_filled(
                left + 3,
                bottom + bar_h - 9,
                fill_w,
                6,
                (255, 250, 190, 170),
            )
        arcade.draw_lbwh_rectangle_outline(
            left, bottom, bar_w, bar_h, arcade.color.BLACK, border_width=4
        )
        arcade.draw_lbwh_rectangle_outline(
            left + 2, bottom + 2, bar_w - 4, bar_h - 4, arcade.color.GOLD, border_width=2
        )
        self.powerup_icon_sprites.draw(pixelated=PIXELATED_SPRITES)

    def _player_screen_pos(self) -> tuple[float, float]:
        if self.player is None:
            return VIRTUAL_WIDTH / 2, VIRTUAL_HEIGHT / 2
        cam_x, cam_y = self.camera.position
        sx = VIRTUAL_WIDTH / 2 + (self.player.center_x - cam_x) * self.camera.zoom
        sy = VIRTUAL_HEIGHT / 2 + (self.player.center_y - cam_y) * self.camera.zoom
        return (
            max(0.0, min(float(VIRTUAL_WIDTH), sx)),
            max(0.0, min(float(VIRTUAL_HEIGHT), sy)),
        )

    def _start_level_transition(self, next_world: int, next_level: int):
        self.state = "transition"
        self._transition_phase = "closing"
        self._transition_timer = 0.0
        self._transition_next_world = next_world
        self._transition_next_level = next_level
        self._transition_center = self._player_screen_pos()
        gamepad.rumble_weak(0.45, 0.14)

    def _update_level_transition(self, dt: float):
        self._transition_timer += dt
        if self._transition_phase == "closing":
            if self._transition_timer >= LEVEL_TRANSITION_CLOSE_DURATION:
                next_world = self._transition_next_world
                next_level = self._transition_next_level
                entering_new_world = next_world != self.world_number
                if entering_new_world:
                    world_slides = get_world_slides(next_world)
                    if world_slides:
                        from slides import IntroSlidesView

                        def _enter_next_world():
                            self.setup(next_level, reset_lives=False, world_number=next_world)
                            self.window.show_view(self)

                        self.window.show_view(
                            IntroSlidesView(world_slides, on_finish=_enter_next_world)
                        )
                        return
                self.setup(next_level, reset_lives=False, world_number=next_world)
                self.state = "transition"
                self._transition_phase = "hold"
                self._transition_timer = 0.0
                self._transition_center = self._player_screen_pos()
        elif self._transition_phase == "hold":
            if self._transition_timer >= LEVEL_TRANSITION_HOLD_DURATION:
                self._transition_phase = "opening"
                self._transition_timer = 0.0
        elif self._transition_phase == "opening":
            if self._transition_timer >= LEVEL_TRANSITION_OPEN_DURATION:
                self.state = "playing"
                self._transition_phase = ""
                self._transition_timer = 0.0

    def _draw_level_transition(self):
        cx, cy = self._transition_center
        max_r = (
            max(
                math.hypot(cx, cy),
                math.hypot(VIRTUAL_WIDTH - cx, cy),
                math.hypot(cx, VIRTUAL_HEIGHT - cy),
                math.hypot(VIRTUAL_WIDTH - cx, VIRTUAL_HEIGHT - cy),
            )
            + 16.0
        )

        if self._transition_phase == "closing":
            t = min(1.0, self._transition_timer / max(1e-3, LEVEL_TRANSITION_CLOSE_DURATION))
            open_frac = (1.0 - t) ** 2
        elif self._transition_phase == "opening":
            t = min(1.0, self._transition_timer / max(1e-3, LEVEL_TRANSITION_OPEN_DURATION))
            open_frac = t ** 2
        else:
            open_frac = 0.0

        radius = max_r * open_frac
        mask_color = (12, 12, 16, 255)

        if radius <= 2.0:
            arcade.draw_lbwh_rectangle_filled(0, 0, VIRTUAL_WIDTH, VIRTUAL_HEIGHT, mask_color)
            return

        sprite_size = radius / self._iris_hole_ratio
        half = sprite_size / 2.0
        inset = min(2.0, (half - radius) * 0.5)

        l = max(0.0, min(float(VIRTUAL_WIDTH), cx - half + inset))
        r = max(0.0, min(float(VIRTUAL_WIDTH), cx + half - inset))
        b = max(0.0, min(float(VIRTUAL_HEIGHT), cy - half + inset))
        t = max(0.0, min(float(VIRTUAL_HEIGHT), cy + half - inset))

        if l > 0.0:
            arcade.draw_lbwh_rectangle_filled(0, 0, l, VIRTUAL_HEIGHT, mask_color)
        if r < VIRTUAL_WIDTH:
            arcade.draw_lbwh_rectangle_filled(r, 0, VIRTUAL_WIDTH - r, VIRTUAL_HEIGHT, mask_color)
        if b > 0.0 and r > l:
            arcade.draw_lbwh_rectangle_filled(l, 0, r - l, b, mask_color)
        if t < VIRTUAL_HEIGHT and r > l:
            arcade.draw_lbwh_rectangle_filled(l, t, r - l, VIRTUAL_HEIGHT - t, mask_color)

        self._iris_sprite.position = (cx, cy)
        scale = sprite_size / self._iris_sprite.texture.width
        self._iris_sprite.scale = (scale, scale)
        self._iris_sprites.draw()

    def _draw_hurt_effect(self):
        if self.hurt_flash_timer <= 0.0:
            return
        ratio = max(0.0, min(1.0, self.hurt_flash_timer / PLAYER_HURT_FLASH_DURATION))
        # Translucent red wash + bold crimson vignette frame fading smoothly
        arcade.draw_lbwh_rectangle_filled(
            0, 0, VIRTUAL_WIDTH, VIRTUAL_HEIGHT, (220, 20, 20, int(110 * ratio))
        )
        arcade.draw_lbwh_rectangle_outline(
            12,
            12,
            VIRTUAL_WIDTH - 24,
            VIRTUAL_HEIGHT - 24,
            (255, 30, 30, int(210 * ratio)),
            border_width=24,
        )

    def on_draw(self):
        t_drw0 = time.perf_counter()
        vp = self.camera.viewport.lbwh_int
        fb_w, fb_h = self.window.get_framebuffer_size()
        if vp != (0, 0, fb_w, fb_h):
            self.clear(arcade.color.BLACK)
        self.clear(GAME_BG_COLOR, viewport=vp)

        # Draw top-down world
        with self.camera.activate():
            if self.water_frame_lists:
                w_idx = int(self._water_anim_time * self._water_anim_fps) % len(
                    self.water_frame_lists
                )
                self.water_frame_lists[w_idx].draw(pixelated=PIXELATED_SPRITES)
            if self.bg_texture is not None and self.bg_rect is not None:
                arcade.draw_texture_rect(
                    self.bg_texture,
                    self.bg_rect,
                    blend=bool(self.water_frame_lists),
                    pixelated=PIXELATED_SPRITES,
                    atlas=self.bg_atlas,
                )
            if self.puddles:
                self.puddles.draw(pixelated=PIXELATED_SPRITES)
            if self.aura_sprites:
                self.aura_sprites.draw()
            if self.furniture_shadows:
                self.furniture_shadows.draw(pixelated=PIXELATED_SPRITES)
            self.walls.draw(pixelated=PIXELATED_SPRITES)
            if self.furniture:
                self.furniture.draw(pixelated=PIXELATED_SPRITES)
            self.entity_shadows.draw(pixelated=PIXELATED_SPRITES)
            self.treats.draw(pixelated=PIXELATED_SPRITES)
            self.cockroaches.draw(pixelated=PIXELATED_SPRITES)
            self.dogs.draw(pixelated=PIXELATED_SPRITES)
            if self.powerup_timer > 0.0:
                self.glow_sprites.draw()
            self.player_list.draw(pixelated=PIXELATED_SPRITES)

        # Draw fixed HUD
        with self.gui_camera.activate():
            self._draw_hurt_effect()
            self.heart_sprites.draw(pixelated=PIXELATED_SPRITES)
            self._draw_treat_bar()
            if settings.dev_mode and self.dev_text.text:
                self.dev_text.draw()
            self._draw_powerup_bar()
            if settings.show_fps:
                self.fps_text.draw()
            if self.state in ("victory", "game_over"):
                self.banner_text.draw()
                self.sub_banner_text.draw()
            if self.state == "transition":
                self._draw_level_transition()
        self._perf_drw_ms = (time.perf_counter() - t_drw0) * 1000.0
