import math
import arcade
from config import (
    CAMERA_ZOOM,
    CHARACTERS,
    MENU_BG_COLOR,
    PIXELATED_SPRITES,
    PLAYER_SIZE,
    TITLE_FONT_NAME,
    VIRTUAL_HEIGHT,
    VIRTUAL_WIDTH,
)
from game import GameView
from settings import settings
from slides import IntroSlidesView
from sprites import clear_texture_cache, create_sprite, get_player_animation_textures
from ui import OutlinedText, create_virtual_camera, update_virtual_camera
from worlds import get_all_world_levels, get_world, get_world_levels, get_world_slides, get_worlds

CARD_WIDTH = 280
CARD_HEIGHT = 360
CARD_GAP = 50
CARD_BOTTOM = 360
PREVIEW_SIZE = PLAYER_SIZE * CAMERA_ZOOM

CARD_BG_COLOR = (36, 46, 56)
CARD_SELECTED_BG_COLOR = (54, 68, 84)
CARD_BORDER_COLOR = (100, 115, 130)


class CharacterSelectView(arcade.View):
    def __init__(self, selected_index: int = 0):
        super().__init__()
        self.gui_camera = create_virtual_camera(self.window)
        self.selected_index = selected_index % len(CHARACTERS)
        self.worlds = [w for w in get_worlds() if get_world_levels(w["id"])] or [get_world(1)]
        self.selected_world_idx = 0
        self.all_world_levels = get_all_world_levels() or [(1, 1)]
        self.selected_level_idx = 0

        clear_texture_cache()
        self.preview_sprites = arcade.SpriteList()
        self.preview_base_scales: list[tuple[float, float]] = []
        self.preview_idle_frames: list[list[arcade.Texture]] = []
        self._anim_time = 0.0
        self.card_rects: list[tuple[float, float, float, float]] = []
        self.badge_texts: list[OutlinedText] = []
        self.name_texts: list[OutlinedText] = []

        count = len(CHARACTERS)
        total_w = count * CARD_WIDTH + (count - 1) * CARD_GAP
        start_x = (VIRTUAL_WIDTH - total_w) / 2

        for i, char in enumerate(CHARACTERS):
            left = start_x + i * (CARD_WIDTH + CARD_GAP)
            cx = left + CARD_WIDTH / 2
            self.card_rects.append((left, CARD_BOTTOM, CARD_WIDTH, CARD_HEIGHT))

            preview = create_sprite(
                char["sprite"],
                PREVIEW_SIZE,
                PREVIEW_SIZE,
                center_x=cx,
                center_y=CARD_BOTTOM + 195,
                fallback_color=char["color"],
            )
            self.preview_sprites.append(preview)
            self.preview_base_scales.append(preview.scale)
            idle_frames, _ = get_player_animation_textures(char["sprite"])
            self.preview_idle_frames.append(idle_frames)

            self.badge_texts.append(
                OutlinedText(
                    f"#{i + 1}",
                    cx,
                    CARD_BOTTOM + CARD_HEIGHT - 46,
                    arcade.color.LIGHT_GRAY,
                    font_size=22,
                    anchor_x="center",
                )
            )
            self.name_texts.append(
                OutlinedText(
                    char["name"],
                    cx,
                    CARD_BOTTOM + 42,
                    arcade.color.LIGHT_GRAY,
                    font_size=30,
                    anchor_x="center",
                )
            )

        self.title_text = OutlinedText(
            "Choose Your Character",
            VIRTUAL_WIDTH / 2,
            VIRTUAL_HEIGHT * 0.80,
            arcade.color.WHITE,
            font_size=52,
            font_name=TITLE_FONT_NAME,
            anchor_x="center",
        )
        self.level_text = OutlinedText(
            "",
            VIRTUAL_WIDTH / 2,
            265,
            arcade.color.CYAN,
            font_size=32,
            anchor_x="center",
        )
        if settings.dev_mode:
            controls_hint = (
                "Left/Right: character  |  Up/Down: world & level  |  Enter/A: play  |  Esc/B: back"
            )
        elif len(self.worlds) > 1:
            controls_hint = (
                "Left/Right: character  |  Up/Down: world  |  Enter/A: play  |  Esc/B: back"
            )
        else:
            controls_hint = (
                "Left/Right, 1-5 or Stick/D-Pad to select  |  Enter/A to play  |  Esc/B to go back"
            )
        self.controls_text = OutlinedText(
            controls_hint,
            VIRTUAL_WIDTH / 2,
            165,
            arcade.color.LIGHT_GRAY,
            font_size=22,
            anchor_x="center",
        )
        self._refresh_selection()

    def _refresh_selection(self):
        for i, (badge, name) in enumerate(zip(self.badge_texts, self.name_texts)):
            if i == self.selected_index:
                badge.color = arcade.color.GOLD
                name.color = arcade.color.GOLD
            else:
                badge.color = arcade.color.LIGHT_GRAY
                name.color = arcade.color.LIGHT_GRAY

        if settings.dev_mode:
            wid, lvl = self.all_world_levels[self.selected_level_idx]
            w_name = get_world(wid)["name"]
            w_total = len(get_world_levels(wid)) or 1
            self.level_text.text = f"[DEV]  < {w_name}  |  Level {lvl} / {w_total} >"
        else:
            world = self.worlds[self.selected_world_idx]
            if len(self.worlds) > 1:
                self.level_text.text = f"< {world['name']} >"
            else:
                self.level_text.text = world["name"]

    def _start_game(self):
        selected_char = CHARACTERS[self.selected_index]
        if settings.dev_mode:
            start_world, start_level = self.all_world_levels[self.selected_level_idx]
        else:
            start_world = self.worlds[self.selected_world_idx]["id"]
            w_levels = get_world_levels(start_world)
            start_level = w_levels[0] if w_levels else 1

        def launch_level():
            game_view = GameView(character=selected_char, world_number=start_world)
            game_view.setup(start_level, world_number=start_world)
            self.window.show_view(game_view)

        slide_paths = get_world_slides(start_world)
        if slide_paths:
            self.window.show_view(IntroSlidesView(slide_paths, on_finish=launch_level))
        else:
            launch_level()

    def _go_back(self):
        from menu import MenuView

        self.window.show_view(MenuView())

    def on_show_view(self):
        self.window.background_color = MENU_BG_COLOR
        update_virtual_camera(self.gui_camera, self.window)

    def on_resize(self, width: int, height: int):
        update_virtual_camera(self.gui_camera, self.window)

    def on_update(self, delta_time):
        self._anim_time += delta_time
        for i, sprite in enumerate(self.preview_sprites):
            frames = self.preview_idle_frames[i]
            bx, by = self.preview_base_scales[i]
            if i == self.selected_index:
                if frames:
                    tex = frames[int(self._anim_time * 4.5) % len(frames)]
                    if sprite.texture is not tex:
                        sprite.texture = tex
                breath = math.sin(self._anim_time * 3.2)
                sprite.scale = (bx * (1.0 + breath * 0.03), by * (1.0 - breath * 0.025))
                sprite.angle = math.sin(self._anim_time * 2.0) * 2.5
            else:
                if frames and sprite.texture is not frames[0]:
                    sprite.texture = frames[0]
                if sprite.scale != (bx, by):
                    sprite.scale = (bx, by)
                if sprite.angle != 0.0:
                    sprite.angle = 0.0

    def on_draw(self):
        self.clear(arcade.color.BLACK)
        self.clear(MENU_BG_COLOR, viewport=self.gui_camera.viewport.lbwh_int)

        with self.gui_camera.activate():
            self.title_text.draw()

            for i, (left, bottom, width, height) in enumerate(self.card_rects):
                selected = i == self.selected_index
                bg = CARD_SELECTED_BG_COLOR if selected else CARD_BG_COLOR
                border = arcade.color.GOLD if selected else CARD_BORDER_COLOR
                border_w = 5 if selected else 2

                arcade.draw_lbwh_rectangle_filled(left, bottom, width, height, bg)
                arcade.draw_lbwh_rectangle_outline(
                    left, bottom, width, height, border, border_width=border_w
                )

            self.preview_sprites.draw(pixelated=PIXELATED_SPRITES)

            for badge, name in zip(self.badge_texts, self.name_texts):
                badge.draw()
                name.draw()

            self.level_text.draw()
            self.controls_text.draw()

    def on_key_press(self, key, modifiers):
        if key in (arcade.key.LEFT, arcade.key.A):
            self.selected_index = (self.selected_index - 1) % len(CHARACTERS)
            self._refresh_selection()
        elif key in (arcade.key.RIGHT, arcade.key.D):
            self.selected_index = (self.selected_index + 1) % len(CHARACTERS)
            self._refresh_selection()
        elif settings.dev_mode and key in (arcade.key.UP, arcade.key.W):
            self.selected_level_idx = (self.selected_level_idx + 1) % len(self.all_world_levels)
            self._refresh_selection()
        elif settings.dev_mode and key in (arcade.key.DOWN, arcade.key.S):
            self.selected_level_idx = (self.selected_level_idx - 1) % len(self.all_world_levels)
            self._refresh_selection()
        elif len(self.worlds) > 1 and key in (arcade.key.UP, arcade.key.W):
            self.selected_world_idx = (self.selected_world_idx + 1) % len(self.worlds)
            self._refresh_selection()
        elif len(self.worlds) > 1 and key in (arcade.key.DOWN, arcade.key.S):
            self.selected_world_idx = (self.selected_world_idx - 1) % len(self.worlds)
            self._refresh_selection()
        elif arcade.key.KEY_1 <= key <= arcade.key.KEY_5:
            idx = key - arcade.key.KEY_1
            if idx < len(CHARACTERS):
                self.selected_index = idx
                self._refresh_selection()
        elif key in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
            self._start_game()
        elif key == arcade.key.ESCAPE:
            self._go_back()
