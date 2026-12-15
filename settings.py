from dataclasses import asdict, dataclass
import json
import arcade
from config import (
    ANTIALIASING,
    DEV_MODE,
    DEV_UNDEFEATABLE,
    FULLSCREEN,
    MENU_BG_COLOR,
    SETTINGS_FILE,
    SHOW_FPS,
    TITLE_FONT_NAME,
    VIRTUAL_HEIGHT,
    VIRTUAL_WIDTH,
    VSYNC,
)
from ui import OutlinedText, create_virtual_camera, update_virtual_camera


@dataclass
class GameSettings:
    fullscreen: bool = FULLSCREEN
    show_fps: bool = SHOW_FPS
    vsync: bool = VSYNC
    antialiasing: bool = ANTIALIASING
    dev_mode: bool = DEV_MODE
    dev_undefeatable: bool = DEV_UNDEFEATABLE

    @classmethod
    def load(cls) -> "GameSettings":
        if SETTINGS_FILE.exists():
            try:
                data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                return cls(
                    fullscreen=bool(data.get("fullscreen", FULLSCREEN)),
                    show_fps=bool(data.get("show_fps", SHOW_FPS)),
                    vsync=bool(data.get("vsync", VSYNC)),
                    antialiasing=bool(data.get("antialiasing", ANTIALIASING)),
                    dev_mode=bool(data.get("dev_mode", DEV_MODE)),
                    dev_undefeatable=bool(data.get("dev_undefeatable", DEV_UNDEFEATABLE)),
                )
            except (OSError, ValueError, TypeError):
                pass
        return cls()

    def save(self) -> None:
        try:
            SETTINGS_FILE.write_text(
                json.dumps(asdict(self), indent=2) + "\n",
                encoding="utf-8",
            )
        except OSError:
            pass


settings = GameSettings.load()


class SettingsView(arcade.View):
    def __init__(self):
        super().__init__()
        self.gui_camera = create_virtual_camera(self.window)
        self.selected_index = 0
        self.has_msaa_buffers = self.window.ctx.info.SAMPLE_BUFFERS > 0

        self.title_text = OutlinedText(
            "Settings",
            VIRTUAL_WIDTH / 2,
            VIRTUAL_HEIGHT * 0.80,
            arcade.color.WHITE,
            font_size=56,
            font_name=TITLE_FONT_NAME,
            anchor_x="center",
        )
        self.items: list[tuple[str, str]] = []
        self.item_texts: list[OutlinedText] = []
        self.note_text = OutlinedText(
            "",
            VIRTUAL_WIDTH / 2,
            VIRTUAL_HEIGHT * 0.17,
            arcade.color.LIGHT_YELLOW,
            font_size=22,
            anchor_x="center",
        )
        self.controls_text = OutlinedText(
            "Up/Down or Stick to select  |  Enter/A to toggle  |  Esc/B to go back",
            VIRTUAL_WIDTH / 2,
            VIRTUAL_HEIGHT * 0.10,
            arcade.color.LIGHT_GRAY,
            font_size=22,
            anchor_x="center",
        )
        self._rebuild_items()

    def _rebuild_items(self):
        current_key = self.items[self.selected_index][0] if self.items else "fullscreen"
        self.items = [
            ("fullscreen", "Fullscreen"),
            ("show_fps", "Show FPS"),
            ("vsync", "VSync"),
            ("antialiasing", "Antialiasing"),
            ("dev_mode", "Dev Mode"),
        ]
        if settings.dev_mode:
            self.items.append(("dev_undefeatable", "  Undefeatable"))
        self.items.append(("back", "Back"))

        keys = [k for k, _ in self.items]
        self.selected_index = keys.index(current_key) if current_key in keys else 0

        self.item_texts = [
            OutlinedText(
                "",
                VIRTUAL_WIDTH / 2,
                VIRTUAL_HEIGHT * 0.66 - i * 62,
                arcade.color.LIGHT_GRAY,
                font_size=36,
                anchor_x="center",
            )
            for i in range(len(self.items))
        ]
        self._refresh_texts()

    def _format_item(self, key: str, label: str) -> str:
        if key == "back":
            return label
        value = "ON" if getattr(settings, key) else "OFF"
        return f"{label}: {value}"

    def _refresh_texts(self):
        for i, ((key, label), text) in enumerate(zip(self.items, self.item_texts)):
            formatted = self._format_item(key, label)
            if i == self.selected_index:
                text.text = f"> {formatted} <"
                text.color = arcade.color.GOLD
            else:
                text.text = formatted
                text.color = arcade.color.LIGHT_GRAY

        if settings.antialiasing and not self.has_msaa_buffers:
            self.note_text.text = "Restart the game to enable Antialiasing"
        else:
            self.note_text.text = ""

    def _apply_antialiasing(self):
        if not self.has_msaa_buffers:
            return
        from pyglet import gl

        try:
            if settings.antialiasing:
                gl.glEnable(gl.GL_MULTISAMPLE_ARB)
            else:
                gl.glDisable(gl.GL_MULTISAMPLE_ARB)
        except gl.GLException:
            pass

    def _toggle_selected(self):
        key, _ = self.items[self.selected_index]
        if key == "back":
            self._go_back()
            return

        new_value = not getattr(settings, key)
        setattr(settings, key, new_value)
        settings.save()

        if key == "fullscreen":
            self.window.set_fullscreen(new_value)
            update_virtual_camera(self.gui_camera, self.window)
        elif key == "vsync":
            self.window.set_vsync(new_value)
        elif key == "antialiasing":
            self._apply_antialiasing()
        elif key == "dev_mode":
            self._rebuild_items()
            return

        self._refresh_texts()

    def _go_back(self):
        from menu import MenuView

        self.window.show_view(MenuView())

    def on_show_view(self):
        self.window.background_color = MENU_BG_COLOR
        update_virtual_camera(self.gui_camera, self.window)

    def on_resize(self, width: int, height: int):
        update_virtual_camera(self.gui_camera, self.window)

    def on_draw(self):
        self.clear(arcade.color.BLACK)
        self.clear(MENU_BG_COLOR, viewport=self.gui_camera.viewport.lbwh_int)
        with self.gui_camera.activate():
            self.title_text.draw()
            for text in self.item_texts:
                text.draw()
            if self.note_text.text:
                self.note_text.draw()
            self.controls_text.draw()

    def on_key_press(self, key, modifiers):
        if key in (arcade.key.UP, arcade.key.W):
            self.selected_index = (self.selected_index - 1) % len(self.items)
            self._refresh_texts()
        elif key in (arcade.key.DOWN, arcade.key.S):
            self.selected_index = (self.selected_index + 1) % len(self.items)
            self._refresh_texts()
        elif key in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
            self._toggle_selected()
        elif key in (arcade.key.LEFT, arcade.key.RIGHT, arcade.key.A, arcade.key.D):
            if self.items[self.selected_index][0] != "back":
                self._toggle_selected()
        elif key == arcade.key.ESCAPE:
            self._go_back()
