import math
from pathlib import Path
import random
from PIL import Image, ImageDraw
import arcade
from config import (
    ASPHALT_COLOR,
    ASPHALT_SPRITE,
    CAR_COLOR,
    CAR_HEIGHT,
    CAR_SPEED,
    CAR_SPRITES,
    CAR_WIDTH,
    COCKROACH_COLOR,
    COCKROACH_FLEE_RANGE,
    COCKROACH_HEIGHT,
    COCKROACH_SPEED,
    COCKROACH_SPRITE,
    COCKROACH_SPRITE_BASE_ANGLE,
    COCKROACH_WIDTH,
    DOG_BROWN_SPRITE,
    DOG_CHASE_RANGE,
    DOG_COLOR,
    DOG_DARK_SPRITE,
    DOG_HEIGHT,
    DOG_RANDOM_PAUSE,
    DOG_RANDOM_RUN_MAX,
    DOG_RANDOM_RUN_MIN,
    DOG_RANDOM_TURN_MAX,
    DOG_RANDOM_TURN_MIN,
    DOG_SPEED,
    DOG_SPRITE,
    DOG_SPRITE_BASE_ANGLE,
    DOG_WIDTH,
    ENTITY_SHADOW_OFFSET_X,
    ENTITY_SHADOW_OFFSET_Y,
    FLOOR_SPRITE,
    FLOWER_PATCH_COLOR,
    FLOWER_PATCH_SPRITE,
    GAME_BG_COLOR,
    HEART_EMPTY_SPRITE,
    HEART_FULL_SPRITE,
    KITCHEN_FLOOR_COLOR,
    KITCHEN_FLOOR_SPRITE,
    LEMON_COLOR,
    LEMON_SIZE,
    LEMON_SPRITE,
    MOSS_PATCH_COLOR,
    MOSS_PATCH_SPRITE,
    NATURE_GRASS_COLOR,
    NATURE_GRASS_SPRITE,
    PARK_GRASS_COLOR,
    PARK_GRASS_SPRITE,
    PLASTIC_COLOR,
    PLASTIC_RADIUS,
    PLASTIC_SIZE,
    PLASTIC_SPRITE,
    PLASTIC_STRENGTH,
    PLAYER_COLOR,
    PLAYER_HITBOX_SCALE,
    PLAYER_SIZE,
    PLAYER_SPRITE,
    PLAYER_SPRITE_BASE_ANGLE,
    PLAYER_TURN_SPEED,
    PUDDLE_COLOR,
    PUDDLE_SIZE,
    PUDDLE_SPRITE,
    RIVER_WATER_COLOR,
    RIVER_WATER_SPRITE,
    RUG_COLOR,
    RUG_SPRITE,
    SEWER_CAT_FLEE_RANGE,
    SEWER_CAT_SPEED,
    SEWER_FLOOR_COLOR,
    SEWER_FLOOR_SPRITE,
    SEWER_WATER_COLOR,
    SEWER_WATER_SPRITE,
    SHADOW_COLOR,
    SIDEWALK_COLOR,
    SIDEWALK_SPRITE,
    TILE_SIZE,
    WALL_SHADOW_SIZE,
)

_TEXTURE_CACHE: dict[Path, arcade.Texture | None] = {}
_EFFECT_TEXTURE_CACHE: dict[str, arcade.Texture] = {}
_HEART_TEXTURES_CACHE: tuple[arcade.Texture, arcade.Texture] | None = None
_PLAYER_ANIM_CACHE: dict[Path, tuple[list[arcade.Texture], list[arcade.Texture]]] = {}
_DOG_ANIM_CACHE: dict[Path, list[arcade.Texture]] = {}
_WATER_ANIM_CACHE: dict[str, list[arcade.Texture]] = {}

_HEART_PIXELS = (
    "................",
    "..####....####..",
    ".#HHHH#..#RRRR#.",
    "#HWWWRR##RRRRRD#",
    "#HWRRRRRRRRRRRD#",
    "#HRRRRRRRRRRRRD#",
    "#RRRRRRRRRRRRRD#",
    ".#RRRRRRRRRRRD#.",
    "..#RRRRRRRRRD#..",
    "...#RRRRRRRD#...",
    "....#RRRRRD#....",
    ".....#RRRD#.....",
    "......#RD#......",
    ".......##.......",
    "................",
    "................",
)


def _render_pixel_heart(palette: dict[str, tuple[int, int, int, int]]) -> arcade.Texture:
    h = len(_HEART_PIXELS)
    w = len(_HEART_PIXELS[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(_HEART_PIXELS):
        for x, ch in enumerate(row):
            color = palette.get(ch)
            if color is not None:
                px[x, y] = color
    return arcade.Texture(img)


def get_heart_textures() -> tuple[arcade.Texture, arcade.Texture]:
    """Return cached (full_heart, empty_heart) textures, using custom PNGs if present."""
    global _HEART_TEXTURES_CACHE
    if _HEART_TEXTURES_CACHE is not None:
        return _HEART_TEXTURES_CACHE

    full_tex = load_custom_texture(HEART_FULL_SPRITE)
    empty_tex = load_custom_texture(HEART_EMPTY_SPRITE)

    if full_tex is not None and empty_tex is None:
        # Derive a darkened, desaturated empty heart from the custom heart.png
        with Image.open(HEART_FULL_SPRITE) as raw:
            rgba = raw.convert("RGBA")
            r, g, b, a = rgba.split()
            gray = rgba.convert("L").point(lambda v: int(v * 0.28))
            dim_a = a.point(lambda v: int(v * 0.72))
            empty_img = Image.merge("RGBA", (gray, gray, gray, dim_a))
        empty_tex = arcade.Texture(empty_img)

    if full_tex is None:
        full_tex = _render_pixel_heart(
            {
                "#": (20, 12, 18, 255),
                "W": (255, 235, 240, 255),
                "H": (255, 95, 115, 255),
                "R": (230, 35, 55, 255),
                "D": (165, 18, 38, 255),
            }
        )

    if empty_tex is None:
        empty_tex = _render_pixel_heart(
            {
                "#": (20, 12, 18, 220),
                "W": (62, 54, 66, 175),
                "H": (58, 50, 62, 175),
                "R": (52, 45, 56, 175),
                "D": (36, 31, 40, 185),
            }
        )

    _HEART_TEXTURES_CACHE = (full_tex, empty_tex)
    return _HEART_TEXTURES_CACHE


def get_ring_texture(size: int = 128, thickness: int = 4) -> arcade.Texture:
    """Return a cached white circle-ring texture (tintable via sprite.color)."""
    key = f"ring_{size}_{thickness}"
    if key not in _EFFECT_TEXTURE_CACHE:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse((1, 1, size - 2, size - 2), outline=(255, 255, 255, 255), width=thickness)
        _EFFECT_TEXTURE_CACHE[key] = arcade.Texture(img)
    return _EFFECT_TEXTURE_CACHE[key]


def get_glow_texture(size: int = 128) -> arcade.Texture:
    """Return a cached soft radial glow texture (tintable via sprite.color)."""
    key = f"glow_{size}"
    if key not in _EFFECT_TEXTURE_CACHE:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        cx = size / 2
        for step in range(12, 0, -1):
            frac = step / 12.0
            r = (size * 0.48) * frac
            alpha = int(170 * (1.0 - frac) ** 1.4 + 20)
            draw.ellipse((cx - r, cx - r, cx + r, cx + r), fill=(255, 255, 255, min(255, alpha)))
        _EFFECT_TEXTURE_CACHE[key] = arcade.Texture(img)
    return _EFFECT_TEXTURE_CACHE[key]


def get_iris_mask_texture(size: int = 512) -> tuple[arcade.Texture, float]:
    """Return a cached (texture, hole_radius_ratio) dark mask with a transparent circular center."""
    key = f"iris_mask_{size}"
    hole_radius = size * 0.47
    if key not in _EFFECT_TEXTURE_CACHE:
        img = Image.new("RGBA", (size, size), (12, 12, 16, 255))
        hi = size * 2
        alpha = Image.new("L", (hi, hi), 255)
        draw = ImageDraw.Draw(alpha)
        pad = int(hi / 2 - hole_radius * 2)
        draw.ellipse((pad, pad, hi - pad, hi - pad), fill=0)
        alpha = alpha.resize((size, size), Image.Resampling.BILINEAR)
        img.putalpha(alpha)
        _EFFECT_TEXTURE_CACHE[key] = arcade.Texture(img)
    return _EFFECT_TEXTURE_CACHE[key], hole_radius / size


def find_decor_blocks(
    level_map,
) -> tuple[list[tuple[int, int, int, int]], list[tuple[str, int, int, int, int]]]:
    """Group contiguous decor tiles into multi-tile footprints.

    Returns:
        rug_blocks: list of (row, col, w_tiles, h_tiles) for walkable 'U' rugs (prefers 2x2)
        furniture_blocks: list of (char, row, col, w_tiles, h_tiles) for 'D' (1x2/2x1),
                          'T' (2x1/1x2), and 'K' (1x1)
    """
    rows = len(level_map)

    def cell(r: int, c: int) -> str:
        if 0 <= r < rows and 0 <= c < len(level_map[r]):
            return level_map[r][c]
        return ""

    used: set[tuple[int, int]] = set()
    rug_blocks: list[tuple[int, int, int, int]] = []
    furniture_blocks: list[tuple[str, int, int, int, int]] = []

    def all_free(r: int, c: int, w: int, h: int, ch: str) -> bool:
        for dr in range(h):
            for dc in range(w):
                if (r + dr, c + dc) in used or cell(r + dr, c + dc) != ch:
                    return False
        return True

    def mark(r: int, c: int, w: int, h: int) -> None:
        for dr in range(h):
            for dc in range(w):
                used.add((r + dr, c + dc))

    for r in range(rows):
        for c in range(len(level_map[r])):
            if (r, c) in used:
                continue
            ch = level_map[r][c]
            if ch == "U":
                if all_free(r, c, 2, 2, "U"):
                    mark(r, c, 2, 2)
                    rug_blocks.append((r, c, 2, 2))
                elif all_free(r, c, 2, 1, "U"):
                    mark(r, c, 2, 1)
                    rug_blocks.append((r, c, 2, 1))
                elif all_free(r, c, 1, 2, "U"):
                    mark(r, c, 1, 2)
                    rug_blocks.append((r, c, 1, 2))
                else:
                    mark(r, c, 1, 1)
                    rug_blocks.append((r, c, 1, 1))
            elif ch == "D":
                if all_free(r, c, 1, 2, "D"):
                    mark(r, c, 1, 2)
                    furniture_blocks.append(("D", r, c, 1, 2))
                elif all_free(r, c, 2, 1, "D"):
                    mark(r, c, 2, 1)
                    furniture_blocks.append(("D", r, c, 2, 1))
                else:
                    mark(r, c, 1, 1)
                    furniture_blocks.append(("D", r, c, 1, 1))
            elif ch in ("T", "F", "N"):
                if all_free(r, c, 2, 1, ch):
                    mark(r, c, 2, 1)
                    furniture_blocks.append((ch, r, c, 2, 1))
                elif all_free(r, c, 1, 2, ch):
                    mark(r, c, 1, 2)
                    furniture_blocks.append((ch, r, c, 1, 2))
                else:
                    mark(r, c, 1, 1)
                    furniture_blocks.append((ch, r, c, 1, 1))
            elif ch in ("K", "X", "O", "M", "A", "Y", "Q"):
                mark(r, c, 1, 1)
                furniture_blocks.append((ch, r, c, 1, 1))

    return rug_blocks, furniture_blocks


def get_water_cells(level_map: list[str], theme: str) -> set[tuple[int, int]]:
    """Return every (row, col) cell that renders as animated water in Nature or Sewer levels."""
    if theme == "nature":
        anchors = ("L",)
        excluded = ("#", ".", "U", "A", "Y")
    elif theme == "sewer":
        anchors = ("L", "Z", "W")
        excluded = ("#", ".", "U", "N", "A", "Y", "Q")
    else:
        return set()

    rows = len(level_map)
    water_cells: set[tuple[int, int]] = set()
    for r, row in enumerate(level_map):
        for c, ch in enumerate(row):
            if ch in anchors:
                water_cells.add((r, c))
            elif ch not in excluded:
                adj = sum(
                    1
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= r + dr < rows
                    and 0 <= c + dc < len(level_map[r + dr])
                    and level_map[r + dr][c + dc] in anchors
                )
                if adj >= 2:
                    water_cells.add((r, c))
    return water_cells


def get_nature_water_cells(level_map: list[str]) -> set[tuple[int, int]]:
    """Return every (row, col) cell that pulls the player upward in Nature levels."""
    return get_water_cells(level_map, "nature")


def get_water_animation_textures(theme: str, num_frames: int = 16) -> list[arcade.Texture]:
    """Return cached seamless pixel-art water flow frames for Nature rivers or Sewer canals."""
    if theme in _WATER_ANIM_CACHE:
        return _WATER_ANIM_CACHE[theme]

    ts = TILE_SIZE
    if theme == "nature":
        src_path, fallback = RIVER_WATER_SPRITE, RIVER_WATER_COLOR
    elif theme == "sewer":
        src_path, fallback = SEWER_WATER_SPRITE, SEWER_WATER_COLOR
    else:
        return []

    if src_path.is_file():
        with Image.open(src_path) as raw:
            base = raw.convert("RGBA").resize((ts, ts), Image.Resampling.NEAREST)
    else:
        base = Image.new("RGBA", (ts, ts), (*fallback[:3], 255))

    src_px = base.load()
    frames: list[arcade.Texture] = []
    step_px = max(2, ts // num_frames)

    for i in range(num_frames):
        frame = Image.new("RGBA", (ts, ts), (0, 0, 0, 255))
        dst_px = frame.load()
        shift = (i * step_px) % ts
        phase = (i / num_frames) * 2.0 * math.pi

        if theme == "nature":
            # Scroll upward (y_src = (y + shift) % ts) so chevrons & ripples rush northward
            for y in range(ts):
                sy = (y + shift) % ts
                # Gentle 2px pixel-snapped ripple wobble across columns
                dx = int(round(math.sin(phase + (y / ts) * 2.0 * math.pi) * 1.0)) * 2
                for x in range(ts):
                    dst_px[x, y] = src_px[(x + dx) % ts, sy]
            # Crisp sparkling water glints riding upward along the stream
            draw = ImageDraw.Draw(frame)
            glints = ((14, 18, 0.0), (48, 34, 2.1), (22, 52, 4.2))
            for gx, gy, offset in glints:
                bright = 0.5 + 0.5 * math.sin(phase + offset)
                if bright > 0.55:
                    gy_cur = (gy - shift) % ts
                    col = (232, 252, 255, 255) if bright > 0.82 else (142, 224, 250, 255)
                    draw.rectangle((gx, gy_cur, min(ts - 1, gx + 1), min(ts - 1, gy_cur + 1)), fill=col)
        else:
            # Sewer emerald canal: smooth downward drift + subtle wavy shimmer
            for y in range(ts):
                sy = (y - shift) % ts
                dx = int(round(math.sin(phase + (y / ts) * 2.0 * math.pi) * 1.0)) * 2
                for x in range(ts):
                    dst_px[x, y] = src_px[(x + dx) % ts, sy]
            draw = ImageDraw.Draw(frame)
            sparks = ((18, 12, 0.0), (46, 28, 2.0), (28, 48, 4.1))
            for gx, gy, offset in sparks:
                bright = 0.5 + 0.5 * math.sin(phase + offset)
                if bright > 0.58:
                    gy_cur = (gy + shift) % ts
                    col = (146, 248, 194, 255) if bright > 0.84 else (88, 206, 158, 255)
                    draw.rectangle((gx, gy_cur, min(ts - 1, gx + 1), min(ts - 1, gy_cur + 1)), fill=col)

        frames.append(arcade.Texture(frame))

    _WATER_ANIM_CACHE[theme] = frames
    return frames


def build_baked_floor_texture(
    level_map: list[str],
    theme: str = "house",
    transparent_water: bool = False,
) -> arcade.Texture:
    """Pre-bake static floor tiles + multi-tile rugs/grass + road/river edges + wall shadows."""
    rows = len(level_map)
    cols = max((len(row) for row in level_map), default=0)
    ts = TILE_SIZE
    s = WALL_SHADOW_SIZE
    w = cols * ts
    h = rows * ts
    is_city = theme == "city"
    is_sewer = theme == "sewer"
    is_nature = theme == "nature"

    if is_city:
        primary_path, primary_fallback = SIDEWALK_SPRITE, SIDEWALK_COLOR
        secondary_path, secondary_fallback = ASPHALT_SPRITE, ASPHALT_COLOR
        patch_path, patch_fallback = PARK_GRASS_SPRITE, PARK_GRASS_COLOR
        secondary_anchors = ("L", "Z", "W")
    elif is_sewer:
        primary_path, primary_fallback = SEWER_FLOOR_SPRITE, SEWER_FLOOR_COLOR
        secondary_path, secondary_fallback = SEWER_WATER_SPRITE, SEWER_WATER_COLOR
        patch_path, patch_fallback = MOSS_PATCH_SPRITE, MOSS_PATCH_COLOR
        secondary_anchors = ("L", "Z", "W")
    elif is_nature:
        primary_path, primary_fallback = NATURE_GRASS_SPRITE, NATURE_GRASS_COLOR
        secondary_path, secondary_fallback = RIVER_WATER_SPRITE, RIVER_WATER_COLOR
        patch_path, patch_fallback = FLOWER_PATCH_SPRITE, FLOWER_PATCH_COLOR
        secondary_anchors = ("L",)
    else:
        primary_path, primary_fallback = FLOOR_SPRITE, GAME_BG_COLOR
        secondary_path, secondary_fallback = KITCHEN_FLOOR_SPRITE, KITCHEN_FLOOR_COLOR
        patch_path, patch_fallback = RUG_SPRITE, RUG_COLOR
        secondary_anchors = ("L", "O", "M")

    if primary_path.is_file():
        with Image.open(primary_path) as raw:
            base_tile = raw.convert("RGBA").resize((ts, ts), Image.Resampling.NEAREST)
    else:
        base_tile = Image.new("RGBA", (ts, ts), (*primary_fallback[:3], 255))

    if secondary_path.is_file():
        with Image.open(secondary_path) as raw_k:
            secondary_tile = raw_k.convert("RGBA").resize((ts, ts), Image.Resampling.NEAREST)
    else:
        secondary_tile = Image.new("RGBA", (ts, ts), (*secondary_fallback[:3], 255))

    if patch_path.is_file():
        with Image.open(patch_path) as raw_rug:
            rug_src = raw_rug.convert("RGBA")
    else:
        rug_src = Image.new("RGBA", (ts * 2, ts * 2), (*patch_fallback[:3], 255))

    bg_img = Image.new("RGBA", (w, h), (*GAME_BG_COLOR[:3], 255))

    def _is_secondary_tile(r: int, c: int, ch: str) -> bool:
        if ch in secondary_anchors:
            return True
        non_water_decor = ("#", ".", "U", "A", "Y") if is_nature else ("#", ".", "U", "N", "A", "Y", "Q")
        if ch in non_water_decor:
            return False
        adj_s = sum(
            1
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
            if 0 <= r + dr < rows
            and 0 <= c + dc < len(level_map[r + dr])
            and level_map[r + dr][c + dc] in secondary_anchors
        )
        return adj_s >= 2

    transparent_tile = (
        Image.new("RGBA", (ts, ts), (0, 0, 0, 0))
        if (transparent_water and (is_sewer or is_nature))
        else None
    )
    road_cells: set[tuple[int, int]] = set()
    for row_idx, row in enumerate(level_map):
        py = row_idx * ts
        for col_idx, cell in enumerate(row):
            if cell == "#":
                continue
            is_sec = _is_secondary_tile(row_idx, col_idx, cell)
            if (is_city or is_sewer or is_nature) and is_sec:
                road_cells.add((row_idx, col_idx))
            if is_sec and transparent_tile is not None:
                bg_img.paste(transparent_tile, (col_idx * ts, py))
            else:
                bg_img.paste(secondary_tile if is_sec else base_tile, (col_idx * ts, py))

    # Add crisp curbs & lane markings (City), mossy stone rims (Sewer), or sandy riverbanks (Nature)
    if (is_city or is_sewer or is_nature) and road_cells:
        draw = ImageDraw.Draw(bg_img)
        if is_sewer:
            curb_c = (64, 78, 74, 255)
            curb_line = (22, 46, 44, 255)
        elif is_nature:
            curb_c = (138, 114, 78, 255)
            curb_line = (168, 224, 246, 255)
        else:
            curb_c = (158, 154, 146, 255)
            curb_line = (42, 44, 50, 255)
        dash_c = (232, 192, 62, 235)
        for r, c in road_cells:
            px, py = c * ts, r * ts
            up = (r - 1, c) in road_cells
            dn = (r + 1, c) in road_cells
            lt = (r, c - 1) in road_cells
            rt = (r, c + 1) in road_cells
            if not up:
                draw.rectangle((px, py, px + ts - 1, py + 3), fill=curb_c)
                draw.line((px, py + 4, px + ts - 1, py + 4), fill=curb_line)
            if not dn:
                draw.rectangle((px, py + ts - 4, px + ts - 1, py + ts - 1), fill=curb_c)
                draw.line((px, py + ts - 5, px + ts - 1, py + ts - 5), fill=curb_line)
            if not lt:
                draw.rectangle((px, py, px + 3, py + ts - 1), fill=curb_c)
                draw.line((px + 4, py, px + 4, py + ts - 1), fill=curb_line)
            if not rt:
                draw.rectangle((px + ts - 4, py, px + ts - 1, py + ts - 1), fill=curb_c)
                draw.line((px + ts - 5, py, px + ts - 5, py + ts - 1), fill=curb_line)
            # Dashed yellow centerline on 2-lane horizontal or vertical city streets
            if is_city:
                if dn and not up and (r + 2, c) not in road_cells and (lt or rt):
                    draw.rectangle((px + 12, py + ts - 3, px + ts - 13, py + ts + 2), fill=dash_c)
                if rt and not lt and (r, c + 2) not in road_cells and (up or dn):
                    draw.rectangle((px + ts - 3, py + 12, px + ts + 2, py + ts - 13), fill=dash_c)

    # Composite multi-tile rugs (2x2 native, or scaled cleanly to fit any rug patch)
    rug_blocks, _ = find_decor_blocks(level_map)
    rug_resized_cache: dict[tuple[int, int], Image.Image] = {}
    for r, c, wt, ht in rug_blocks:
        size_px = (wt * ts, ht * ts)
        if size_px not in rug_resized_cache:
            if rug_src.size == size_px:
                rug_resized_cache[size_px] = rug_src
            else:
                rug_resized_cache[size_px] = rug_src.resize(size_px, Image.Resampling.NEAREST)
        bg_img.alpha_composite(rug_resized_cache[size_px], dest=(c * ts, r * ts))

    if s > 0:
        top_sh = Image.new("RGBA", (ts, s), SHADOW_COLOR)
        left_sh = Image.new("RGBA", (s, ts), SHADOW_COLOR)
        left_trim_sh = Image.new("RGBA", (s, ts - s), SHADOW_COLOR) if s < ts else None
        corner_sh = Image.new("RGBA", (s, s), SHADOW_COLOR)

        def is_wall(r: int, c: int) -> bool:
            return 0 <= r < rows and 0 <= c < len(level_map[r]) and level_map[r][c] == "#"

        for row_idx, row in enumerate(level_map):
            py = row_idx * ts
            for col_idx, cell in enumerate(row):
                if cell == "#":
                    continue
                px = col_idx * ts
                wa = is_wall(row_idx - 1, col_idx)
                wl = is_wall(row_idx, col_idx - 1)
                wtl = is_wall(row_idx - 1, col_idx - 1)

                if wa:
                    bg_img.alpha_composite(top_sh, dest=(px, py))
                if wl:
                    if wa and left_trim_sh is not None:
                        bg_img.alpha_composite(left_trim_sh, dest=(px, py + s))
                    elif not wa:
                        bg_img.alpha_composite(left_sh, dest=(px, py))
                if wtl and not wa and not wl:
                    bg_img.alpha_composite(corner_sh, dest=(px, py))

    return arcade.Texture(bg_img)


def load_custom_texture(path: Path | None) -> arcade.Texture | None:
    """Load and cache a custom sprite texture, returning None if the file doesn't exist."""
    if path is None:
        return None
    if path not in _TEXTURE_CACHE:
        if path.is_file():
            _TEXTURE_CACHE[path] = arcade.load_texture(
                path,
                hit_box_algorithm=arcade.hitbox.algo_bounding_box,
            )
        else:
            _TEXTURE_CACHE[path] = None
    return _TEXTURE_CACHE[path]


def clear_texture_cache() -> None:
    """Clear cached textures so edited or newly added sprite files reload on reset."""
    global _HEART_TEXTURES_CACHE
    _TEXTURE_CACHE.clear()
    _PLAYER_ANIM_CACHE.clear()
    _DOG_ANIM_CACHE.clear()
    _WATER_ANIM_CACHE.clear()
    _HEART_TEXTURES_CACHE = None


def _find_cat_tail_start(im: Image.Image) -> tuple[int, float, float] | None:
    """Locate (tail_y, tail_center_x, curl_sign) where the cat's tail meets the body."""
    w, h = im.size
    px = im.load()
    widest = 0
    tail_y: int | None = None
    tail_cx = w / 2.0
    for y in range(h // 3, h):
        xs = [x for x in range(w) if px[x, y][3] > 20]
        if not xs:
            continue
        row_w = max(xs) - min(xs) + 1
        if row_w > widest:
            widest = row_w
        if widest >= 12 and row_w <= 8 and y >= h * 0.68:
            tail_y = y
            tail_cx = (min(xs) + max(xs)) / 2.0
            break
    if tail_y is None:
        return None
    tip_xs = [
        x
        for y in range(tail_y + 2, h)
        for x in range(w)
        if px[x, y][3] > 20
    ]
    tip_mean = (sum(tip_xs) / len(tip_xs)) if tip_xs else tail_cx
    curl_sign = 1.0 if tip_mean >= tail_cx else -1.0
    return tail_y, tail_cx, curl_sign


def _build_cat_frame(
    im: Image.Image,
    stride_side: int,
    tail_mirror: bool,
    tail_shift: float,
    tail_info: tuple[int, float, float] | None,
    waist_half: float,
) -> Image.Image:
    """Generate a crisp pixel-art cat frame with inverse-mapped paw stride & clean tail wag."""
    w, h = im.size
    src = im.load()
    tail_y = tail_info[0] if tail_info is not None else h
    tail_cx = tail_info[1] if tail_info is not None else w / 2.0
    cx = w / 2.0

    if stride_side == 0:
        out = im.copy()
        dst = out.load()
        if tail_info is not None:
            for y in range(tail_y, h):
                for x in range(w):
                    dst[x, y] = (0, 0, 0, 0)
    else:
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dst = out.load()
        for x in range(w):
            dist = abs(x - cx)
            outer = max(0.0, min(1.0, (dist - waist_half * 0.55) / max(4.0, waist_half * 0.45)))
            is_left = x < cx
            dir_sign = stride_side if is_left else -stride_side
            for y in range(tail_y):
                if y <= 11:
                    vy = 0.0
                elif y < 34:
                    vy = min(1.0, (y - 11) / 5.0) * min(1.0, (34 - y) / 9.0)
                else:
                    vy = -min(1.0, (y - 34) / 8.0)
                dy = dir_sign * vy * outer * 2.5
                sy = int(round(y - dy))
                if 0 <= sy < tail_y:
                    dst[x, y] = src[x, sy]

    if tail_info is not None:
        tail_end = tail_y
        for y in range(tail_y, h):
            if any(src[x, y][3] > 20 for x in range(w)):
                tail_end = y
        tail_h = max(1, tail_end - tail_y)
        for y in range(tail_y, h):
            frac = (y - tail_y) / tail_h
            row_dx = int(round(tail_shift * (frac ** 1.25)))
            for x in range(w):
                c = src[x, y]
                if c[3] <= 20:
                    continue
                bx = int(round(2 * tail_cx - x)) if tail_mirror else x
                nx = bx + row_dx
                if 0 <= nx < w:
                    dst[nx, y] = c

    return out


def _load_numbered_frames(base_path: Path, suffix: str) -> list[arcade.Texture]:
    """Load optional custom animation frames like player_walk_1.png, player_walk_2.png..."""
    frames: list[arcade.Texture] = []
    for idx in range(1, 17):
        for pattern in (f"{base_path.stem}_{suffix}_{idx}", f"{base_path.stem}_{suffix}{idx}"):
            candidate = base_path.with_name(pattern + base_path.suffix)
            tex = load_custom_texture(candidate)
            if tex is not None:
                frames.append(tex)
                break
        else:
            if frames:
                break
    return frames


def get_player_animation_textures(
    sprite_path: Path | None,
) -> tuple[list[arcade.Texture], list[arcade.Texture]]:
    """Return cached (idle_frames, walk_frames) for a player sprite."""
    if sprite_path is None or not sprite_path.is_file():
        return [], []
    if sprite_path in _PLAYER_ANIM_CACHE:
        return _PLAYER_ANIM_CACHE[sprite_path]

    custom_idle = _load_numbered_frames(sprite_path, "idle")
    custom_walk = _load_numbered_frames(sprite_path, "walk")

    with Image.open(sprite_path) as raw:
        im = raw.convert("RGBA")

    w, h = im.size
    src = im.load()
    tail_info = _find_cat_tail_start(im)
    curl_sign = tail_info[2] if tail_info is not None else 1.0

    widths = []
    for y in range(int(h * 0.44), int(h * 0.62)):
        xs = [x for x in range(w) if src[x, y][3] > 20]
        if xs:
            widths.append((max(xs) - min(xs)) / 2.0)
    waist_half = min(widths) if widths else w * 0.16

    if custom_idle:
        idle_frames = custom_idle
    else:
        t0 = arcade.Texture(_build_cat_frame(im, 0, False, 0.0, tail_info, waist_half))
        t1 = arcade.Texture(_build_cat_frame(im, 0, False, -curl_sign * 3.0, tail_info, waist_half))
        t2 = arcade.Texture(_build_cat_frame(im, 0, True, curl_sign * 3.0, tail_info, waist_half))
        t3 = arcade.Texture(_build_cat_frame(im, 0, True, 0.0, tail_info, waist_half))
        # Smooth 6-step ping-pong tail wag while standing
        idle_frames = [t0, t1, t2, t3, t2, t1]

    if custom_walk:
        walk_frames = custom_walk
    else:
        w0 = arcade.Texture(_build_cat_frame(im, +1, False, 0.0, tail_info, waist_half))
        w1 = arcade.Texture(_build_cat_frame(im, 0, False, -curl_sign * 2.5, tail_info, waist_half))
        w2 = arcade.Texture(_build_cat_frame(im, -1, True, 0.0, tail_info, waist_half))
        w3 = arcade.Texture(_build_cat_frame(im, 0, True, curl_sign * 2.5, tail_info, waist_half))
        walk_frames = [w0, w1, w2, w3]

    _PLAYER_ANIM_CACHE[sprite_path] = (idle_frames, walk_frames)
    return idle_frames, walk_frames


def _build_dog_frame(im: Image.Image, stride_side: int, tail_dx: float) -> Image.Image:
    """Generate a crisp pixel-art dog trot frame with inverse-mapped paw stride & tail wag."""
    w, h = im.size
    src = im.load()
    cx = (w - 1) / 2.0
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dst = out.load()

    for y in range(h):
        if y <= 11 or y >= 55:
            vy = 0.0
        elif y < 33:
            vy = min(1.0, (y - 11) / 4.0) * min(1.0, (33 - y) / 9.0)
        else:
            vy = -min(1.0, (y - 33) / 7.0) * min(1.0, (55 - y) / 7.0)

        for x in range(w):
            dist = abs(x - cx)
            outer = max(0.0, min(1.0, (dist - 14.0) / 5.5))
            is_left = x < cx
            dir_sign = stride_side if is_left else -stride_side
            dy = dir_sign * vy * outer * 3.0

            dx = 0.0
            if tail_dx != 0.0 and y >= 43:
                ty = min(1.0, (y - 43) / 8.0)
                tx = max(0.0, 1.0 - abs(x - cx) / 13.0)
                dx = tail_dx * ty * tx

            sx = int(round(x - dx))
            sy = int(round(y - dy))
            if 0 <= sx < w and 0 <= sy < h:
                dst[x, y] = src[sx, sy]
    return out


def get_dog_animation_textures(sprite_path: Path | None = DOG_SPRITE) -> list[arcade.Texture]:
    """Return cached 4-frame trot animation for the dog sprite (or custom dog_walk_*.png)."""
    if sprite_path is None or not sprite_path.is_file():
        return []
    if sprite_path in _DOG_ANIM_CACHE:
        return _DOG_ANIM_CACHE[sprite_path]

    custom_walk = _load_numbered_frames(sprite_path, "walk")
    if custom_walk:
        _DOG_ANIM_CACHE[sprite_path] = custom_walk
        return custom_walk

    with Image.open(sprite_path) as raw:
        im = raw.convert("RGBA")

    f0 = arcade.Texture(_build_dog_frame(im, +1, -1.8))
    f1 = arcade.Texture(im.copy())
    f2 = arcade.Texture(_build_dog_frame(im, -1, 1.8))
    frames = [f0, f1, f2, f1]
    _DOG_ANIM_CACHE[sprite_path] = frames
    return frames


def create_sprite(
    image_path: Path | None,
    width: float,
    height: float,
    center_x: float,
    center_y: float,
    fallback_color: tuple[int, int, int] | arcade.types.Color,
    fallback_angle: float = 0.0,
) -> arcade.Sprite:
    """Create a sprite from a custom image if present, else fall back to a solid box."""
    texture = load_custom_texture(image_path)
    if texture is not None:
        scale = (width / texture.width, height / texture.height)
        return arcade.Sprite(
            texture,
            scale=scale,
            center_x=center_x,
            center_y=center_y,
        )
    return arcade.SpriteSolidColor(
        int(width),
        int(height),
        center_x=center_x,
        center_y=center_y,
        color=fallback_color,
        angle=fallback_angle,
    )


def _circle_hitbox_points(radius: float, sides: int = 8) -> tuple[tuple[float, float], ...]:
    return tuple(
        (
            radius * math.cos(2 * math.pi * i / sides),
            radius * math.sin(2 * math.pi * i / sides),
        )
        for i in range(sides)
    )


def create_player_sprite(
    center_x: float,
    center_y: float,
    sprite_path: Path | None = PLAYER_SPRITE,
    fallback_color: tuple[int, int, int] | arcade.types.Color = PLAYER_COLOR,
    width: float = PLAYER_SIZE,
    height: float = PLAYER_SIZE,
) -> "PlayerSprite":
    return PlayerSprite(
        center_x=center_x,
        center_y=center_y,
        sprite_path=sprite_path,
        fallback_color=fallback_color,
        width=width,
        height=height,
    )


class PlayerSprite(arcade.Sprite):
    """Player sprite using a single image that rotates to face movement direction."""

    def __init__(
        self,
        center_x: float,
        center_y: float,
        sprite_path: Path | None = PLAYER_SPRITE,
        fallback_color: tuple[int, int, int] | arcade.types.Color = PLAYER_COLOR,
        width: float = PLAYER_SIZE,
        height: float = PLAYER_SIZE,
    ):
        texture = load_custom_texture(sprite_path)

        if texture is not None:
            super().__init__(
                texture,
                scale=(width / texture.width, height / texture.height),
                center_x=center_x,
                center_y=center_y,
            )
        else:
            fallback = arcade.SpriteSolidColor(
                int(width),
                int(height),
                center_x=center_x,
                center_y=center_y,
                color=fallback_color,
            )
            super().__init__(
                fallback.texture,
                center_x=center_x,
                center_y=center_y,
            )
            self.color = fallback_color

        # Use an inset circular hitbox so turning/rotating never snags corners on walls
        radius = min(width, height) * (PLAYER_HITBOX_SCALE / 2.0)
        self.hit_box = arcade.hitbox.RotatableHitBox(
            _circle_hitbox_points(radius),
            position=self.position,
            scale=(1.0, 1.0),
            angle=self.angle,
        )
        self.angle = PLAYER_SPRITE_BASE_ANGLE

    def update_facing(self, vx: float, vy: float, delta_time: float) -> None:
        if vx == 0 and vy == 0:
            return

        # Arcade 3.x angles are clockwise in degrees (0 = up, 90 = right, 180 = down, -90 = left)
        target_angle = math.degrees(math.atan2(vx, vy)) + PLAYER_SPRITE_BASE_ANGLE
        angle_diff = (target_angle - self.angle + 180.0) % 360.0 - 180.0
        max_step = PLAYER_TURN_SPEED * delta_time
        if abs(angle_diff) <= max_step:
            self.angle = target_angle
        else:
            self.angle += math.copysign(max_step, angle_diff)


_CARDINAL_DIRS = ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0))


def create_dog_sprite(
    center_x: float,
    center_y: float,
    behavior: str = "roam",
    speed_multiplier: float = 1.0,
    chase_multiplier: float = 1.0,
    sprite_path: Path | None = None,
) -> "DogSprite":
    return DogSprite(
        center_x=center_x,
        center_y=center_y,
        behavior=behavior,
        speed_multiplier=speed_multiplier,
        chase_multiplier=chase_multiplier,
        sprite_path=sprite_path,
    )


class DogSprite(arcade.Sprite):
    """Top-down hazard (patrolling/roaming dog, pulling plastic, defeatable lemon, or puddle)."""

    def __init__(
        self,
        center_x: float,
        center_y: float,
        behavior: str = "roam",
        speed_multiplier: float = 1.0,
        chase_multiplier: float = 1.0,
        sprite_path: Path | None = None,
    ):
        self.behavior = behavior
        self.speed = DOG_SPEED * speed_multiplier
        self.chase_range = DOG_CHASE_RANGE * chase_multiplier

        if behavior == "horizontal":
            self.dir_x, self.dir_y = 1.0, 0.0
        elif behavior == "vertical":
            self.dir_x, self.dir_y = 0.0, -1.0
        elif behavior == "random":
            rad = math.radians(random.uniform(0.0, 360.0))
            self.dir_x, self.dir_y = math.sin(rad), math.cos(rad)
        elif behavior in ("plastic", "lemon", "puddle"):
            self.dir_x, self.dir_y = 0.0, 1.0
            self.speed = 0.0
        else:
            self.dir_x, self.dir_y = 1.0, 0.0

        # State for moving dogs: runs, stops ~1s for a 360-deg spin, resumes
        self._rand_state = "running"
        self._rand_timer = random.uniform(DOG_RANDOM_RUN_MIN, DOG_RANDOM_RUN_MAX)
        self._turn_start_angle = 0.0
        self._turn_delta = 0.0
        self._turn_elapsed = 0.0

        self.defeatable_with_powerup = behavior == "lemon"
        self.pull_radius = PLASTIC_RADIUS if behavior == "plastic" else 0.0
        self.pull_strength = PLASTIC_STRENGTH * speed_multiplier if behavior == "plastic" else 0.0
        self._pulse_phase = 0.0

        if behavior == "plastic":
            resolved_path = sprite_path or PLASTIC_SPRITE
            width = height = PLASTIC_SIZE
            fallback_color = PLASTIC_COLOR
        elif behavior == "lemon":
            resolved_path = sprite_path or LEMON_SPRITE
            width = height = LEMON_SIZE
            fallback_color = LEMON_COLOR
        elif behavior == "puddle":
            resolved_path = sprite_path or PUDDLE_SPRITE
            width = height = PUDDLE_SIZE
            fallback_color = PUDDLE_COLOR
        else:
            resolved_path = sprite_path or DOG_SPRITE
            if resolved_path in (DOG_SPRITE, DOG_BROWN_SPRITE, DOG_DARK_SPRITE):
                width, height = DOG_WIDTH, DOG_HEIGHT
            elif resolved_path is not None and resolved_path.stem in ("slime_monster", "sewer_wisp", "hornet"):
                width, height = 56, 56
            elif resolved_path is not None and resolved_path.stem == "snake":
                width, height = 44, 64
            else:
                width, height = DOG_WIDTH, DOG_HEIGHT
            fallback_color = DOG_COLOR

        texture = load_custom_texture(resolved_path)
        if texture is not None:
            super().__init__(
                texture,
                scale=(width / texture.width, height / texture.height),
                center_x=center_x,
                center_y=center_y,
            )
        else:
            fallback = arcade.SpriteSolidColor(
                width,
                height,
                center_x=center_x,
                center_y=center_y,
                color=fallback_color,
            )
            super().__init__(
                fallback.texture,
                center_x=center_x,
                center_y=center_y,
            )
            self.color = fallback_color

        self._base_scale = self.scale
        self._anim_phase = random.uniform(0.0, 4.0)
        is_dog_breed = resolved_path in (DOG_SPRITE, DOG_BROWN_SPRITE, DOG_DARK_SPRITE)
        self._walk_frames = (
            get_dog_animation_textures(resolved_path)
            if behavior not in ("plastic", "lemon", "puddle") and is_dog_breed
            else []
        )
        self._is_monster_squish = (
            behavior not in ("plastic", "lemon", "puddle") and not is_dog_breed
        )

        # Slightly inset circular hitbox so dogs glide cleanly through corridors
        hitbox_factor = 0.34 if behavior == "puddle" else 0.42
        self.collision_radius = min(width, height) * hitbox_factor
        self.hit_box = arcade.hitbox.RotatableHitBox(
            _circle_hitbox_points(self.collision_radius),
            position=self.position,
            scale=(1.0, 1.0),
            angle=self.angle,
        )
        if behavior != "puddle":
            self.angle = math.degrees(math.atan2(self.dir_x, self.dir_y)) + DOG_SPRITE_BASE_ANGLE

    def _hits_wall(self, cx: float, cy: float, walls) -> bool:
        if isinstance(walls, WallGrid):
            return walls.collides_circle(cx, cy, self.collision_radius)
        old_pos = self.position
        self.position = (cx, cy)
        blocked = bool(arcade.check_for_collision_with_list(self, walls))
        self.position = old_pos
        return blocked

    def _can_move(self, dx: float, dy: float, dist: float, walls) -> bool:
        return not self._hits_wall(self.center_x + dx * dist, self.center_y + dy * dist, walls)

    def _choose_next_direction(
        self,
        walls,
        player: arcade.Sprite | None,
        probe_dist: float,
    ) -> None:
        if self.behavior in ("horizontal", "vertical"):
            self.dir_x = -self.dir_x
            self.dir_y = -self.dir_y
            return

        reverse = (-self.dir_x, -self.dir_y)
        open_dirs = [d for d in _CARDINAL_DIRS if self._can_move(d[0], d[1], probe_dist, walls)]
        if not open_dirs:
            self.dir_x, self.dir_y = reverse
            return

        candidates = [d for d in open_dirs if d != reverse] or open_dirs

        if player is not None:
            to_px = player.center_x - self.center_x
            to_py = player.center_y - self.center_y
            dist_to_player = math.hypot(to_px, to_py)
            if 0 < dist_to_player <= self.chase_range:
                best = max(candidates, key=lambda d: d[0] * to_px + d[1] * to_py)
                self.dir_x, self.dir_y = best
                return

        # Default roaming: prefer turning 90 degrees clockwise when blocked
        clockwise = (self.dir_y, -self.dir_x)
        counter_cw = (-self.dir_y, self.dir_x)
        if clockwise in candidates:
            self.dir_x, self.dir_y = clockwise
        elif counter_cw in candidates:
            self.dir_x, self.dir_y = counter_cw
        else:
            self.dir_x, self.dir_y = candidates[0]

    def get_pull_force(self, target: arcade.Sprite) -> tuple[float, float]:
        """Return (ax, ay) pull acceleration toward this plastic if target is within pull_radius."""
        if self.pull_radius <= 0.0 or self.pull_strength <= 0.0:
            return 0.0, 0.0

        dx = self.center_x - target.center_x
        dy = self.center_y - target.center_y
        dist = math.hypot(dx, dy)
        if dist <= 1e-3 or dist > self.pull_radius:
            return 0.0, 0.0

        # Stronger tug as the player gets closer
        falloff = 0.35 + 0.65 * (1.0 - dist / self.pull_radius)
        mag = self.pull_strength * falloff
        return (dx / dist) * mag, (dy / dist) * mag

    def _pick_random_open_direction(self, walls, probe_dist: float) -> None:
        """Pick a random 360-degree direction that isn't immediately blocked by a wall."""
        for _ in range(16):
            rad = math.radians(random.uniform(0.0, 360.0))
            dx, dy = math.sin(rad), math.cos(rad)
            if self._can_move(dx, dy, probe_dist, walls):
                self.dir_x, self.dir_y = dx, dy
                return
        self.dir_x, self.dir_y = -self.dir_x, -self.dir_y

    def update_ai(
        self,
        dt: float,
        walls,
        player: arcade.Sprite | None = None,
    ) -> None:
        if self.behavior in ("lemon", "puddle"):
            return

        if self.behavior == "plastic":
            self._pulse_phase = (self._pulse_phase + dt * 1.1) % 1.0
            if player is not None:
                dx = player.center_x - self.center_x
                dy = player.center_y - self.center_y
                dist = math.hypot(dx, dy)
                if 0 < dist <= self.pull_radius:
                    target_angle = math.degrees(math.atan2(dx, dy)) + DOG_SPRITE_BASE_ANGLE
                    angle_diff = (target_angle - self.angle + 180.0) % 360.0 - 180.0
                    max_turn = PLAYER_TURN_SPEED * 0.5 * dt
                    if abs(angle_diff) <= max_turn:
                        self.angle = target_angle
                    else:
                        self.angle += math.copysign(max_turn, angle_diff)
                    return
            self.angle = (self.angle + 45.0 * dt) % 360.0
            return

        # All moving dogs (H, V, E, R) periodically stop for ~1s, spin ~360 deg, then resume
        if self._rand_state == "turning":
            self._turn_elapsed += dt
            progress = min(1.0, self._turn_elapsed / max(1e-3, DOG_RANDOM_PAUSE))
            self.angle = self._turn_start_angle + self._turn_delta * progress
            # Playful rapid paw-patter & tail wag while spinning
            if self._walk_frames:
                self._anim_phase += dt * 12.0
                tex = self._walk_frames[int(self._anim_phase) % len(self._walk_frames)]
                if self.texture is not tex:
                    self.texture = tex
                bx, by = self._base_scale
                pulse = 1.0 + 0.04 * math.sin(self._anim_phase * math.pi)
                self.scale = (bx * pulse, by / pulse)
            elif self._is_monster_squish:
                self._anim_phase += dt * 10.0
                bx, by = self._base_scale
                pulse = 1.0 + 0.08 * math.sin(self._anim_phase)
                self.scale = (bx * pulse, by / pulse)

            if self._turn_elapsed >= DOG_RANDOM_PAUSE:
                self.angle = (self._turn_start_angle + self._turn_delta) % 360.0
                if self.behavior == "random":
                    heading = self.angle - DOG_SPRITE_BASE_ANGLE
                    rad = math.radians(heading)
                    self.dir_x, self.dir_y = math.sin(rad), math.cos(rad)
                    if not self._can_move(self.dir_x, self.dir_y, max(self.speed * dt, 8.0), walls):
                        self._pick_random_open_direction(walls, max(self.speed * dt, 8.0))
                self._rand_state = "running"
                self._rand_timer = random.uniform(DOG_RANDOM_RUN_MIN, DOG_RANDOM_RUN_MAX)
            return

        # Lively running trot animation (paws, fluffy tail wag, subtle squash/stretch)
        if self._walk_frames:
            speed_ratio = max(0.6, self.speed / max(1.0, DOG_SPEED))
            self._anim_phase += dt * 9.0 * speed_ratio
            tex = self._walk_frames[int(self._anim_phase) % len(self._walk_frames)]
            if self.texture is not tex:
                self.texture = tex
            bx, by = self._base_scale
            stretch = math.sin(self._anim_phase * math.pi) * 0.035
            self.scale = (bx * (1.0 - stretch), by * (1.0 + stretch))
        elif self._is_monster_squish:
            self._anim_phase += dt * 8.0
            bx, by = self._base_scale
            squish = math.sin(self._anim_phase) * 0.07
            self.scale = (bx * (1.0 + squish), by * (1.0 - squish))

        step = self.speed * dt
        old_x, old_y = self.center_x, self.center_y
        new_x = old_x + self.dir_x * step
        new_y = old_y + self.dir_y * step

        if self._hits_wall(new_x, new_y, walls):
            if self.behavior == "random":
                self._pick_random_open_direction(walls, max(step, 8.0))
            else:
                self._choose_next_direction(walls, player, max(step, 8.0))
            new_x = old_x + self.dir_x * step
            new_y = old_y + self.dir_y * step
            if not self._hits_wall(new_x, new_y, walls):
                self.position = (new_x, new_y)
        else:
            self.position = (new_x, new_y)

        target_angle = math.degrees(math.atan2(self.dir_x, self.dir_y)) + DOG_SPRITE_BASE_ANGLE
        angle_diff = (target_angle - self.angle + 180.0) % 360.0 - 180.0
        if abs(angle_diff) > 0.1:
            max_turn = PLAYER_TURN_SPEED * dt
            if abs(angle_diff) <= max_turn:
                self.angle = target_angle
            else:
                self.angle += math.copysign(max_turn, angle_diff)

        self._rand_timer -= dt
        if self._rand_timer <= 0.0:
            self._rand_state = "turning"
            self._turn_elapsed = 0.0
            self._turn_start_angle = self.angle
            spin_dir = random.choice((-1.0, 1.0))
            if self.behavior == "random":
                self._turn_delta = spin_dir * random.uniform(
                    DOG_RANDOM_TURN_MIN, DOG_RANDOM_TURN_MAX
                )
            else:
                self._turn_delta = spin_dir * 360.0


def create_car_sprite(
    center_x: float,
    center_y: float,
    axis: str = "horizontal",
    speed_multiplier: float = 1.0,
    variant_index: int = 0,
    sprite_path: Path | None = None,
) -> "CarSprite":
    return CarSprite(
        center_x=center_x,
        center_y=center_y,
        axis=axis,
        speed_multiplier=speed_multiplier,
        variant_index=variant_index,
        sprite_path=sprite_path,
    )


class CarSprite(arcade.Sprite):
    """Fast lane charger (city street cars or fantasy sewer tunnel wyrms)."""

    def __init__(
        self,
        center_x: float,
        center_y: float,
        axis: str = "horizontal",
        speed_multiplier: float = 1.0,
        variant_index: int = 0,
        sprite_path: Path | None = None,
    ):
        self.behavior = f"car_{axis}"
        self.speed = CAR_SPEED * speed_multiplier
        self.defeatable_with_powerup = False
        self.pull_radius = 0.0
        self.pull_strength = 0.0

        if axis == "vertical":
            self.dir_x, self.dir_y = 0.0, -1.0
        else:
            self.dir_x, self.dir_y = 1.0, 0.0

        if sprite_path is not None:
            resolved_path = sprite_path
        else:
            car_pool = [p for p in CAR_SPRITES if p.is_file()]
            resolved_path = car_pool[variant_index % len(car_pool)] if car_pool else None
        texture = load_custom_texture(resolved_path)
        if texture is not None:
            super().__init__(
                texture,
                scale=(CAR_WIDTH / texture.width, CAR_HEIGHT / texture.height),
                center_x=center_x,
                center_y=center_y,
            )
        else:
            fallback = arcade.SpriteSolidColor(
                CAR_WIDTH,
                CAR_HEIGHT,
                center_x=center_x,
                center_y=center_y,
                color=CAR_COLOR,
            )
            super().__init__(
                fallback.texture,
                center_x=center_x,
                center_y=center_y,
            )
            self.color = CAR_COLOR

        self.collision_radius = CAR_WIDTH * 0.44
        half_w = CAR_WIDTH * 0.42
        half_h = CAR_HEIGHT * 0.42
        self.hit_box = arcade.hitbox.RotatableHitBox(
            ((-half_w, -half_h), (half_w, -half_h), (half_w, half_h), (-half_w, half_h)),
            position=self.position,
            scale=(1.0, 1.0),
            angle=self.angle,
        )
        self.angle = math.degrees(math.atan2(self.dir_x, self.dir_y))
        self._rumble_phase = random.uniform(0.0, math.tau)
        self._base_scale = self.scale

    def get_pull_force(self, target: arcade.Sprite) -> tuple[float, float]:
        return 0.0, 0.0

    def _hits_wall(self, cx: float, cy: float, walls) -> bool:
        # Check nose + center of the car so long sedans reverse cleanly before clipping walls
        nose_dist = CAR_HEIGHT * 0.30
        if isinstance(walls, WallGrid):
            return walls.collides_circle(cx, cy, self.collision_radius) or walls.collides_circle(
                cx + self.dir_x * nose_dist, cy + self.dir_y * nose_dist, self.collision_radius * 0.85
            )
        old_pos = self.position
        self.position = (cx, cy)
        blocked = bool(arcade.check_for_collision_with_list(self, walls))
        self.position = old_pos
        return blocked

    def update_ai(
        self,
        dt: float,
        walls,
        player: arcade.Sprite | None = None,
    ) -> None:
        step = self.speed * dt
        new_x = self.center_x + self.dir_x * step
        new_y = self.center_y + self.dir_y * step
        if self._hits_wall(new_x, new_y, walls):
            self.dir_x = -self.dir_x
            self.dir_y = -self.dir_y
            self.angle = math.degrees(math.atan2(self.dir_x, self.dir_y))
            alt_x = self.center_x + self.dir_x * step
            alt_y = self.center_y + self.dir_y * step
            if not self._hits_wall(alt_x, alt_y, walls):
                self.position = (alt_x, alt_y)
        else:
            self.position = (new_x, new_y)

        # Subtle engine vibration shimmer
        self._rumble_phase += dt * 28.0
        bx, by = self._base_scale
        vib = 1.0 + math.sin(self._rumble_phase) * 0.012
        self.scale = (bx * vib, by)


def create_cat_target_sprite(
    center_x: float,
    center_y: float,
    sprite_path: Path | None = PLAYER_SPRITE,
    fallback_color: tuple[int, int, int] | arcade.types.Color = PLAYER_COLOR,
    speed_multiplier: float = 1.0,
) -> "CatTargetSprite":
    return CatTargetSprite(
        center_x=center_x,
        center_y=center_y,
        sprite_path=sprite_path,
        fallback_color=fallback_color,
        speed_multiplier=speed_multiplier,
    )


class CatTargetSprite(arcade.Sprite):
    """Fleeing cat target chased by the player dog in World 3 (The Sewers)."""

    def __init__(
        self,
        center_x: float,
        center_y: float,
        sprite_path: Path | None = PLAYER_SPRITE,
        fallback_color: tuple[int, int, int] | arcade.types.Color = PLAYER_COLOR,
        speed_multiplier: float = 1.0,
    ):
        self.speed = SEWER_CAT_SPEED * speed_multiplier
        self.dir_x, self.dir_y = random.choice(_CARDINAL_DIRS)
        self._idle_frames, self._walk_frames = get_player_animation_textures(sprite_path)
        self._anim_phase = random.uniform(0.0, 4.0)
        self._decision_timer = random.uniform(0.15, 0.5)
        self._pause_timer = 0.0
        self._was_fleeing = False

        texture = load_custom_texture(sprite_path)
        if texture is not None:
            super().__init__(
                texture,
                scale=(PLAYER_SIZE / texture.width, PLAYER_SIZE / texture.height),
                center_x=center_x,
                center_y=center_y,
            )
        else:
            fallback = arcade.SpriteSolidColor(
                PLAYER_SIZE,
                PLAYER_SIZE,
                center_x=center_x,
                center_y=center_y,
                color=fallback_color,
            )
            super().__init__(
                fallback.texture,
                center_x=center_x,
                center_y=center_y,
            )
            self.color = fallback_color

        self._base_scale = self.scale
        self.collision_radius = PLAYER_SIZE * 0.32
        self.hit_box = arcade.hitbox.RotatableHitBox(
            _circle_hitbox_points(self.collision_radius),
            position=self.position,
            scale=(1.0, 1.0),
            angle=self.angle,
        )
        self.angle = math.degrees(math.atan2(self.dir_x, self.dir_y)) + PLAYER_SPRITE_BASE_ANGLE

    def _hits_wall(self, cx: float, cy: float, walls) -> bool:
        if isinstance(walls, WallGrid):
            return walls.collides_circle(cx, cy, self.collision_radius)
        old_pos = self.position
        self.position = (cx, cy)
        blocked = bool(arcade.check_for_collision_with_list(self, walls))
        self.position = old_pos
        return blocked

    def _can_move(self, dx: float, dy: float, dist: float, walls) -> bool:
        return not self._hits_wall(self.center_x + dx * dist, self.center_y + dy * dist, walls)

    def _choose_direction(self, walls, player: arcade.Sprite | None, probe_dist: float) -> None:
        reverse = (-self.dir_x, -self.dir_y)
        open_dirs = [d for d in _CARDINAL_DIRS if self._can_move(d[0], d[1], probe_dist, walls)]
        if not open_dirs:
            self.dir_x, self.dir_y = reverse
            return

        if player is not None:
            to_px = player.center_x - self.center_x
            to_py = player.center_y - self.center_y
            dist = math.hypot(to_px, to_py)
            if 0 < dist <= SEWER_CAT_FLEE_RANGE:
                # Actively pick the open corridor pointing farthest away from the chasing dog
                best = min(open_dirs, key=lambda d: d[0] * to_px + d[1] * to_py)
                self.dir_x, self.dir_y = best
                return

        candidates = [d for d in open_dirs if d != reverse] or open_dirs
        self.dir_x, self.dir_y = random.choice(candidates)

    def update_ai(self, dt: float, walls, player: arcade.Sprite | None = None) -> None:
        dog_close = False
        if player is not None:
            dist = math.hypot(player.center_x - self.center_x, player.center_y - self.center_y)
            dog_close = dist <= SEWER_CAT_FLEE_RANGE

        if dog_close and not self._was_fleeing:
            self._decision_timer = 0.0
            self._pause_timer = 0.0
        self._was_fleeing = dog_close

        if not dog_close and self._pause_timer > 0.0:
            self._pause_timer = max(0.0, self._pause_timer - dt)
            # Idle tail wag while resting
            self._anim_phase += dt * 4.0
            if self._idle_frames:
                tex = self._idle_frames[int(self._anim_phase) % len(self._idle_frames)]
                if self.texture is not tex:
                    self.texture = tex
            return

        self._decision_timer -= dt
        cur_speed = self.speed if dog_close else self.speed * 0.55
        step = cur_speed * dt
        probe = max(step, 10.0)

        if self._decision_timer <= 0.0:
            self._decision_timer = 0.22 if dog_close else random.uniform(0.9, 1.8)
            if dog_close:
                self._choose_direction(walls, player, probe)
            elif random.random() < 0.25:
                self._pause_timer = random.uniform(0.6, 1.4)
                return

        old_x, old_y = self.center_x, self.center_y
        new_x = old_x + self.dir_x * step
        new_y = old_y + self.dir_y * step
        if self._hits_wall(new_x, new_y, walls):
            self._choose_direction(walls, player, probe)
            new_x = old_x + self.dir_x * step
            new_y = old_y + self.dir_y * step
            if not self._hits_wall(new_x, new_y, walls):
                self.position = (new_x, new_y)
        else:
            self.position = (new_x, new_y)

        target_angle = math.degrees(math.atan2(self.dir_x, self.dir_y)) + PLAYER_SPRITE_BASE_ANGLE
        angle_diff = (target_angle - self.angle + 180.0) % 360.0 - 180.0
        if abs(angle_diff) > 0.1:
            max_turn = PLAYER_TURN_SPEED * 1.2 * dt
            if abs(angle_diff) <= max_turn:
                self.angle = target_angle
            else:
                self.angle += math.copysign(max_turn, angle_diff)

        self._anim_phase += dt * (11.0 if dog_close else 6.5)
        if self._walk_frames:
            tex = self._walk_frames[int(self._anim_phase) % len(self._walk_frames)]
            if self.texture is not tex:
                self.texture = tex


def create_cockroach_sprite(center_x: float, center_y: float) -> "CockroachSprite":
    return CockroachSprite(center_x=center_x, center_y=center_y)


class CockroachSprite(arcade.Sprite):
    """Power-up cockroach that runs horizontally/vertically and turns away from the player at walls."""

    def __init__(self, center_x: float, center_y: float):
        self.speed = COCKROACH_SPEED
        self.dir_x, self.dir_y = 1.0, 0.0

        texture = load_custom_texture(COCKROACH_SPRITE)
        if texture is not None:
            super().__init__(
                texture,
                scale=(COCKROACH_WIDTH / texture.width, COCKROACH_HEIGHT / texture.height),
                center_x=center_x,
                center_y=center_y,
            )
        else:
            fallback = arcade.SpriteSolidColor(
                COCKROACH_WIDTH,
                COCKROACH_HEIGHT,
                center_x=center_x,
                center_y=center_y,
                color=COCKROACH_COLOR,
            )
            super().__init__(
                fallback.texture,
                center_x=center_x,
                center_y=center_y,
            )
            self.color = COCKROACH_COLOR

        self.collision_radius = max(COCKROACH_WIDTH, COCKROACH_HEIGHT) * 0.45
        self.hit_box = arcade.hitbox.RotatableHitBox(
            _circle_hitbox_points(self.collision_radius),
            position=self.position,
            scale=(1.0, 1.0),
            angle=self.angle,
        )
        self.angle = math.degrees(math.atan2(self.dir_x, self.dir_y)) + COCKROACH_SPRITE_BASE_ANGLE

    def _hits_wall(self, cx: float, cy: float, walls) -> bool:
        if isinstance(walls, WallGrid):
            return walls.collides_circle(cx, cy, self.collision_radius)
        old_pos = self.position
        self.position = (cx, cy)
        blocked = bool(arcade.check_for_collision_with_list(self, walls))
        self.position = old_pos
        return blocked

    def _can_move(self, dx: float, dy: float, dist: float, walls) -> bool:
        return not self._hits_wall(self.center_x + dx * dist, self.center_y + dy * dist, walls)

    def _choose_flee_direction(
        self,
        walls,
        player: arcade.Sprite | None,
        probe_dist: float,
    ) -> None:
        reverse = (-self.dir_x, -self.dir_y)
        open_dirs = [d for d in _CARDINAL_DIRS if self._can_move(d[0], d[1], probe_dist, walls)]
        if not open_dirs:
            self.dir_x, self.dir_y = reverse
            return

        # Prefer turning (perpendicular) over immediately bouncing straight back if possible
        candidates = [d for d in open_dirs if d != reverse] or open_dirs

        if player is not None:
            to_px = player.center_x - self.center_x
            to_py = player.center_y - self.center_y
            dist_to_player = math.hypot(to_px, to_py)
            if 0 < dist_to_player <= COCKROACH_FLEE_RANGE:
                # Pick the open direction pointing most away from the player
                best = min(candidates, key=lambda d: d[0] * to_px + d[1] * to_py)
                self.dir_x, self.dir_y = best
                return

        # When the player is far away, wander naturally around corners
        clockwise = (self.dir_y, -self.dir_x)
        counter_cw = (-self.dir_y, self.dir_x)
        if clockwise in candidates:
            self.dir_x, self.dir_y = clockwise
        elif counter_cw in candidates:
            self.dir_x, self.dir_y = counter_cw
        else:
            self.dir_x, self.dir_y = candidates[0]

    def update_ai(
        self,
        dt: float,
        walls,
        player: arcade.Sprite | None = None,
    ) -> None:
        step = self.speed * dt
        old_x, old_y = self.center_x, self.center_y
        new_x = old_x + self.dir_x * step
        new_y = old_y + self.dir_y * step

        if self._hits_wall(new_x, new_y, walls):
            self._choose_flee_direction(walls, player, max(step, 8.0))
            new_x = old_x + self.dir_x * step
            new_y = old_y + self.dir_y * step
            if not self._hits_wall(new_x, new_y, walls):
                self.position = (new_x, new_y)
        else:
            self.position = (new_x, new_y)

        target_angle = (
            math.degrees(math.atan2(self.dir_x, self.dir_y)) + COCKROACH_SPRITE_BASE_ANGLE
        )
        angle_diff = (target_angle - self.angle + 180.0) % 360.0 - 180.0
        if abs(angle_diff) > 0.1:
            max_turn = PLAYER_TURN_SPEED * 1.5 * dt
            if abs(angle_diff) <= max_turn:
                self.angle = target_angle
            else:
                self.angle += math.copysign(max_turn, angle_diff)


SOLID_TILES = frozenset({"#", "D", "T", "K", "F", "X", "O", "M", "N", "A", "Y", "Q"})


class WallGrid:
    """Fast O(1) tile-grid wall and solid-furniture collision lookup for AI entities."""

    def __init__(self, level_map: list[str], tile_size: int = TILE_SIZE):
        self.rows = len(level_map)
        self.cols = max((len(row) for row in level_map), default=0)
        self.tile_size = tile_size
        self.walls = {
            (row_idx, col_idx)
            for row_idx, row in enumerate(level_map)
            for col_idx, ch in enumerate(row)
            if ch in SOLID_TILES
        }

    def collides_circle(self, cx: float, cy: float, radius: float) -> bool:
        ts = self.tile_size
        min_col = int((cx - radius) // ts)
        max_col = int((cx + radius) // ts)
        # Convert world Y (bottom=0) to grid row (top=0)
        min_row = self.rows - 1 - int((cy + radius) // ts)
        max_row = self.rows - 1 - int((cy - radius) // ts)

        r2 = radius * radius
        for r in range(min_row, max_row + 1):
            if r < 0 or r >= self.rows:
                return True
            tile_bottom = (self.rows - 1 - r) * ts
            tile_top = tile_bottom + ts
            closest_y = tile_bottom if cy < tile_bottom else (tile_top if cy > tile_top else cy)
            dy = cy - closest_y
            dy2 = dy * dy
            for c in range(min_col, max_col + 1):
                if c < 0 or c >= self.cols:
                    return True
                if (r, c) not in self.walls:
                    continue
                tile_left = c * ts
                tile_right = tile_left + ts
                closest_x = tile_left if cx < tile_left else (tile_right if cx > tile_right else cx)
                dx = cx - closest_x
                if dx * dx + dy2 < r2:
                    return True
        return False


def create_entity_shadow(
    entity: arcade.Sprite,
    offset_x: float = ENTITY_SHADOW_OFFSET_X,
    offset_y: float = ENTITY_SHADOW_OFFSET_Y,
) -> arcade.Sprite:
    """Create a silhouette drop-shadow sprite matching an entity's texture, scale, and angle."""
    shadow = arcade.Sprite(
        entity.texture,
        scale=entity.scale,
        center_x=entity.center_x + offset_x,
        center_y=entity.center_y + offset_y,
        angle=entity.angle,
    )
    shadow.color = SHADOW_COLOR
    return shadow


def sync_entity_shadow(
    shadow: arcade.Sprite,
    entity: arcade.Sprite,
    height_ratio: float = 0.0,
) -> None:
    """Keep a silhouette shadow locked to its entity's ground position, scaling down while airborne."""
    new_x = entity.center_x + ENTITY_SHADOW_OFFSET_X
    new_y = entity.center_y + ENTITY_SHADOW_OFFSET_Y
    if shadow.center_x != new_x or shadow.center_y != new_y:
        shadow.position = (new_x, new_y)
    if shadow.angle != entity.angle:
        shadow.angle = entity.angle
    if isinstance(entity, (DogSprite, CatTargetSprite)) and shadow.texture is not entity.texture:
        shadow.texture = entity.texture

    if height_ratio > 0.0:
        shrink = max(0.65, 1.0 - 0.25 * height_ratio)
        base_sx, base_sy = entity.scale
        target_scale = (base_sx * shrink, base_sy * shrink)
        target_alpha = int(SHADOW_COLOR[3] * max(0.5, 1.0 - 0.35 * height_ratio))
    else:
        target_scale = entity.scale
        target_alpha = SHADOW_COLOR[3]

    if shadow.scale != target_scale:
        shadow.scale = target_scale
    if shadow.alpha != target_alpha:
        shadow.alpha = target_alpha


def build_wall_shadows(level_map: list[str]) -> arcade.SpriteList:
    """Build non-overlapping bottom-right drop shadows cast by walls onto adjacent floor tiles."""
    shadows = arcade.SpriteList()
    rows = len(level_map)
    s = WALL_SHADOW_SIZE
    if s <= 0:
        return shadows

    def is_wall(r: int, c: int) -> bool:
        return 0 <= r < rows and 0 <= c < len(level_map[r]) and level_map[r][c] == "#"

    for row_idx, row in enumerate(level_map):
        tile_top = (rows - row_idx) * TILE_SIZE
        for col_idx, cell in enumerate(row):
            if cell == "#":
                continue

            tile_left = col_idx * TILE_SIZE
            wall_above = is_wall(row_idx - 1, col_idx)
            wall_left = is_wall(row_idx, col_idx - 1)
            wall_top_left = is_wall(row_idx - 1, col_idx - 1)

            if wall_above:
                shadows.append(
                    arcade.SpriteSolidColor(
                        TILE_SIZE,
                        s,
                        center_x=tile_left + TILE_SIZE / 2,
                        center_y=tile_top - s / 2,
                        color=SHADOW_COLOR,
                    )
                )

            if wall_left:
                if wall_above:
                    h = TILE_SIZE - s
                    cy = tile_top - s - h / 2
                else:
                    h = TILE_SIZE
                    cy = tile_top - TILE_SIZE / 2
                if h > 0:
                    shadows.append(
                        arcade.SpriteSolidColor(
                            s,
                            h,
                            center_x=tile_left + s / 2,
                            center_y=cy,
                            color=SHADOW_COLOR,
                        )
                    )

            if wall_top_left and not wall_above and not wall_left:
                shadows.append(
                    arcade.SpriteSolidColor(
                        s,
                        s,
                        center_x=tile_left + s / 2,
                        center_y=tile_top - s / 2,
                        color=SHADOW_COLOR,
                    )
                )

    return shadows
