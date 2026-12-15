from pathlib import Path
import arcade
from character_select import CharacterSelectView
from config import (
    MENU_BG_COLOR,
    MENU_BG_DIM_ALPHA,
    MENU_BG_IMAGE,
    PIXELATED_SPRITES,
    TITLE_FONT_NAME,
    VIRTUAL_HEIGHT,
    VIRTUAL_WIDTH,
)
from level_editor import LevelEditorView
from settings import SettingsView
from ui import OutlinedText, create_virtual_camera, update_virtual_camera


def _resolve_menu_bg_path(path: Path) -> Path | None:
    if path.is_file():
        return path
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        candidate = path.with_suffix(ext)
        if candidate.is_file():
            return candidate
    return None


class MenuView(arcade.View):
    def __init__(self):
        super().__init__()
        self.gui_camera = create_virtual_camera(self.window)
        self.options = ["Start Game", "Level Editor", "Settings", "Exit"]
        self.selected_index = 0

        self.bg_texture: arcade.Texture | None = None
        self.bg_atlas: arcade.DefaultTextureAtlas | None = None
        self.bg_rect: arcade.Rect | None = None
        self._load_background()

        self.title_text = OutlinedText(
            self.window.caption,
            VIRTUAL_WIDTH / 2,
            VIRTUAL_HEIGHT * 0.68,
            arcade.color.WHITE,
            font_size=56,
            font_name=TITLE_FONT_NAME,
            anchor_x="center",
        )
        self.option_texts = [
            OutlinedText(
                label,
                VIRTUAL_WIDTH / 2,
                VIRTUAL_HEIGHT * 0.50 - i * 72,
                arcade.color.LIGHT_GRAY,
                font_size=38,
                anchor_x="center",
            )
            for i, label in enumerate(self.options)
        ]
        self.controls_text = OutlinedText(
            "Up/Down or Stick/D-Pad to select  |  Enter/A to confirm  |  Esc/B to exit",
            VIRTUAL_WIDTH / 2,
            VIRTUAL_HEIGHT * 0.20,
            arcade.color.LIGHT_GRAY,
            font_size=22,
            anchor_x="center",
        )
        self._refresh_option_styles()

    def _load_background(self):
        bg_path = _resolve_menu_bg_path(MENU_BG_IMAGE)
        if bg_path is None:
            return
        tex = arcade.load_texture(bg_path)
        self.bg_texture = tex
        self.bg_atlas = arcade.DefaultTextureAtlas(
            (tex.width + 4, tex.height + 4),
            border=0,
            auto_resize=False,
            capacity=1,
        )
        # Aspect-preserving cover scaling centered on the 1920x1080 virtual canvas
        scale = max(VIRTUAL_WIDTH / tex.width, VIRTUAL_HEIGHT / tex.height)
        draw_w = tex.width * scale
        draw_h = tex.height * scale
        self.bg_rect = arcade.LBWH(
            (VIRTUAL_WIDTH - draw_w) / 2,
            (VIRTUAL_HEIGHT - draw_h) / 2,
            draw_w,
            draw_h,
        )

    def _refresh_option_styles(self):
        for i, text in enumerate(self.option_texts):
            if i == self.selected_index:
                text.text = f"> {self.options[i]} <"
                text.color = arcade.color.GOLD
            else:
                text.text = self.options[i]
                text.color = arcade.color.LIGHT_GRAY

    def on_show_view(self):
        self.window.background_color = MENU_BG_COLOR
        update_virtual_camera(self.gui_camera, self.window)

    def on_resize(self, width: int, height: int):
        update_virtual_camera(self.gui_camera, self.window)

    def on_draw(self):
        vp = self.gui_camera.viewport.lbwh_int
        fb_w, fb_h = self.window.get_framebuffer_size()
        if vp != (0, 0, fb_w, fb_h):
            self.clear(arcade.color.BLACK)
        self.clear(MENU_BG_COLOR, viewport=vp)

        with self.gui_camera.activate():
            if self.bg_texture is not None and self.bg_rect is not None:
                arcade.draw_texture_rect(
                    self.bg_texture,
                    self.bg_rect,
                    blend=False,
                    pixelated=PIXELATED_SPRITES,
                    atlas=self.bg_atlas,
                )
                if MENU_BG_DIM_ALPHA > 0:
                    arcade.draw_lbwh_rectangle_filled(
                        0, 0, VIRTUAL_WIDTH, VIRTUAL_HEIGHT, (0, 0, 0, MENU_BG_DIM_ALPHA)
                    )
            self.title_text.draw()
            for text in self.option_texts:
                text.draw()
            self.controls_text.draw()

    def on_key_press(self, key, modifiers):
        if key in (arcade.key.UP, arcade.key.W):
            self.selected_index = (self.selected_index - 1) % len(self.options)
            self._refresh_option_styles()
        elif key in (arcade.key.DOWN, arcade.key.S):
            self.selected_index = (self.selected_index + 1) % len(self.options)
            self._refresh_option_styles()
        elif key in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
            selected = self.options[self.selected_index]
            if selected == "Start Game":
                self.window.show_view(CharacterSelectView())
            elif selected == "Level Editor":
                self.window.show_view(LevelEditorView())
            elif selected == "Settings":
                self.window.show_view(SettingsView())
            else:
                arcade.exit()
        elif key == arcade.key.ESCAPE:
            arcade.exit()
