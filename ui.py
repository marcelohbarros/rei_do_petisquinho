import arcade
from config import (
    TEXT_BORDER_COLOR,
    TEXT_BORDER_WIDTH,
    UI_FONT_NAME,
    VIRTUAL_HEIGHT,
    VIRTUAL_WIDTH,
)

_FONTS_LOADED = False


def load_pixel_fonts() -> None:
    """Load Arcade's built-in Kenney pixel-art fonts once."""
    global _FONTS_LOADED
    if _FONTS_LOADED:
        return
    arcade.load_font(":system:fonts/ttf/Kenney/Kenney_Mini_Square.ttf")
    arcade.load_font(":system:fonts/ttf/Kenney/Kenney_Pixel_Square.ttf")
    _FONTS_LOADED = True

_OUTLINE_OFFSETS = (
    (-1, -1),
    (0, -1),
    (1, -1),
    (-1, 0),
    (1, 0),
    (-1, 1),
    (0, 1),
    (1, 1),
)


def compute_viewport(window: arcade.Window) -> arcade.Rect:
    """Compute an aspect-preserving 16:9 viewport scaling 1920x1080 to the actual screen."""
    fb_w, fb_h = window.get_framebuffer_size()
    scale = min(fb_w / VIRTUAL_WIDTH, fb_h / VIRTUAL_HEIGHT)
    vp_w = max(1, round(VIRTUAL_WIDTH * scale))
    vp_h = max(1, round(VIRTUAL_HEIGHT * scale))
    vp_x = (fb_w - vp_w) // 2
    vp_y = (fb_h - vp_h) // 2
    return arcade.LBWH(vp_x, vp_y, vp_w, vp_h)


def create_virtual_camera(window: arcade.Window, zoom: float = 1.0) -> arcade.Camera2D:
    """Create a Camera2D targeting the virtual 1920x1080 canvas scaled to the window."""
    vp = compute_viewport(window)
    return arcade.Camera2D(
        viewport=vp,
        projection=arcade.LRBT(
            -VIRTUAL_WIDTH / 2,
            VIRTUAL_WIDTH / 2,
            -VIRTUAL_HEIGHT / 2,
            VIRTUAL_HEIGHT / 2,
        ),
        position=(VIRTUAL_WIDTH / 2, VIRTUAL_HEIGHT / 2),
        zoom=zoom,
        scissor=vp,
        window=window,
    )


def update_virtual_camera(camera: arcade.Camera2D, window: arcade.Window) -> None:
    """Update a virtual camera's viewport/scissor after window resize or fullscreen toggle."""
    vp = compute_viewport(window)
    camera.viewport = vp
    camera.scissor = vp


def screen_to_virtual(
    camera: arcade.Camera2D,
    window: arcade.Window,
    x: float,
    y: float,
) -> tuple[float, float]:
    """Convert window mouse coordinates (x, y) into virtual 1920x1080 coordinates."""
    from gamepad import gamepad

    vp_x, vp_y, vp_w, vp_h = compute_viewport(window).lbwh_int
    fb_w, fb_h = window.get_framebuffer_size()

    # Work around WSLg fullscreen XWayland bug that clamps X11 mouse coords to (w-1, 0)
    if window.fullscreen and gamepad.wsl_cursor is not None:
        mx, my, sw, sh = gamepad.wsl_cursor
        fx = mx * (fb_w / max(1, sw))
        fy = (sh - 1 - my) * (fb_h / max(1, sh))
    else:
        fx = x * (fb_w / max(1, window.width))
        fy = y * (fb_h / max(1, window.height))

    vx = (fx - vp_x) * (VIRTUAL_WIDTH / max(1, vp_w))
    vy = (fy - vp_y) * (VIRTUAL_HEIGHT / max(1, vp_h))
    return float(vx), float(vy)


class OutlinedText:
    """Drop-in replacement for arcade.Text with a crisp batched border outline."""

    def __init__(
        self,
        text: str,
        x: float,
        y: float,
        color=arcade.color.WHITE,
        font_size: float = 12,
        border_width: int = TEXT_BORDER_WIDTH,
        border_color=TEXT_BORDER_COLOR,
        font_name: str | tuple[str, ...] = UI_FONT_NAME,
        **kwargs,
    ):
        import pyglet.graphics

        load_pixel_fonts()
        self._batch = pyglet.graphics.Batch()
        outline_group = pyglet.graphics.Group(order=0)
        fill_group = pyglet.graphics.Group(order=1)

        self._outlines = [
            arcade.Text(
                text,
                x + dx * border_width,
                y + dy * border_width,
                border_color,
                font_size=font_size,
                font_name=font_name,
                batch=self._batch,
                group=outline_group,
                **kwargs,
            )
            for dx, dy in _OUTLINE_OFFSETS
        ]
        self._main = arcade.Text(
            text,
            x,
            y,
            color,
            font_size=font_size,
            font_name=font_name,
            batch=self._batch,
            group=fill_group,
            **kwargs,
        )

    @property
    def text(self) -> str:
        return self._main.text

    @text.setter
    def text(self, value: str) -> None:
        if value == self._main.text:
            return
        self._main.text = value
        for outline in self._outlines:
            outline.text = value

    @property
    def color(self):
        return self._main.color

    @color.setter
    def color(self, value) -> None:
        self._main.color = value

    def draw(self) -> None:
        self._batch.draw()
