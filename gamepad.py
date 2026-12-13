import atexit
from collections import deque
import math
from pathlib import Path
import shutil
import subprocess
import threading
from types import SimpleNamespace
import arcade
from config import CONTROLLER_DEADZONE

_MENU_STICK_THRESHOLD = 0.55
_MENU_STICK_RESET = 0.35

# Windows XInput button bitmasks (XInput.h)
_XINPUT_DPAD_UP = 0x0001
_XINPUT_DPAD_DOWN = 0x0002
_XINPUT_DPAD_LEFT = 0x0004
_XINPUT_DPAD_RIGHT = 0x0008
_XINPUT_BUTTON_MAP = (
    (0x1000, "a"),
    (0x2000, "b"),
    (0x4000, "x"),
    (0x8000, "y"),
    (0x0010, "start"),
    (0x0020, "back"),
    (0x0100, "leftshoulder"),
    (0x0200, "rightshoulder"),
)

# Pure stdlib Windows helper launched via python.exe when running inside WSL2
_WIN_XINPUT_SCRIPT = r"""
import ctypes, sys, threading, time

class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

user32 = ctypes.windll.user32
try:
    user32.SetProcessDPIAware()
except Exception:
    pass

class XINPUT_GAMEPAD(ctypes.Structure):
    _fields_ = [
        ("wButtons", ctypes.c_ushort),
        ("bLeftTrigger", ctypes.c_ubyte),
        ("bRightTrigger", ctypes.c_ubyte),
        ("sThumbLX", ctypes.c_short),
        ("sThumbLY", ctypes.c_short),
        ("sThumbRX", ctypes.c_short),
        ("sThumbRY", ctypes.c_short),
    ]

class XINPUT_STATE(ctypes.Structure):
    _fields_ = [
        ("dwPacketNumber", ctypes.c_uint32),
        ("Gamepad", XINPUT_GAMEPAD),
    ]

class XINPUT_VIBRATION(ctypes.Structure):
    _fields_ = [
        ("wLeftMotorSpeed", ctypes.c_ushort),
        ("wRightMotorSpeed", ctypes.c_ushort),
    ]

xinput = None
for dll in ("xinput1_4.dll", "xinput1_3.dll", "xinput9_1_0.dll"):
    try:
        xinput = ctypes.windll.LoadLibrary(dll)
        break
    except OSError:
        pass

if xinput is None:
    print("WARN no xinput dll", flush=True)
else:
    xinput.XInputGetState.argtypes = [ctypes.c_uint32, ctypes.POINTER(XINPUT_STATE)]
    xinput.XInputGetState.restype = ctypes.c_uint32
has_set_state = xinput is not None and hasattr(xinput, "XInputSetState")
if has_set_state:
    xinput.XInputSetState.argtypes = [ctypes.c_uint32, ctypes.POINTER(XINPUT_VIBRATION)]
    xinput.XInputSetState.restype = ctypes.c_uint32

rumble_until = [0.0, 0.0, 0.0, 0.0]

def stdin_loop():
    for raw in sys.stdin:
        parts = raw.strip().split()
        if len(parts) == 5 and parts[0] == "R" and has_set_state:
            idx = int(parts[1])
            left = max(0, min(65535, int(parts[2])))
            right = max(0, min(65535, int(parts[3])))
            dur = float(parts[4])
            vib = XINPUT_VIBRATION(left, right)
            xinput.XInputSetState(idx, ctypes.byref(vib))
            rumble_until[idx] = time.monotonic() + dur

threading.Thread(target=stdin_loop, daemon=True).start()
print("READY", flush=True)

connected = [False, False, False, False]
last_packet = [-1, -1, -1, -1]
state = XINPUT_STATE()
pt = POINT()
last_cursor = None

while True:
    now = time.monotonic()
    if user32.GetCursorPos(ctypes.byref(pt)):
        sw = user32.GetSystemMetrics(0)
        sh = user32.GetSystemMetrics(1)
        cur = (pt.x, pt.y, sw, sh)
        if cur != last_cursor and sw > 0 and sh > 0:
            last_cursor = cur
            print(f"M {pt.x} {pt.y} {sw} {sh}", flush=True)

    if xinput is not None:
        for i in range(4):
            if rumble_until[i] and now >= rumble_until[i]:
                rumble_until[i] = 0.0
                if has_set_state:
                    vib = XINPUT_VIBRATION(0, 0)
                    xinput.XInputSetState(i, ctypes.byref(vib))

            res = xinput.XInputGetState(i, ctypes.byref(state))
            if res == 0:
                if not connected[i]:
                    connected[i] = True
                    last_packet[i] = -1
                    print(f"C {i}", flush=True)
                if state.dwPacketNumber != last_packet[i]:
                    last_packet[i] = state.dwPacketNumber
                    gp = state.Gamepad
                    print(f"S {i} {gp.wButtons} {gp.sThumbLX} {gp.sThumbLY}", flush=True)
            else:
                if connected[i]:
                    connected[i] = False
                    last_packet[i] = -1
                    print(f"D {i}", flush=True)
    time.sleep(1.0 / 120.0)
"""


def _is_wsl() -> bool:
    try:
        return "microsoft" in Path("/proc/version").read_text(encoding="utf-8").lower()
    except OSError:
        return False


class _WslXInputController:
    """Adapter presenting a Windows XInput slot with the same attributes as pyglet Controller."""

    def __init__(self, slot: int, send_rumble):
        self.slot = slot
        self.name = f"Xbox Controller #{slot + 1} (WSL XInput)"
        self._send_rumble = send_rumble
        self.leftx: float = 0.0
        self.lefty: float = 0.0
        self.dpadx: float = 0.0
        self.dpady: float = 0.0
        self.buttons_mask: int = 0

    def rumble_play_weak(self, strength: float = 1.0, duration: float = 0.5) -> None:
        self._send_rumble(self.slot, 0, int(max(0.0, min(1.0, strength)) * 65535), duration)

    def rumble_play_strong(self, strength: float = 1.0, duration: float = 0.5) -> None:
        self._send_rumble(self.slot, int(max(0.0, min(1.0, strength)) * 65535), 0, duration)


class GamepadManager:
    """Manages Xbox/standard game controllers (native Linux/Windows + automatic WSL2 XInput bridge)."""

    def __init__(self):
        self.window: arcade.Window | None = None
        self.manager = None
        self.controllers: list = []
        self._stick_nav_x: dict[int, int] = {}
        self._stick_nav_y: dict[int, int] = {}
        self._dpad_nav_x: dict[int, int] = {}
        self._dpad_nav_y: dict[int, int] = {}

        # WSL2 XInput + cursor bridge state
        self._wsl_proc: subprocess.Popen | None = None
        self._wsl_slots: dict[int, _WslXInputController] = {}
        self._wsl_queue: deque = deque()
        self.wsl_cursor: tuple[int, int, int, int] | None = None

    def init(self, window: arcade.Window) -> None:
        self.window = window
        try:
            self.manager = arcade.ControllerManager()
            self.manager.push_handlers(
                on_connect=self._on_connect,
                on_disconnect=self._on_disconnect,
            )
            for controller in self.manager.get_controllers():
                self._attach_controller(controller)
        except Exception as exc:
            if _is_wsl():
                self._init_wsl_xinput_bridge()
            else:
                print(f"Controller init skipped: {exc}")

    def _init_wsl_xinput_bridge(self) -> None:
        atexit.register(self.close)
        if self.window is not None:
            # Drain queued controller events on Arcade's single main update tick
            # (never add a second pyglet.clock.schedule_interval, which hurts frame pacing)
            self.window.push_handlers(
                on_update=self._drain_wsl_events,
                on_close=self.close,
            )

        threading.Thread(target=self._wsl_start_and_read, daemon=True).start()

    def _wsl_start_and_read(self) -> None:
        win_python = shutil.which("python.exe")
        if not win_python:
            print(
                "WSL2 detected without /dev/input, and Windows python.exe was not found in PATH. "
                "Install Python on Windows or run the game with Windows Python for Xbox controller support.",
                flush=True,
            )
            return

        try:
            self._wsl_proc = subprocess.Popen(
                [win_python, "-u", "-c", _WIN_XINPUT_SCRIPT],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                bufsize=1,
            )
        except Exception as exc:
            print(f"WSL2 XInput bridge failed to start: {exc}", flush=True)
            return

        print("WSL2 XInput controller bridge active (waiting for Xbox controller)", flush=True)
        self._wsl_reader_loop()

    def close(self) -> None:
        if self._wsl_proc is not None:
            try:
                self._wsl_proc.terminate()
            except Exception:
                pass
            self._wsl_proc = None

    def _send_wsl_rumble(self, slot: int, left: int, right: int, duration: float) -> None:
        proc = self._wsl_proc
        if proc is None or proc.stdin is None or proc.poll() is not None:
            return
        try:
            proc.stdin.write(f"R {slot} {left} {right} {duration:.3f}\n")
            proc.stdin.flush()
        except OSError:
            pass

    def _wsl_reader_loop(self) -> None:
        proc = self._wsl_proc
        if proc is None or proc.stdout is None:
            return
        for raw in proc.stdout:
            line = raw.strip()
            if not line or line == "READY":
                continue
            parts = line.split()
            tag = parts[0]
            if tag == "M" and len(parts) == 5:
                self.wsl_cursor = (int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4]))
            elif tag == "C" and len(parts) == 2:
                self._wsl_queue.append(("connect", int(parts[1])))
            elif tag == "D" and len(parts) == 2:
                self._wsl_queue.append(("disconnect", int(parts[1])))
            elif tag == "S" and len(parts) == 5:
                self._wsl_queue.append(
                    ("state", int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4]))
                )

    def _drain_wsl_events(self, _dt: float) -> None:
        while self._wsl_queue:
            event = self._wsl_queue.popleft()
            kind = event[0]

            if kind == "connect":
                slot = event[1]
                if slot not in self._wsl_slots:
                    ctrl = _WslXInputController(slot, self._send_wsl_rumble)
                    self._wsl_slots[slot] = ctrl
                    self.controllers.append(ctrl)
                    cid = id(ctrl)
                    self._stick_nav_x[cid] = 0
                    self._stick_nav_y[cid] = 0
                    self._dpad_nav_x[cid] = 0
                    self._dpad_nav_y[cid] = 0
                    print(f"Controller connected: {ctrl.name}")

            elif kind == "disconnect":
                slot = event[1]
                ctrl = self._wsl_slots.pop(slot, None)
                if ctrl is not None:
                    self._on_disconnect(ctrl)

            elif kind == "state":
                _, slot, buttons, raw_lx, raw_ly = event
                ctrl = self._wsl_slots.get(slot)
                if ctrl is None:
                    continue

                prev_buttons = ctrl.buttons_mask
                ctrl.buttons_mask = buttons

                # Normalize XInput thumbstick (-32768..32767 -> -1.0..1.0; XInput Y is already up = +)
                lx = max(-1.0, min(1.0, raw_lx / 32767.0))
                ly = max(-1.0, min(1.0, raw_ly / 32767.0))
                ctrl.leftx = lx
                ctrl.lefty = -ly  # match pyglet convention so get_movement() negates back to Y-up

                # D-pad state
                dpx = (1.0 if buttons & _XINPUT_DPAD_RIGHT else 0.0) - (
                    1.0 if buttons & _XINPUT_DPAD_LEFT else 0.0
                )
                dpy = (1.0 if buttons & _XINPUT_DPAD_UP else 0.0) - (
                    1.0 if buttons & _XINPUT_DPAD_DOWN else 0.0
                )
                prev_dpx, prev_dpy = ctrl.dpadx, ctrl.dpady
                ctrl.dpadx = dpx
                ctrl.dpady = dpy

                # Edge-triggered button presses
                newly_pressed = buttons & ~prev_buttons
                for mask, name in _XINPUT_BUTTON_MAP:
                    if newly_pressed & mask:
                        self._on_button_press(ctrl, name)

                if dpx != prev_dpx or dpy != prev_dpy:
                    self._on_dpad_motion(ctrl, SimpleNamespace(x=dpx, y=dpy))

                self._on_stick_motion(ctrl, "leftstick", SimpleNamespace(x=lx, y=ly))

    def _attach_controller(self, controller) -> None:
        if controller in self.controllers:
            return
        try:
            controller.open()
        except Exception as exc:
            print(f"Could not open controller {controller}: {exc}")
            return

        self.controllers.append(controller)
        cid = id(controller)
        self._stick_nav_x[cid] = 0
        self._stick_nav_y[cid] = 0
        self._dpad_nav_x[cid] = 0
        self._dpad_nav_y[cid] = 0

        controller.push_handlers(
            on_button_press=self._on_button_press,
            on_dpad_motion=self._on_dpad_motion,
            on_stick_motion=self._on_stick_motion,
        )
        print(f"Controller connected: {controller.name}")

    def _on_connect(self, controller) -> None:
        self._attach_controller(controller)

    def _on_disconnect(self, controller) -> None:
        if controller in self.controllers:
            self.controllers.remove(controller)
        cid = id(controller)
        self._stick_nav_x.pop(cid, None)
        self._stick_nav_y.pop(cid, None)
        self._dpad_nav_x.pop(cid, None)
        self._dpad_nav_y.pop(cid, None)
        print(f"Controller disconnected: {controller.name}")

    def _active_view(self):
        if self.window is None:
            return None
        return self.window.current_view

    def _is_in_gameplay(self) -> bool:
        view = self._active_view()
        return bool(view is not None and getattr(view, "is_in_gameplay", False))

    def _send_key(self, key: int) -> None:
        view = self._active_view()
        if view is not None and hasattr(view, "on_key_press"):
            view.on_key_press(key, 0)

    def _on_button_press(self, controller, button: str) -> None:
        in_game = self._is_in_gameplay()

        if button == "a":
            if in_game:
                self._send_key(arcade.key.SPACE)
            else:
                self._send_key(arcade.key.ENTER)
        elif button == "b":
            if not in_game:
                self._send_key(arcade.key.ESCAPE)
        elif button == "start":
            if in_game:
                self._send_key(arcade.key.ESCAPE)
            else:
                self._send_key(arcade.key.ENTER)
        elif button == "back":
            self._send_key(arcade.key.ESCAPE)
        elif button in ("x", "y"):
            self._send_key(arcade.key.R)
        elif button == "leftshoulder":
            self._send_key(arcade.key.BRACKETLEFT if in_game else arcade.key.LEFT)
        elif button == "rightshoulder":
            self._send_key(arcade.key.BRACKETRIGHT if in_game else arcade.key.RIGHT)

    def _on_dpad_motion(self, controller, vector) -> None:
        cid = id(controller)
        dx = 1 if vector.x > 0.5 else (-1 if vector.x < -0.5 else 0)
        dy = 1 if vector.y > 0.5 else (-1 if vector.y < -0.5 else 0)

        prev_x = self._dpad_nav_x.get(cid, 0)
        prev_y = self._dpad_nav_y.get(cid, 0)
        self._dpad_nav_x[cid] = dx
        self._dpad_nav_y[cid] = dy

        if self._is_in_gameplay():
            return

        if dx != 0 and dx != prev_x:
            self._send_key(arcade.key.RIGHT if dx > 0 else arcade.key.LEFT)
        if dy != 0 and dy != prev_y:
            self._send_key(arcade.key.UP if dy > 0 else arcade.key.DOWN)

    def _on_stick_motion(self, controller, stick: str, vector) -> None:
        if stick != "leftstick":
            return

        cid = id(controller)
        prev_x = self._stick_nav_x.get(cid, 0)
        prev_y = self._stick_nav_y.get(cid, 0)

        new_x = prev_x
        if vector.x > _MENU_STICK_THRESHOLD:
            new_x = 1
        elif vector.x < -_MENU_STICK_THRESHOLD:
            new_x = -1
        elif abs(vector.x) < _MENU_STICK_RESET:
            new_x = 0

        new_y = prev_y
        if vector.y > _MENU_STICK_THRESHOLD:
            new_y = 1
        elif vector.y < -_MENU_STICK_THRESHOLD:
            new_y = -1
        elif abs(vector.y) < _MENU_STICK_RESET:
            new_y = 0

        self._stick_nav_x[cid] = new_x
        self._stick_nav_y[cid] = new_y

        if self._is_in_gameplay():
            return

        if new_x != 0 and new_x != prev_x:
            self._send_key(arcade.key.RIGHT if new_x > 0 else arcade.key.LEFT)
        if new_y != 0 and new_y != prev_y:
            self._send_key(arcade.key.UP if new_y > 0 else arcade.key.DOWN)

    def get_movement(self) -> tuple[float, float]:
        """Return combined analog stick + D-pad movement vector (length <= 1.0)."""
        best_x = 0.0
        best_y = 0.0
        best_mag = 0.0

        for controller in self.controllers:
            # D-pad takes priority when pressed
            dpx = float(getattr(controller, "dpadx", 0.0))
            dpy = float(getattr(controller, "dpady", 0.0))
            if abs(dpx) > 0.5 or abs(dpy) > 0.5:
                vx = 1.0 if dpx > 0.5 else (-1.0 if dpx < -0.5 else 0.0)
                vy = 1.0 if dpy > 0.5 else (-1.0 if dpy < -0.5 else 0.0)
                mag = math.hypot(vx, vy)
                if mag > 1.0:
                    vx /= mag
                    vy /= mag
                    mag = 1.0
            else:
                # Left stick: pyglet lefty is inverted relative to OpenGL Y-up
                raw_x = float(getattr(controller, "leftx", 0.0))
                raw_y = -float(getattr(controller, "lefty", 0.0))
                raw_mag = math.hypot(raw_x, raw_y)
                if raw_mag <= CONTROLLER_DEADZONE:
                    continue
                # Smoothly rescale magnitude from [deadzone, 1.0] -> [0.0, 1.0]
                scaled_mag = min(1.0, (raw_mag - CONTROLLER_DEADZONE) / (1.0 - CONTROLLER_DEADZONE))
                vx = (raw_x / raw_mag) * scaled_mag
                vy = (raw_y / raw_mag) * scaled_mag
                mag = scaled_mag

            if mag > best_mag:
                best_x, best_y, best_mag = vx, vy, mag

        return best_x, best_y

    def rumble_weak(self, strength: float = 0.35, duration: float = 0.08) -> None:
        for controller in self.controllers:
            try:
                controller.rumble_play_weak(strength, duration)
            except Exception:
                pass

    def rumble_strong(self, strength: float = 0.8, duration: float = 0.25) -> None:
        for controller in self.controllers:
            try:
                controller.rumble_play_strong(strength, duration)
            except Exception:
                pass


gamepad = GamepadManager()
