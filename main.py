import arcade
from config import WINDOW_HEIGHT, WINDOW_TITLE, WINDOW_WIDTH
from gamepad import gamepad
from menu import MenuView
from settings import settings


def main():
    print("Launching window...", flush=True)
    window = arcade.Window(
        WINDOW_WIDTH,
        WINDOW_HEIGHT,
        WINDOW_TITLE,
        fullscreen=settings.fullscreen,
        resizable=True,
        antialiasing=settings.antialiasing,
        vsync=settings.vsync,
    )
    print(
        f"OpenGL: {window.ctx.info.VENDOR} | {window.ctx.info.RENDERER} | "
        f"FB: {window.get_framebuffer_size()}",
        flush=True,
    )
    gamepad.init(window)
    window.show_view(MenuView())
    print("Running event loop...", flush=True)
    arcade.run()


if __name__ == "__main__":
    main()
