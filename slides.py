from pathlib import Path
import re
from typing import Callable
import arcade
from config import (
    MAX_DELTA_TIME,
    PIXELATED_SPRITES,
    SLIDE_DISPLAY_DURATION,
    SLIDE_FADE_DURATION,
    SLIDES_DIR,
    VIRTUAL_HEIGHT,
    VIRTUAL_WIDTH,
)
from ui import OutlinedText, create_virtual_camera, update_virtual_camera

SLIDE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg", ".webp"})


def _natural_sort_key(path: Path) -> list[int | str]:
    parts = re.split(r"(\d+)", path.stem)
    return [int(p) if p.isdigit() else p.lower() for p in parts]


def get_slide_paths(slides_dir: Path = SLIDES_DIR) -> list[Path]:
    """Return all slide image files in slides_dir in natural sorted order."""
    if not slides_dir.is_dir():
        return []
    slides = [
        p
        for p in slides_dir.iterdir()
        if p.is_file() and p.suffix.lower() in SLIDE_EXTENSIONS
    ]
    slides.sort(key=_natural_sort_key)
    return slides


class IntroSlidesView(arcade.View):
    """Plays a sequence of intro slide images with smooth fade transitions before gameplay."""

    def __init__(
        self,
        slide_paths: list[Path],
        on_finish: Callable[[], None],
        display_duration: float = SLIDE_DISPLAY_DURATION,
        fade_duration: float = SLIDE_FADE_DURATION,
    ):
        super().__init__()
        self.gui_camera = create_virtual_camera(self.window)
        self.slide_paths = list(slide_paths)
        self.on_finish = on_finish
        self.display_duration = max(0.0, float(display_duration))
        self.fade_duration = max(0.0, float(fade_duration))

        self.current_index = 0
        self.phase = "fade_in" if self.fade_duration > 0.0 else "show"  # fade_in | show | fade_out
        self.timer = 0.0
        self._pending_index: int | None = None
        self._finished = False

        self.slide_texture: arcade.Texture | None = None
        self.slide_atlas: arcade.DefaultTextureAtlas | None = None
        self.slide_rect: arcade.Rect | None = None

        self.hint_text = OutlinedText(
            "Space / A: Next   |   Esc / B: Skip",
            VIRTUAL_WIDTH - 34,
            32,
            arcade.color.LIGHT_GRAY,
            font_size=18,
            anchor_x="right",
        )

        if self.slide_paths:
            self._load_slide(0)

    def _load_slide(self, index: int) -> None:
        self.current_index = index
        path = self.slide_paths[index]
        tex = arcade.load_texture(path)
        self.slide_texture = tex
        self.slide_atlas = arcade.DefaultTextureAtlas(
            (tex.width + 4, tex.height + 4),
            border=0,
            auto_resize=False,
            capacity=1,
        )
        # Aspect-preserving contain scaling centered on the 1920x1080 virtual canvas
        scale = min(VIRTUAL_WIDTH / max(1, tex.width), VIRTUAL_HEIGHT / max(1, tex.height))
        draw_w = tex.width * scale
        draw_h = tex.height * scale
        self.slide_rect = arcade.LBWH(
            (VIRTUAL_WIDTH - draw_w) / 2,
            (VIRTUAL_HEIGHT - draw_h) / 2,
            draw_w,
            draw_h,
        )
        self.phase = "fade_in" if self.fade_duration > 0.0 else "show"
        self.timer = 0.0
        self._pending_index = None

    def _finish(self) -> None:
        if self._finished:
            return
        self._finished = True
        self.on_finish()

    def _request_next(self) -> None:
        if self._finished:
            return
        next_idx = self.current_index + 1
        if self.phase == "fade_out":
            # Pressing Next again during fade-out jumps immediately
            if next_idx >= len(self.slide_paths):
                self._finish()
            else:
                self._load_slide(next_idx)
            return
        if self.fade_duration > 0.0:
            self._pending_index = next_idx
            self.phase = "fade_out"
            self.timer = 0.0
        elif next_idx >= len(self.slide_paths):
            self._finish()
        else:
            self._load_slide(next_idx)

    def _request_prev(self) -> None:
        if self._finished or self.current_index <= 0:
            return
        prev_idx = self.current_index - 1
        if self.fade_duration > 0.0 and self.phase != "fade_out":
            self._pending_index = prev_idx
            self.phase = "fade_out"
            self.timer = 0.0
        else:
            self._load_slide(prev_idx)

    def on_show_view(self):
        self.window.background_color = arcade.color.BLACK
        update_virtual_camera(self.gui_camera, self.window)
        if not self.slide_paths:
            self._finish()

    def on_resize(self, width: int, height: int):
        update_virtual_camera(self.gui_camera, self.window)

    def on_update(self, delta_time: float):
        if self._finished or not self.slide_paths:
            return
        dt = min(delta_time, MAX_DELTA_TIME)
        self.timer += dt

        if self.phase == "fade_in":
            if self.timer >= self.fade_duration:
                self.phase = "show"
                self.timer = 0.0
        elif self.phase == "show":
            if self.display_duration > 0.0 and self.timer >= self.display_duration:
                self._request_next()
        elif self.phase == "fade_out":
            if self.timer >= self.fade_duration:
                target = (
                    self._pending_index
                    if self._pending_index is not None
                    else self.current_index + 1
                )
                if target >= len(self.slide_paths):
                    self._finish()
                else:
                    self._load_slide(max(0, target))

    def on_key_press(self, key: int, modifiers: int):
        if key == arcade.key.ESCAPE:
            self._finish()
        elif key in (
            arcade.key.SPACE,
            arcade.key.ENTER,
            arcade.key.RETURN,
            arcade.key.RIGHT,
            arcade.key.D,
        ):
            self._request_next()
        elif key in (arcade.key.LEFT, arcade.key.A):
            self._request_prev()

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int):
        if button == arcade.MOUSE_BUTTON_LEFT:
            self._request_next()
        elif button == arcade.MOUSE_BUTTON_RIGHT:
            self._request_prev()

    def _fade_alpha(self) -> int:
        if self.fade_duration <= 0.0:
            return 0
        if self.phase == "fade_in":
            ratio = 1.0 - min(1.0, self.timer / self.fade_duration)
            return int(255 * ratio)
        if self.phase == "fade_out":
            ratio = min(1.0, self.timer / self.fade_duration)
            return int(255 * ratio)
        return 0

    def on_draw(self):
        self.clear(arcade.color.BLACK)
        with self.gui_camera.activate():
            if self.slide_texture is not None and self.slide_rect is not None:
                is_low_res = (
                    self.slide_texture.width < VIRTUAL_WIDTH
                    and self.slide_texture.height < VIRTUAL_HEIGHT
                )
                arcade.draw_texture_rect(
                    self.slide_texture,
                    self.slide_rect,
                    pixelated=PIXELATED_SPRITES and is_low_res,
                    atlas=self.slide_atlas,
                )

            fade_alpha = self._fade_alpha()
            if fade_alpha > 0:
                arcade.draw_lbwh_rectangle_filled(
                    0, 0, VIRTUAL_WIDTH, VIRTUAL_HEIGHT, (0, 0, 0, fade_alpha)
                )

            # Slide progress dots at bottom-center when showing multiple slides
            count = len(self.slide_paths)
            if count > 1:
                dot_spacing = 24
                start_x = VIRTUAL_WIDTH / 2 - (count - 1) * dot_spacing / 2
                y = 40
                for i in range(count):
                    cx = start_x + i * dot_spacing
                    if i == self.current_index:
                        arcade.draw_circle_filled(cx, y, 7, arcade.color.GOLD)
                        arcade.draw_circle_outline(cx, y, 7, arcade.color.BLACK, border_width=2)
                    else:
                        arcade.draw_circle_filled(cx, y, 5, (180, 185, 195, 170))
                        arcade.draw_circle_outline(cx, y, 5, arcade.color.BLACK, border_width=1.5)

            self.hint_text.draw()
