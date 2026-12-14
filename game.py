import math
from pathlib import Path
import time
import arcade
from config import (
    CAMERA_ZOOM,
    CHARACTERS,
    COCKROACH_DURATION,
    COCKROACH_SPEED_MULT,
    DOG_CHASE_STEP_PER_LEVEL,
    DOG_SPEED_STEP_PER_LEVEL,
    FPS_UPDATE_INTERVAL,
    GAME_BG_COLOR,
    LEVELS_DIR,
    MAX_DELTA_TIME,
    PIXELATED_SPRITES,
    PLASTIC_AIR_FACTOR,
    PLASTIC_AURA_COLOR,
    PLAYER_ACCELERATION,
    PLAYER_FRICTION,
    PLAYER_JUMP_CLEAR_HEIGHT,
    PLAYER_JUMP_COOLDOWN,
    PLAYER_JUMP_GRAVITY,
    PLAYER_JUMP_SCALE_BOOST,
    PLAYER_JUMP_SPEED,
    PLAYER_SIZE,
    PLAYER_SPEED,
    POWERUP_GLOW_COLOR,
    TILE_SIZE,
    TREAT_COLOR,
    TREAT_SIZE,
    TREAT_SPRITE,
    VIRTUAL_HEIGHT,
    VIRTUAL_WIDTH,
    WALL_COLOR,
    WALL_SPRITE,
)
from gamepad import gamepad
from settings import settings
from sprites import (
    WallGrid,
    build_baked_floor_texture,
    clear_texture_cache,
    create_cockroach_sprite,
    create_dog_sprite,
    create_entity_shadow,
    create_player_sprite,
    create_sprite,
    get_glow_texture,
    get_ring_texture,
    sync_entity_shadow,
)
from ui import OutlinedText, create_virtual_camera, update_virtual_camera


def load_level_map(level_file: Path) -> list[str]:
    lines = level_file.read_text(encoding="utf-8").splitlines()
    return [line for line in lines if line]


def get_available_levels() -> list[int]:
    levels = []
    for path in LEVELS_DIR.glob("*.txt"):
        if path.stem.isdigit():
            levels.append(int(path.stem))
    return sorted(levels)


class GameView(arcade.View):
    def __init__(self, character: dict | None = None, return_to_editor: int | None = None):
        super().__init__()
        self.character = character or CHARACTERS[0]
        self.return_to_editor = return_to_editor
        self.camera = create_virtual_camera(self.window, zoom=CAMERA_ZOOM)
        self.gui_camera = create_virtual_camera(self.window, zoom=1.0)

        self.bg_texture: arcade.Texture | None = None
        self.bg_atlas: arcade.DefaultTextureAtlas | None = None
        self.bg_rect: arcade.Rect | None = None
        self.aura_sprites = arcade.SpriteList()
        self.glow_sprites = arcade.SpriteList()
        self.entity_shadows = arcade.SpriteList()
        self.player_list = arcade.SpriteList()
        self.walls = arcade.SpriteList(use_spatial_hash=True)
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
        self.treat_shadows: dict[arcade.Sprite, arcade.Sprite] = {}
        self.wall_grid: WallGrid | None = None
        self.physics_engine = None
        self._perf_upd_ms = 0.0
        self._perf_drw_ms = 0.0
        self.level_number = 1
        self.total_levels = len(get_available_levels()) or 1
        self.state = "playing"  # playing | level_complete | victory | game_over
        self.map_width = 0
        self.map_height = 0
        self.score = 0
        self.total_treats = 0

        self.held_keys = set()
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.jump_z = 0.0
        self.jump_vz = 0.0
        self.jump_cooldown = 0.0
        self.jump_peak = (PLAYER_JUMP_SPEED ** 2) / (2.0 * PLAYER_JUMP_GRAVITY)
        self.powerup_timer = 0.0
        self._powerup_pulse = 0.0
        self._powerup_last_label = ""

        self.hud_text = OutlinedText(
            "Level 1 / 1   |   Petiscos: 0 / 0",
            30,
            VIRTUAL_HEIGHT - 56,
            arcade.color.WHITE,
            font_size=32,
        )
        self.fps_text = OutlinedText(
            "FPS: --",
            VIRTUAL_WIDTH - 30,
            VIRTUAL_HEIGHT - 56,
            arcade.color.LIGHT_GRAY,
            font_size=26,
            anchor_x="right",
        )
        self.powerup_text = OutlinedText(
            "POWER 10.0s",
            VIRTUAL_WIDTH / 2,
            VIRTUAL_HEIGHT - 44,
            arcade.color.GOLD,
            font_size=24,
            anchor_x="center",
        )
        self._fps_timer = 0.0
        self._fps_frames = 0
        self.banner_text = OutlinedText(
            "",
            VIRTUAL_WIDTH / 2,
            VIRTUAL_HEIGHT / 2 + 24,
            arcade.color.GOLD,
            font_size=52,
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

    def _update_hud(self):
        if settings.dev_mode:
            prefix = "[DEV | UNDEFEATABLE] " if settings.dev_undefeatable else "[DEV] "
        else:
            prefix = ""
        self.hud_text.text = (
            f"{prefix}Level {self.level_number} / {self.total_levels}"
            f"   |   Petiscos: {self.score} / {self.total_treats}"
        )

    def setup(self, level_number: int = 1):
        clear_texture_cache()
        available_levels = get_available_levels()
        self.total_levels = len(available_levels) or 1
        self.level_number = level_number
        self.state = "playing"

        self.aura_sprites = arcade.SpriteList()
        self.glow_sprites = arcade.SpriteList()
        self.entity_shadows = arcade.SpriteList()
        self.player_list = arcade.SpriteList()
        self.walls = arcade.SpriteList(use_spatial_hash=True)
        self.treats = arcade.SpriteList(use_spatial_hash=True)
        self.cockroaches = arcade.SpriteList()
        self.dogs = arcade.SpriteList()
        self.player_visual = None
        self.player_glow = None
        self.player_shadow = None
        self.dog_shadow_pairs = []
        self.plastic_aura_pairs = []
        self.cockroach_shadow_pairs = []
        self.treat_shadows = {}
        self.score = 0
        self.held_keys.clear()
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.jump_z = 0.0
        self.jump_vz = 0.0
        self.jump_cooldown = 0.0
        self.powerup_timer = 0.0
        self._powerup_pulse = 0.0
        self._powerup_last_label = ""

        difficulty_tier = max(0, level_number - 2)
        dog_speed_mult = 1.0 + difficulty_tier * DOG_SPEED_STEP_PER_LEVEL
        dog_chase_mult = 1.0 + difficulty_tier * DOG_CHASE_STEP_PER_LEVEL

        level_map = load_level_map(LEVELS_DIR / f"{level_number}.txt")
        rows = len(level_map)
        cols = max(len(row) for row in level_map)
        self.map_width = cols * TILE_SIZE
        self.map_height = rows * TILE_SIZE
        self.wall_grid = WallGrid(level_map, TILE_SIZE)

        # Bake static floor + wall shadows into a single opaque GPU texture
        self.bg_texture = build_baked_floor_texture(level_map)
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

        for row_idx, row in enumerate(level_map):
            # Flip Y so row 0 of the level file is at the top of the map
            y = (rows - 1 - row_idx) * TILE_SIZE + TILE_SIZE / 2
            for col_idx, cell in enumerate(row):
                x = col_idx * TILE_SIZE + TILE_SIZE / 2

                if cell == "#":
                    wall = create_sprite(
                        WALL_SPRITE,
                        TILE_SIZE,
                        TILE_SIZE,
                        x,
                        y,
                        WALL_COLOR,
                    )
                    self.walls.append(wall)
                elif cell == "P":
                    self.player = create_player_sprite(
                        center_x=x,
                        center_y=y,
                        sprite_path=self.character["sprite"],
                        fallback_color=self.character["color"],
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
                    treat = create_sprite(
                        TREAT_SPRITE,
                        TREAT_SIZE,
                        TREAT_SIZE,
                        x,
                        y,
                        TREAT_COLOR,
                        fallback_angle=45,
                    )
                    self.treats.append(treat)
                    treat_shadow = create_entity_shadow(treat)
                    self.entity_shadows.append(treat_shadow)
                    self.treat_shadows[treat] = treat_shadow
                elif cell == "C":
                    cockroach = create_cockroach_sprite(center_x=x, center_y=y)
                    self.cockroaches.append(cockroach)
                    cockroach_shadow = create_entity_shadow(cockroach)
                    self.entity_shadows.append(cockroach_shadow)
                    self.cockroach_shadow_pairs.append((cockroach, cockroach_shadow))
                elif cell in ("H", "V", "E", "R", "S", "B"):
                    behavior = {
                        "H": "horizontal",
                        "V": "vertical",
                        "E": "roam",
                        "R": "random",
                        "S": "plastic",
                        "B": "lemon",
                    }[cell]
                    dog = create_dog_sprite(
                        x,
                        y,
                        behavior=behavior,
                        speed_multiplier=dog_speed_mult,
                        chase_multiplier=dog_chase_mult,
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

        self.physics_engine = arcade.PhysicsEngineSimple(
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

        # Apply pull forces from stationary plastics (ignored while invincible)
        if self.powerup_timer <= 0.0:
            pull_scale = PLASTIC_AIR_FACTOR if self.jump_z >= PLAYER_JUMP_CLEAR_HEIGHT else 1.0
            for hazard in self.dogs:
                ax, ay = hazard.get_pull_force(self.player)
                if ax != 0.0 or ay != 0.0:
                    self.vel_x += ax * pull_scale * dt
                    self.vel_y += ay * pull_scale * dt

        step_x = self.vel_x * dt
        step_y = self.vel_y * dt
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

    def _sync_player_visual(self, height_ratio: float):
        if self.player_visual is None:
            return
        scale_mult = 1.0 + PLAYER_JUMP_SCALE_BOOST * height_ratio
        base_sx, base_sy = self.player.scale
        self.player_visual.scale = (base_sx * scale_mult, base_sy * scale_mult)
        self.player_visual.center_x = self.player.center_x
        self.player_visual.center_y = self.player.center_y + self.jump_z * 0.45
        self.player_visual.angle = self.player.angle

    def _set_banner(self, title: str, subtitle: str, color=arcade.color.GOLD):
        self.banner_text.text = title
        self.banner_text.color = color
        self.sub_banner_text.text = subtitle

    def _switch_dev_level(self, delta: int) -> None:
        levels = get_available_levels()
        if not levels:
            return
        idx = levels.index(self.level_number) if self.level_number in levels else 0
        next_level = levels[(idx + delta) % len(levels)]
        self.setup(next_level)

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ESCAPE:
            if self.return_to_editor is not None:
                from level_editor import LevelEditorView

                self.window.show_view(LevelEditorView(level_number=self.return_to_editor))
            else:
                from menu import MenuView

                self.window.show_view(MenuView())
            return

        if settings.dev_mode:
            if arcade.key.KEY_1 <= key <= arcade.key.KEY_9:
                target = key - arcade.key.KEY_1 + 1
                if (LEVELS_DIR / f"{target}.txt").is_file():
                    self.setup(target)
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

        if self.state == "level_complete":
            if key in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
                self.setup(self.level_number + 1)
            elif key == arcade.key.R:
                self.setup(self.level_number)
            return

        if self.state == "victory":
            if key in (arcade.key.R, arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
                self.setup(1)
            return

        if self.state == "game_over":
            if key in (arcade.key.R, arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
                self.setup(self.level_number)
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

        if self.state != "playing":
            return

        dt = min(delta_time, MAX_DELTA_TIME)
        prev_x, prev_y = self.player.center_x, self.player.center_y
        step_x, step_y = self._update_player_velocity(dt)
        hit_walls = self.physics_engine.update()

        # Cancel velocity along any axis blocked by a wall
        if hit_walls:
            if step_x != 0 and abs(self.player.center_x - prev_x) < abs(step_x) * 0.5:
                self.vel_x = 0.0
            if step_y != 0 and abs(self.player.center_y - prev_y) < abs(step_y) * 0.5:
                self.vel_y = 0.0

        if self.powerup_timer > 0.0:
            self.powerup_timer = max(0.0, self.powerup_timer - dt)
            pulse_speed = 10.0 if self.powerup_timer <= 2.0 else 5.0
            self._powerup_pulse += dt * pulse_speed
            label = f"BARATA POWER  {self.powerup_timer:.1f}s"
            if label != self._powerup_last_label:
                self.powerup_text.text = label
                self._powerup_last_label = label

        height_ratio = self._update_jump(dt)
        self._sync_player_visual(height_ratio)

        # Update player, dog/plastic/lemon, and cockroach shadows
        if self.player_shadow is not None:
            sync_entity_shadow(self.player_shadow, self.player, height_ratio=height_ratio)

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
                self._powerup_last_label = ""
                gamepad.rumble_weak(0.6, 0.15)
            else:
                remaining_cockroaches.append((cockroach, cockroach_shadow))
        self.cockroach_shadow_pairs = remaining_cockroaches

        if (
            self.powerup_timer <= 0.0
            and not self.is_undefeatable
            and self.jump_z < PLAYER_JUMP_CLEAR_HEIGHT
            and arcade.check_for_collision_with_list(self.player, self.dogs)
        ):
            self.state = "game_over"
            gamepad.rumble_strong(0.8, 0.25)
            self._set_banner(
                "Caught!",
                f"Press R / Enter / A to retry Level {self.level_number}  |  Esc / B for menu",
                color=arcade.color.SALMON,
            )
            return

        # Collect treats
        hit_treats = arcade.check_for_collision_with_list(self.player, self.treats)
        for treat in hit_treats:
            treat.remove_from_sprite_lists()
            treat_shadow = self.treat_shadows.pop(treat, None)
            if treat_shadow is not None:
                treat_shadow.remove_from_sprite_lists()
            self.score += 1
            self._update_hud()
            gamepad.rumble_weak(0.35, 0.08)

        if self.score == self.total_treats:
            next_level_file = LEVELS_DIR / f"{self.level_number + 1}.txt"
            if next_level_file.is_file():
                self.state = "level_complete"
                self._set_banner(
                    f"Level {self.level_number} Complete!",
                    f"Press Enter / Space / A for Level {self.level_number + 1}",
                    color=arcade.color.GOLD,
                )
            else:
                self.state = "victory"
                self._set_banner(
                    "O Rei do Petisquinho!",
                    "You cleared all levels! Press R / A to play again  |  Esc / B for menu",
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

    def _draw_powerup_bar(self):
        if self.powerup_timer <= 0.0:
            return
        ratio = max(0.0, min(1.0, self.powerup_timer / COCKROACH_DURATION))
        bar_w = 360
        bar_h = 24
        left = (VIRTUAL_WIDTH - bar_w) / 2
        bottom = VIRTUAL_HEIGHT - 82

        # Dark background + yellow/orange fill + crisp border
        arcade.draw_lbwh_rectangle_filled(left, bottom, bar_w, bar_h, (20, 20, 24, 210))
        if ratio > 0.0:
            fill_color = (255, 120, 40) if self.powerup_timer <= 2.0 else POWERUP_GLOW_COLOR
            arcade.draw_lbwh_rectangle_filled(
                left + 3,
                bottom + 3,
                max(0.0, (bar_w - 6) * ratio),
                bar_h - 6,
                fill_color,
            )
        arcade.draw_lbwh_rectangle_outline(
            left, bottom, bar_w, bar_h, arcade.color.BLACK, border_width=4
        )
        arcade.draw_lbwh_rectangle_outline(
            left + 2, bottom + 2, bar_w - 4, bar_h - 4, arcade.color.GOLD, border_width=2
        )
        self.powerup_text.draw()

    def on_draw(self):
        t_drw0 = time.perf_counter()
        vp = self.camera.viewport.lbwh_int
        fb_w, fb_h = self.window.get_framebuffer_size()
        if vp != (0, 0, fb_w, fb_h):
            self.clear(arcade.color.BLACK)
        self.clear(GAME_BG_COLOR, viewport=vp)

        # Draw top-down world
        with self.camera.activate():
            if self.bg_texture is not None and self.bg_rect is not None:
                arcade.draw_texture_rect(
                    self.bg_texture,
                    self.bg_rect,
                    blend=False,
                    pixelated=PIXELATED_SPRITES,
                    atlas=self.bg_atlas,
                )
            if self.aura_sprites:
                self.aura_sprites.draw()
            self.entity_shadows.draw(pixelated=PIXELATED_SPRITES)
            self.walls.draw(pixelated=PIXELATED_SPRITES)
            self.treats.draw(pixelated=PIXELATED_SPRITES)
            self.cockroaches.draw(pixelated=PIXELATED_SPRITES)
            self.dogs.draw(pixelated=PIXELATED_SPRITES)
            if self.powerup_timer > 0.0:
                self.glow_sprites.draw()
            self.player_list.draw(pixelated=PIXELATED_SPRITES)

        # Draw fixed HUD
        with self.gui_camera.activate():
            self.hud_text.draw()
            self._draw_powerup_bar()
            if settings.show_fps:
                self.fps_text.draw()
            if self.state != "playing":
                self.banner_text.draw()
                self.sub_banner_text.draw()
        self._perf_drw_ms = (time.perf_counter() - t_drw0) * 1000.0
