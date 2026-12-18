from PIL import Image, ImageDraw
import arcade
from config import (
    ASPHALT_COLOR,
    ASPHALT_SPRITE,
    BARREL_COLOR,
    BARREL_SPRITE,
    BED_COLOR,
    BED_SPRITE,
    BEEHIVE_COLOR,
    BEEHIVE_SPRITE,
    BENCH_COLOR,
    BENCH_SPRITE,
    BERRY_BUSH_COLOR,
    BERRY_BUSH_SPRITE,
    BOULDER_COLOR,
    BOULDER_SPRITE,
    BOX_COLOR,
    BOX_SPRITE,
    BRAMBLE_COLOR,
    BRAMBLE_SPRITE,
    BUILDING_WALL_COLOR,
    BUILDING_WALL_SPRITE,
    BUSH_COLOR,
    BUSH_SPRITE,
    CAR_COLOR,
    CAR_SPRITES,
    CHAIR_COLOR,
    CHAIR_SPRITE,
    COCKROACH_COLOR,
    COCKROACH_SPRITE,
    COUNTER_COLOR,
    COUNTER_SPRITE,
    CRYSTAL_COLOR,
    CRYSTAL_SPRITE,
    DOG_BROWN_SPRITE,
    DOG_COLOR,
    DOG_DARK_SPRITE,
    DOG_SPRITE,
    FALLEN_LOG_COLOR,
    FALLEN_LOG_SPRITE,
    FLOOR_SPRITE,
    FLOWER_PATCH_COLOR,
    FLOWER_PATCH_SPRITE,
    FOREST_TREE_COLOR,
    FOREST_TREE_SPRITE,
    GAME_BG_COLOR,
    GIANT_MUSHROOM_COLOR,
    GIANT_MUSHROOM_SPRITE,
    HORNET_SPRITE,
    HYDRANT_COLOR,
    HYDRANT_SPRITE,
    KITCHEN_FLOOR_COLOR,
    KITCHEN_FLOOR_SPRITE,
    LEMON_COLOR,
    LEMON_SPRITE,
    LEVELS_DIR,
    MENU_BG_COLOR,
    MOSS_PATCH_COLOR,
    MOSS_PATCH_SPRITE,
    NATURE_DANGER_COLOR,
    NATURE_GRASS_COLOR,
    NATURE_GRASS_SPRITE,
    OVEN_COLOR,
    OVEN_SPRITE,
    PARK_GRASS_COLOR,
    PARK_GRASS_SPRITE,
    PIXELATED_SPRITES,
    PLASTIC_COLOR,
    PLASTIC_SPRITE,
    PLAYER_COLOR,
    PLAYER_SPRITE,
    PUDDLE_COLOR,
    PUDDLE_SPRITE,
    QUICKSAND_COLOR,
    QUICKSAND_SPRITE,
    RIVER_WATER_COLOR,
    RIVER_WATER_SPRITE,
    RUG_COLOR,
    RUG_SPRITE,
    SEWER_FLOOR_COLOR,
    SEWER_FLOOR_SPRITE,
    SEWER_GATOR_SPRITE,
    SEWER_MONSTER_COLOR,
    SEWER_PIPE_COLOR,
    SEWER_PIPE_SPRITE,
    SEWER_WALL_COLOR,
    SEWER_WALL_SPRITE,
    SEWER_WATER_COLOR,
    SEWER_WATER_SPRITE,
    SEWER_WISP_SPRITE,
    SEWER_WORM_SPRITE,
    SIDEWALK_COLOR,
    SIDEWALK_SPRITE,
    SLIME_MONSTER_SPRITE,
    SNAKE_SPRITE,
    SOFA_COLOR,
    SOFA_SPRITE,
    SPORE_BLOCKER_SPRITE,
    TABLE_COLOR,
    TABLE_SPRITE,
    TOXIC_SLIME_COLOR,
    TOXIC_SLIME_SPRITE,
    TRASHCAN_COLOR,
    TRASHCAN_SPRITE,
    TREAT_COLOR,
    TREAT_SPRITE,
    TREE_STUMP_COLOR,
    TREE_STUMP_SPRITE,
    VIRTUAL_HEIGHT,
    VIRTUAL_WIDTH,
    WALL_COLOR,
    WALL_SPRITE,
    WHIRLPOOL_SPRITE,
    WILD_BOAR_SPRITE,
    WOLF_SPRITE,
)
from game import GameView, load_level_map
from sprites import clear_texture_cache, create_sprite, find_decor_blocks
from ui import (
    OutlinedText,
    create_virtual_camera,
    screen_to_virtual,
    update_virtual_camera,
)
from worlds import (
    get_level_path,
    get_world,
    get_world_dir,
    get_world_levels,
    get_world_slides_dir,
    get_worlds,
)

# Layout constants in 1920x1080 virtual coordinates
TOP_BAR_HEIGHT = 86
BOTTOM_BAR_HEIGHT = 136
CANVAS_PADDING = 28

MIN_COLS, MAX_COLS = 10, 44
MIN_ROWS, MAX_ROWS = 8, 32

HOUSE_PALETTE_ITEMS = [
    {"char": "#", "key": "1", "label": "Wall", "sprite": WALL_SPRITE, "color": WALL_COLOR, "badge": ""},
    {"char": ".", "key": "2", "label": "Eraser", "sprite": None, "color": (235, 130, 155), "badge": ""},
    {"char": "P", "key": "3", "label": "Player", "sprite": PLAYER_SPRITE, "color": PLAYER_COLOR, "badge": ""},
    {"char": "G", "key": "4", "label": "Treat", "sprite": TREAT_SPRITE, "color": TREAT_COLOR, "badge": ""},
    {"char": "H", "key": "5", "label": "Dog H", "sprite": DOG_SPRITE, "color": DOG_COLOR, "badge": "H"},
    {"char": "V", "key": "6", "label": "Dog V", "sprite": DOG_SPRITE, "color": DOG_COLOR, "badge": "V"},
    {"char": "E", "key": "7", "label": "Dog E", "sprite": DOG_SPRITE, "color": DOG_COLOR, "badge": "E"},
    {"char": "R", "key": "-", "label": "Dog R", "sprite": DOG_SPRITE, "color": DOG_COLOR, "badge": "R"},
    {"char": "S", "key": "8", "label": "Plastic", "sprite": PLASTIC_SPRITE, "color": PLASTIC_COLOR, "badge": ""},
    {"char": "B", "key": "9", "label": "Lemon", "sprite": LEMON_SPRITE, "color": LEMON_COLOR, "badge": ""},
    {"char": "C", "key": "0", "label": "Barata", "sprite": COCKROACH_SPRITE, "color": COCKROACH_COLOR, "badge": ""},
    {"char": "U", "key": "U", "label": "Rug", "sprite": RUG_SPRITE, "color": RUG_COLOR, "badge": ""},
    {"char": "D", "key": "I", "label": "Bed", "sprite": BED_SPRITE, "color": BED_COLOR, "badge": ""},
    {"char": "T", "key": "O", "label": "Table", "sprite": TABLE_SPRITE, "color": TABLE_COLOR, "badge": ""},
    {"char": "K", "key": "K", "label": "Chair", "sprite": CHAIR_SPRITE, "color": CHAIR_COLOR, "badge": ""},
    {"char": "F", "key": "F", "label": "Sofa", "sprite": SOFA_SPRITE, "color": SOFA_COLOR, "badge": ""},
    {"char": "X", "key": "X", "label": "Box", "sprite": BOX_SPRITE, "color": BOX_COLOR, "badge": ""},
    {"char": "O", "key": "J", "label": "Oven", "sprite": OVEN_SPRITE, "color": OVEN_COLOR, "badge": ""},
    {"char": "M", "key": "M", "label": "Counter", "sprite": COUNTER_SPRITE, "color": COUNTER_COLOR, "badge": ""},
    {"char": "L", "key": "L", "label": "Tile", "sprite": KITCHEN_FLOOR_SPRITE, "color": KITCHEN_FLOOR_COLOR, "badge": ""},
]

CITY_PALETTE_ITEMS = [
    {"char": "#", "key": "1", "label": "Bldg", "sprite": BUILDING_WALL_SPRITE, "color": BUILDING_WALL_COLOR, "badge": ""},
    {"char": ".", "key": "2", "label": "Eraser", "sprite": None, "color": (235, 130, 155), "badge": ""},
    {"char": "P", "key": "3", "label": "Player", "sprite": PLAYER_SPRITE, "color": PLAYER_COLOR, "badge": ""},
    {"char": "G", "key": "4", "label": "Treat", "sprite": TREAT_SPRITE, "color": TREAT_COLOR, "badge": ""},
    {"char": "H", "key": "5", "label": "Dog H", "sprite": DOG_BROWN_SPRITE, "color": DOG_COLOR, "badge": "H"},
    {"char": "V", "key": "6", "label": "Dog V", "sprite": DOG_SPRITE, "color": DOG_COLOR, "badge": "V"},
    {"char": "E", "key": "7", "label": "Dog E", "sprite": DOG_DARK_SPRITE, "color": DOG_COLOR, "badge": "E"},
    {"char": "R", "key": "-", "label": "Dog R", "sprite": DOG_BROWN_SPRITE, "color": DOG_COLOR, "badge": "R"},
    {"char": "Z", "key": "F", "label": "Car H", "sprite": CAR_SPRITES[0], "color": CAR_COLOR, "badge": "H"},
    {"char": "W", "key": "I", "label": "Car V", "sprite": CAR_SPRITES[2], "color": CAR_COLOR, "badge": "V"},
    {"char": "J", "key": "J", "label": "Puddle", "sprite": PUDDLE_SPRITE, "color": PUDDLE_COLOR, "badge": ""},
    {"char": "S", "key": "8", "label": "Plastic", "sprite": PLASTIC_SPRITE, "color": PLASTIC_COLOR, "badge": ""},
    {"char": "B", "key": "9", "label": "Lemon", "sprite": LEMON_SPRITE, "color": LEMON_COLOR, "badge": ""},
    {"char": "C", "key": "0", "label": "Barata", "sprite": COCKROACH_SPRITE, "color": COCKROACH_COLOR, "badge": ""},
    {"char": "L", "key": "L", "label": "Road", "sprite": ASPHALT_SPRITE, "color": ASPHALT_COLOR, "badge": ""},
    {"char": "U", "key": "U", "label": "Grass", "sprite": PARK_GRASS_SPRITE, "color": PARK_GRASS_COLOR, "badge": ""},
    {"char": "N", "key": "O", "label": "Bench", "sprite": BENCH_SPRITE, "color": BENCH_COLOR, "badge": ""},
    {"char": "A", "key": "K", "label": "Trash", "sprite": TRASHCAN_SPRITE, "color": TRASHCAN_COLOR, "badge": ""},
    {"char": "Y", "key": "Y", "label": "Bush", "sprite": BUSH_SPRITE, "color": BUSH_COLOR, "badge": ""},
    {"char": "Q", "key": "Q", "label": "Hydrant", "sprite": HYDRANT_SPRITE, "color": HYDRANT_COLOR, "badge": ""},
    {"char": "X", "key": "X", "label": "Box", "sprite": BOX_SPRITE, "color": BOX_COLOR, "badge": ""},
]

SEWER_PALETTE_ITEMS = [
    {"char": "#", "key": "1", "label": "Brick", "sprite": SEWER_WALL_SPRITE, "color": SEWER_WALL_COLOR, "badge": ""},
    {"char": ".", "key": "2", "label": "Eraser", "sprite": None, "color": (235, 130, 155), "badge": ""},
    {"char": "P", "key": "3", "label": "Dog", "sprite": DOG_SPRITE, "color": DOG_COLOR, "badge": ""},
    {"char": "G", "key": "4", "label": "Cat", "sprite": PLAYER_SPRITE, "color": PLAYER_COLOR, "badge": ""},
    {"char": "H", "key": "5", "label": "Slime H", "sprite": SLIME_MONSTER_SPRITE, "color": TOXIC_SLIME_COLOR, "badge": "H"},
    {"char": "V", "key": "6", "label": "Slime V", "sprite": SLIME_MONSTER_SPRITE, "color": TOXIC_SLIME_COLOR, "badge": "V"},
    {"char": "E", "key": "7", "label": "Gator", "sprite": SEWER_GATOR_SPRITE, "color": MOSS_PATCH_COLOR, "badge": "E"},
    {"char": "R", "key": "-", "label": "Wisp", "sprite": SEWER_WISP_SPRITE, "color": SEWER_MONSTER_COLOR, "badge": "R"},
    {"char": "Z", "key": "F", "label": "Wyrm H", "sprite": SEWER_WORM_SPRITE, "color": SEWER_MONSTER_COLOR, "badge": "H"},
    {"char": "W", "key": "I", "label": "Wyrm V", "sprite": SEWER_WORM_SPRITE, "color": SEWER_MONSTER_COLOR, "badge": "V"},
    {"char": "J", "key": "J", "label": "Acid", "sprite": TOXIC_SLIME_SPRITE, "color": TOXIC_SLIME_COLOR, "badge": ""},
    {"char": "S", "key": "8", "label": "Vortex", "sprite": WHIRLPOOL_SPRITE, "color": PLASTIC_COLOR, "badge": ""},
    {"char": "B", "key": "9", "label": "Spore", "sprite": SPORE_BLOCKER_SPRITE, "color": LEMON_COLOR, "badge": ""},
    {"char": "C", "key": "0", "label": "Barata", "sprite": COCKROACH_SPRITE, "color": COCKROACH_COLOR, "badge": ""},
    {"char": "L", "key": "L", "label": "Stream", "sprite": SEWER_WATER_SPRITE, "color": SEWER_WATER_COLOR, "badge": ""},
    {"char": "U", "key": "U", "label": "Moss", "sprite": MOSS_PATCH_SPRITE, "color": MOSS_PATCH_COLOR, "badge": ""},
    {"char": "N", "key": "O", "label": "Pipe", "sprite": SEWER_PIPE_SPRITE, "color": SEWER_PIPE_COLOR, "badge": ""},
    {"char": "A", "key": "K", "label": "Barrel", "sprite": BARREL_SPRITE, "color": BARREL_COLOR, "badge": ""},
    {"char": "Y", "key": "Y", "label": "Shroom", "sprite": GIANT_MUSHROOM_SPRITE, "color": GIANT_MUSHROOM_COLOR, "badge": ""},
    {"char": "Q", "key": "Q", "label": "Crystal", "sprite": CRYSTAL_SPRITE, "color": CRYSTAL_COLOR, "badge": ""},
    {"char": "X", "key": "X", "label": "Box", "sprite": BOX_SPRITE, "color": BOX_COLOR, "badge": ""},
]

NATURE_PALETTE_ITEMS = [
    {"char": "#", "key": "1", "label": "Tree", "sprite": FOREST_TREE_SPRITE, "color": FOREST_TREE_COLOR, "badge": ""},
    {"char": ".", "key": "2", "label": "Eraser", "sprite": None, "color": (235, 130, 155), "badge": ""},
    {"char": "P", "key": "3", "label": "Player", "sprite": PLAYER_SPRITE, "color": PLAYER_COLOR, "badge": ""},
    {"char": "G", "key": "4", "label": "Treat", "sprite": TREAT_SPRITE, "color": TREAT_COLOR, "badge": ""},
    {"char": "H", "key": "5", "label": "Snake H", "sprite": SNAKE_SPRITE, "color": NATURE_DANGER_COLOR, "badge": "H"},
    {"char": "V", "key": "6", "label": "Snake V", "sprite": SNAKE_SPRITE, "color": NATURE_DANGER_COLOR, "badge": "V"},
    {"char": "E", "key": "7", "label": "Wolf", "sprite": WOLF_SPRITE, "color": NATURE_DANGER_COLOR, "badge": "E"},
    {"char": "R", "key": "-", "label": "Hornet", "sprite": HORNET_SPRITE, "color": BEEHIVE_COLOR, "badge": "R"},
    {"char": "Z", "key": "F", "label": "Boar H", "sprite": WILD_BOAR_SPRITE, "color": FALLEN_LOG_COLOR, "badge": "H"},
    {"char": "W", "key": "I", "label": "Boar V", "sprite": WILD_BOAR_SPRITE, "color": FALLEN_LOG_COLOR, "badge": "V"},
    {"char": "J", "key": "J", "label": "Bramble", "sprite": BRAMBLE_SPRITE, "color": BRAMBLE_COLOR, "badge": ""},
    {"char": "S", "key": "8", "label": "Sand", "sprite": QUICKSAND_SPRITE, "color": QUICKSAND_COLOR, "badge": ""},
    {"char": "B", "key": "9", "label": "Hive", "sprite": BEEHIVE_SPRITE, "color": BEEHIVE_COLOR, "badge": ""},
    {"char": "C", "key": "0", "label": "Barata", "sprite": COCKROACH_SPRITE, "color": COCKROACH_COLOR, "badge": ""},
    {"char": "L", "key": "L", "label": "Stream", "sprite": RIVER_WATER_SPRITE, "color": RIVER_WATER_COLOR, "badge": ""},
    {"char": "U", "key": "U", "label": "Flowers", "sprite": FLOWER_PATCH_SPRITE, "color": FLOWER_PATCH_COLOR, "badge": ""},
    {"char": "N", "key": "O", "label": "Log", "sprite": FALLEN_LOG_SPRITE, "color": FALLEN_LOG_COLOR, "badge": ""},
    {"char": "A", "key": "K", "label": "Stump", "sprite": TREE_STUMP_SPRITE, "color": TREE_STUMP_COLOR, "badge": ""},
    {"char": "Y", "key": "Y", "label": "Berry", "sprite": BERRY_BUSH_SPRITE, "color": BERRY_BUSH_COLOR, "badge": ""},
    {"char": "Q", "key": "Q", "label": "Boulder", "sprite": BOULDER_SPRITE, "color": BOULDER_COLOR, "badge": ""},
    {"char": "X", "key": "X", "label": "Box", "sprite": BOX_SPRITE, "color": BOX_COLOR, "badge": ""},
]

PALETTE_ITEMS = HOUSE_PALETTE_ITEMS
PALETTE_BY_CHAR = {
    item["char"]: item
    for item in (HOUSE_PALETTE_ITEMS + CITY_PALETTE_ITEMS + SEWER_PALETTE_ITEMS + NATURE_PALETTE_ITEMS)
}
DECOR_CHARS = frozenset({"U", "D", "T", "K", "F", "X", "O", "M", "N", "A", "Y", "Q"})

BAR_BG = (24, 30, 38)
BTN_BG = (48, 60, 74)
BTN_HOVER_BG = (68, 84, 104)
BTN_ACCENT_BG = (42, 118, 72)
BTN_PLAY_BG = (165, 115, 28)
CARD_BG = (38, 48, 60)
CARD_SELECTED_BG = (68, 86, 108)

_ERASER_TEXTURE: arcade.Texture | None = None


def _get_eraser_texture() -> arcade.Texture:
    """Create a crisp pixel-art pink/white eraser icon texture."""
    global _ERASER_TEXTURE
    if _ERASER_TEXTURE is None:
        img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # Pink eraser body + white sleeve + dark outline
        d.rectangle((4, 8, 27, 23), fill=(240, 120, 150, 255), outline=(20, 20, 24, 255), width=2)
        d.rectangle((16, 8, 27, 23), fill=(235, 240, 248, 255), outline=(20, 20, 24, 255), width=2)
        d.line((16, 9, 16, 22), fill=(60, 70, 85, 255), width=2)
        _ERASER_TEXTURE = arcade.Texture(img)
    return _ERASER_TEXTURE


def _rect_contains(rect: tuple[float, float, float, float], x: float, y: float) -> bool:
    left, bottom, w, h = rect
    return left <= x <= left + w and bottom <= y <= bottom + h


def _make_blank_grid(cols: int = 26, rows: int = 18) -> list[list[str]]:
    grid = []
    for r in range(rows):
        if r == 0 or r == rows - 1:
            grid.append(["#"] * cols)
        else:
            grid.append(["#"] + ["."] * (cols - 2) + ["#"])
    grid[1][1] = "P"
    grid[rows - 2][cols - 2] = "G"
    return grid


class LevelEditorView(arcade.View):
    def __init__(self, level_number: int | None = None, world_number: int = 1):
        super().__init__()
        self.gui_camera = create_virtual_camera(self.window)
        clear_texture_cache()

        self.world_number = world_number
        levels = get_world_levels(self.world_number)
        if level_number is not None and get_level_path(self.world_number, level_number).is_file():
            self.level_number = level_number
        elif levels:
            self.level_number = levels[0]
        else:
            self.level_number = 1

        self.grid: list[list[str]] = []
        self.undo_stack: list[list[list[str]]] = []
        self.dirty = False

        self.selected_char = "#"
        self.painting_char: str | None = None
        self.hover_cell: tuple[int, int] | None = None
        self.hover_mouse: tuple[float, float] = (-1.0, -1.0)

        self.status_message = ""
        self.status_timer = 0.0
        self.status_color = arcade.color.LIGHT_GREEN

        # Computed grid transform on the 1920x1080 virtual canvas
        self.tile_px = 32.0
        self.grid_left = 0.0
        self.grid_bottom = 0.0
        self.grid_width = 0.0
        self.grid_height = 0.0

        # Per-cell sprite tracking for instant O(1) painting
        self.floor_sprites = arcade.SpriteList()
        self.decor_sprites = arcade.SpriteList()
        self.tile_sprites = arcade.SpriteList()
        self.cell_floor_map: dict[tuple[int, int], arcade.Sprite] = {}
        self.cell_item_map: dict[tuple[int, int], arcade.Sprite] = {}
        self.cell_badge_map: dict[tuple[int, int], OutlinedText] = {}
        self.grid_line_points: list[tuple[float, float]] = []

        # Hover preview ghost sprite
        self.preview_list = arcade.SpriteList()
        self.preview_sprite: arcade.Sprite | None = None
        self._preview_char: str | None = None

        # Bottom palette sprites & hit rects
        self.active_palette: list[dict] = HOUSE_PALETTE_ITEMS
        self.palette_rects: list[tuple[float, float, float, float]] = []
        self.palette_sprites = arcade.SpriteList()
        self.palette_labels: list[OutlinedText] = []
        self.palette_keys: list[OutlinedText] = []

        # Top toolbar clickable buttons: (action, rect, label_text, bg_color)
        self.buttons: list[tuple[str, tuple[float, float, float, float], OutlinedText, tuple]] = []

        self.header_text = OutlinedText(
            "",
            30,
            VIRTUAL_HEIGHT - 56,
            arcade.color.WHITE,
            font_size=28,
        )
        self.size_text = OutlinedText(
            "",
            585,
            VIRTUAL_HEIGHT - 56,
            arcade.color.LIGHT_GRAY,
            font_size=20,
        )
        self.coord_text = OutlinedText(
            "",
            1225,
            VIRTUAL_HEIGHT - 56,
            arcade.color.GOLD,
            font_size=18,
        )
        self.status_text = OutlinedText(
            "",
            VIRTUAL_WIDTH / 2,
            BOTTOM_BAR_HEIGHT + 12,
            arcade.color.LIGHT_GREEN,
            font_size=24,
            anchor_x="center",
        )
        self.help_text = OutlinedText(
            "Mouse or Arrows/WASD + Space: place  |  Right-click / [2] Eraser / Backspace: erase  |  1-0: tool  |  [ / ]: level  |  Z: undo  |  S: save  |  Enter: playtest",
            VIRTUAL_WIDTH / 2,
            12,
            arcade.color.LIGHT_GRAY,
            font_size=15,
            border_width=1,
            anchor_x="center",
        )

        self._build_toolbar()
        self._build_palette()
        self._load_level(self.level_number)

    def _build_toolbar(self):
        y = VIRTUAL_HEIGHT - 68
        h = 48
        specs = [
            ("prev_world", 250, 44, "W<", BTN_BG),
            ("next_world", 298, 44, "W>", BTN_BG),
            ("new_world", 346, 50, "+W", BTN_BG),
            ("prev_level", 408, 44, "<", BTN_BG),
            ("next_level", 456, 44, ">", BTN_BG),
            ("new_level", 504, 66, "+New", BTN_BG),
            ("w_dec", 720, 48, "W-", BTN_BG),
            ("w_inc", 772, 48, "W+", BTN_BG),
            ("h_dec", 824, 48, "H-", BTN_BG),
            ("h_inc", 876, 48, "H+", BTN_BG),
            ("undo", 948, 96, "Undo", BTN_BG),
            ("clear", 1052, 102, "Clear", BTN_BG),
            ("save", 1410, 130, "Save", BTN_ACCENT_BG),
            ("playtest", 1554, 175, "Playtest", BTN_PLAY_BG),
            ("menu", 1743, 145, "Menu", BTN_BG),
        ]
        self.buttons.clear()
        for action, left, width, label, bg in specs:
            rect = (left, y, width, h)
            txt = OutlinedText(
                label,
                left + width / 2,
                y + 13,
                arcade.color.WHITE,
                font_size=19,
                anchor_x="center",
            )
            self.buttons.append((action, rect, txt, bg))

    def _world_theme(self) -> str:
        return get_world(self.world_number).get("theme", "house")

    def _palette_info(self, ch: str) -> dict | None:
        for item in self.active_palette:
            if item["char"] == ch:
                return item
        return PALETTE_BY_CHAR.get(ch)

    def _build_palette(self):
        theme = self._world_theme()
        if theme == "sewer":
            self.active_palette = SEWER_PALETTE_ITEMS
        elif theme == "nature":
            self.active_palette = NATURE_PALETTE_ITEMS
        elif theme == "city":
            self.active_palette = CITY_PALETTE_ITEMS
        else:
            self.active_palette = HOUSE_PALETTE_ITEMS
        count = len(self.active_palette)
        slot_w = 84 if count > 20 else 88
        slot_h = 88
        gap = 5
        total_w = count * slot_w + (count - 1) * gap
        start_x = (VIRTUAL_WIDTH - total_w) / 2
        bottom = 38

        self.palette_rects.clear()
        self.palette_sprites = arcade.SpriteList()
        self.palette_labels.clear()
        self.palette_keys.clear()

        eraser_tex = _get_eraser_texture()

        for i, item in enumerate(self.active_palette):
            left = start_x + i * (slot_w + gap)
            self.palette_rects.append((left, bottom, slot_w, slot_h))

            icon_size = 34
            icon_x = left + slot_w / 2
            icon_y = bottom + slot_h * 0.56
            if item["char"] == ".":
                icon = arcade.Sprite(
                    eraser_tex,
                    scale=icon_size / eraser_tex.width,
                    center_x=icon_x,
                    center_y=icon_y,
                )
            elif item["char"] in ("C", "D"):
                icon = create_sprite(item["sprite"], 18, 36, icon_x, icon_y, item["color"])
            elif item["char"] in ("T", "F", "N"):
                icon = create_sprite(item["sprite"], 44, 22, icon_x, icon_y, item["color"])
            elif item["char"] in ("Z", "W"):
                icon = create_sprite(item["sprite"], 22, 38, icon_x, icon_y, item["color"])
                if item["char"] == "Z":
                    icon.angle = 90.0
            elif item["char"] in ("H", "V", "E", "R"):
                icon = create_sprite(item["sprite"], 27, 36, icon_x, icon_y, item["color"])
            else:
                icon = create_sprite(
                    item["sprite"],
                    icon_size,
                    icon_size,
                    icon_x,
                    icon_y,
                    item["color"],
                    fallback_angle=45 if item["char"] == "G" else 0,
                )
            self.palette_sprites.append(icon)

            self.palette_keys.append(
                OutlinedText(
                    f"[{item['key']}]",
                    left + 5,
                    bottom + slot_h - 18,
                    arcade.color.GOLD,
                    font_size=11,
                    border_width=1,
                )
            )
            self.palette_labels.append(
                OutlinedText(
                    item["label"],
                    left + slot_w / 2,
                    bottom + 10,
                    arcade.color.WHITE,
                    font_size=12,
                    border_width=1,
                    anchor_x="center",
                )
            )

    def _set_status(self, message: str, color=arcade.color.LIGHT_GREEN, duration: float = 2.6):
        self.status_message = message
        self.status_color = color
        self.status_timer = duration
        self.status_text.text = message
        self.status_text.color = color

    def _cell_center(self, r: int, c: int) -> tuple[float, float]:
        rows = len(self.grid)
        ts = self.tile_px
        cx = self.grid_left + c * ts + ts / 2
        cy = self.grid_bottom + (rows - 1 - r) * ts + ts / 2
        return cx, cy

    def _make_cell_sprite(self, ch: str, cx: float, cy: float) -> arcade.Sprite | None:
        info = self._palette_info(ch)
        if info is None or ch == "." or ch in DECOR_CHARS:
            return None
        ts = self.tile_px
        if ch == "C":
            return create_sprite(info["sprite"], ts * 0.40, ts * 0.80, cx, cy, info["color"])
        if ch in ("Z", "W"):
            sp = create_sprite(info["sprite"], ts * 0.65, ts * 1.15, cx, cy, info["color"])
            if ch == "Z":
                sp.angle = 90.0
            return sp
        if ch in ("H", "V", "E", "R"):
            return create_sprite(info["sprite"], ts * 0.68, ts * 0.90, cx, cy, info["color"])
        if ch == "G":
            return create_sprite(
                info["sprite"], ts * 0.85, ts * 0.85, cx, cy, info["color"], fallback_angle=45
            )
        return create_sprite(info["sprite"], ts, ts, cx, cy, info["color"])

    def _rebuild_decor_sprites(self) -> None:
        """Render merged multi-tile decor on the editor canvas."""
        self.decor_sprites = arcade.SpriteList()
        rows = len(self.grid)
        ts = self.tile_px
        rug_blocks, furniture_blocks = find_decor_blocks(self.grid)
        theme = self._world_theme()
        if theme == "sewer":
            patch_sprite, patch_color = MOSS_PATCH_SPRITE, MOSS_PATCH_COLOR
        elif theme == "nature":
            patch_sprite, patch_color = FLOWER_PATCH_SPRITE, FLOWER_PATCH_COLOR
        elif theme == "city":
            patch_sprite, patch_color = PARK_GRASS_SPRITE, PARK_GRASS_COLOR
        else:
            patch_sprite, patch_color = RUG_SPRITE, RUG_COLOR

        for r, c, wt, ht in rug_blocks:
            cx = self.grid_left + (c + wt / 2.0) * ts
            cy = self.grid_bottom + (rows - r - ht / 2.0) * ts
            self.decor_sprites.append(
                create_sprite(patch_sprite, wt * ts, ht * ts, cx, cy, patch_color)
            )

        def _grid_ch(rr: int, cc: int) -> str:
            if 0 <= rr < rows and 0 <= cc < len(self.grid[rr]):
                return self.grid[rr][cc]
            return ""

        if theme == "sewer":
            n_spec = (SEWER_PIPE_SPRITE, SEWER_PIPE_COLOR)
            a_spec = (BARREL_SPRITE, BARREL_COLOR)
            y_spec = (GIANT_MUSHROOM_SPRITE, GIANT_MUSHROOM_COLOR)
            q_spec = (CRYSTAL_SPRITE, CRYSTAL_COLOR)
        elif theme == "nature":
            n_spec = (FALLEN_LOG_SPRITE, FALLEN_LOG_COLOR)
            a_spec = (TREE_STUMP_SPRITE, TREE_STUMP_COLOR)
            y_spec = (BERRY_BUSH_SPRITE, BERRY_BUSH_COLOR)
            q_spec = (BOULDER_SPRITE, BOULDER_COLOR)
        else:
            n_spec = (BENCH_SPRITE, BENCH_COLOR)
            a_spec = (TRASHCAN_SPRITE, TRASHCAN_COLOR)
            y_spec = (BUSH_SPRITE, BUSH_COLOR)
            q_spec = (HYDRANT_SPRITE, HYDRANT_COLOR)

        spec = {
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
        for ch, r, c, wt, ht in furniture_blocks:
            path, color = spec[ch]
            cx = self.grid_left + (c + wt / 2.0) * ts
            cy = self.grid_bottom + (rows - r - ht / 2.0) * ts
            if ch == "D" and (wt, ht) == (2, 1):
                sp = create_sprite(path, ts, ts * 2, cx, cy, color)
                sp.angle = -90.0
            elif ch in ("T", "F", "N") and (wt, ht) == (1, 2):
                sp = create_sprite(path, ts * 2, ts, cx, cy, color)
                sp.angle = 90.0
            else:
                sp = create_sprite(path, wt * ts, ht * ts, cx, cy, color)
            if ch == "K":
                if _grid_ch(r + 1, c) == "T":
                    sp.angle = 0.0
                elif _grid_ch(r - 1, c) == "T":
                    sp.angle = 180.0
                elif _grid_ch(r, c + 1) == "T":
                    sp.angle = -90.0
                elif _grid_ch(r, c - 1) == "T":
                    sp.angle = 90.0
            self.decor_sprites.append(sp)

    def _sync_cell_visual(self, r: int, c: int) -> None:
        """Update only cell (r, c)'s floor, item sprite, and badge in O(1)."""
        key = (r, c)
        ch = self.grid[r][c]
        cx, cy = self._cell_center(r, c)
        ts = self.tile_px

        # Ensure floor tile is shown beneath non-wall cells (and removed under walls)
        existing_floor = self.cell_floor_map.get(key)
        if ch == "#":
            if existing_floor is not None:
                existing_floor.remove_from_sprite_lists()
                del self.cell_floor_map[key]
        else:
            if existing_floor is None:
                theme = self._world_theme()
                if theme == "sewer":
                    fl_sprite, fl_color = SEWER_FLOOR_SPRITE, SEWER_FLOOR_COLOR
                elif theme == "nature":
                    fl_sprite, fl_color = NATURE_GRASS_SPRITE, NATURE_GRASS_COLOR
                elif theme == "city":
                    fl_sprite, fl_color = SIDEWALK_SPRITE, SIDEWALK_COLOR
                else:
                    fl_sprite, fl_color = FLOOR_SPRITE, GAME_BG_COLOR
                fl = create_sprite(fl_sprite, ts, ts, cx, cy, fl_color)
                self.floor_sprites.append(fl)
                self.cell_floor_map[key] = fl

        # Replace item sprite
        old_item = self.cell_item_map.pop(key, None)
        if old_item is not None:
            old_item.remove_from_sprite_lists()

        new_item = self._make_cell_sprite(ch, cx, cy)
        if new_item is not None:
            self.tile_sprites.append(new_item)
            self.cell_item_map[key] = new_item

        # Replace badge text (H / V / E)
        self.cell_badge_map.pop(key, None)
        info = self._palette_info(ch)
        if info and info["badge"]:
            self.cell_badge_map[key] = OutlinedText(
                info["badge"],
                cx,
                cy - ts * 0.16,
                arcade.color.GOLD,
                font_size=max(11, int(ts * 0.36)),
                border_width=1,
                anchor_x="center",
            )

    def _load_level(self, level_number: int):
        path = get_level_path(self.world_number, level_number)
        self.level_number = level_number
        self.undo_stack.clear()
        self.dirty = False

        if path.is_file():
            raw_lines = load_level_map(path)
            cols = max((len(r) for r in raw_lines), default=26)
            self.grid = [list(r.ljust(cols, ".")) for r in raw_lines]
        else:
            self.grid = _make_blank_grid()
            self.dirty = True

        self._rebuild_grid_sprites()
        self._refresh_header()
        # Default keyboard/grid cursor to an interior cell so keyboard editing works immediately
        if len(self.grid) > 2 and len(self.grid[0]) > 2:
            self.hover_cell = (1, 1)
            self._sync_hover_preview()

    def _refresh_header(self):
        star = " *" if self.dirty else ""
        self.header_text.text = f"W{self.world_number} - L{self.level_number}{star}"
        rows = len(self.grid)
        cols = len(self.grid[0]) if rows else 0
        self.size_text.text = f"{cols} x {rows}"

    def _rebuild_grid_sprites(self):
        rows = len(self.grid)
        cols = len(self.grid[0]) if rows else 1

        avail_w = VIRTUAL_WIDTH - CANVAS_PADDING * 2
        avail_h = VIRTUAL_HEIGHT - TOP_BAR_HEIGHT - BOTTOM_BAR_HEIGHT - CANVAS_PADDING * 2
        self.tile_px = min(avail_w / cols, avail_h / rows, 56.0)
        self.grid_width = cols * self.tile_px
        self.grid_height = rows * self.tile_px
        self.grid_left = (VIRTUAL_WIDTH - self.grid_width) / 2
        self.grid_bottom = (
            BOTTOM_BAR_HEIGHT + (VIRTUAL_HEIGHT - TOP_BAR_HEIGHT - BOTTOM_BAR_HEIGHT - self.grid_height) / 2
        )

        self.floor_sprites = arcade.SpriteList()
        self.tile_sprites = arcade.SpriteList()
        self.cell_floor_map.clear()
        self.cell_item_map.clear()
        self.cell_badge_map.clear()
        self._preview_char = None  # force ghost preview rescale

        ts = self.tile_px
        self.grid_line_points = []
        for c in range(cols + 1):
            gx = self.grid_left + c * ts
            self.grid_line_points.append((gx, self.grid_bottom))
            self.grid_line_points.append((gx, self.grid_bottom + self.grid_height))
        for r in range(rows + 1):
            gy = self.grid_bottom + r * ts
            self.grid_line_points.append((self.grid_left, gy))
            self.grid_line_points.append((self.grid_left + self.grid_width, gy))

        for r in range(rows):
            for c in range(cols):
                self._sync_cell_visual(r, c)
        self._rebuild_decor_sprites()

    def _sync_hover_preview(self):
        if self.hover_cell is None:
            if self.preview_sprite is not None:
                self.preview_sprite.visible = False
            self.coord_text.text = ""
            return

        hr, hc = self.hover_cell
        self.coord_text.text = f"Cell ({hc}, {hr})"
        cx, cy = self._cell_center(hr, hc)

        if self._preview_char != self.selected_char or self.preview_sprite is None:
            self.preview_list = arcade.SpriteList()
            self._preview_char = self.selected_char
            if self.selected_char == ".":
                tex = _get_eraser_texture()
                sp = arcade.Sprite(
                    tex,
                    scale=(self.tile_px * 0.72) / tex.width,
                    center_x=cx,
                    center_y=cy,
                )
            elif self.selected_char in DECOR_CHARS:
                info = self._palette_info(self.selected_char)
                ts = self.tile_px
                if self.selected_char == "D":
                    sp = create_sprite(info["sprite"], ts * 0.5, ts, cx, cy, info["color"])
                elif self.selected_char in ("T", "F", "N"):
                    sp = create_sprite(info["sprite"], ts, ts * 0.5, cx, cy, info["color"])
                else:
                    sp = create_sprite(info["sprite"], ts, ts, cx, cy, info["color"])
            else:
                sp = self._make_cell_sprite(self.selected_char, cx, cy)
            if sp is not None:
                sp.alpha = 155
                self.preview_list.append(sp)
            self.preview_sprite = sp

        if self.preview_sprite is not None:
            self.preview_sprite.visible = True
            self.preview_sprite.position = (cx, cy)

    def _push_undo(self):
        snapshot = [row[:] for row in self.grid]
        self.undo_stack.append(snapshot)
        if len(self.undo_stack) > 50:
            self.undo_stack.pop(0)

    def _undo(self):
        if not self.undo_stack:
            self._set_status("Nothing to undo", arcade.color.LIGHT_GRAY, 1.5)
            return
        self.grid = self.undo_stack.pop()
        self.dirty = True
        self._rebuild_grid_sprites()
        self._refresh_header()
        self._sync_hover_preview()

    def _cell_at(self, vx: float, vy: float) -> tuple[int, int] | None:
        if not (
            self.grid_left <= vx < self.grid_left + self.grid_width
            and self.grid_bottom <= vy < self.grid_bottom + self.grid_height
        ):
            return None
        rows = len(self.grid)
        cols = len(self.grid[0])
        c = int((vx - self.grid_left) // self.tile_px)
        r = rows - 1 - int((vy - self.grid_bottom) // self.tile_px)
        if 0 <= r < rows and 0 <= c < cols:
            return r, c
        return None

    def _paint_cell(self, r: int, c: int, ch: str) -> None:
        rows = len(self.grid)
        cols = len(self.grid[0])
        # Keep outer boundary walls sealed so player/dogs never escape the map
        if r == 0 or r == rows - 1 or c == 0 or c == cols - 1:
            if ch != "#":
                self._set_status("Outer border must stay walls (#)", arcade.color.LIGHT_YELLOW, 1.5)
                return

        prev_ch = self.grid[r][c]
        if prev_ch == ch:
            return

        # Enforce a single Player start ('P')
        if ch == "P":
            for rr in range(rows):
                for cc in range(cols):
                    if self.grid[rr][cc] == "P":
                        self.grid[rr][cc] = "."
                        self._sync_cell_visual(rr, cc)

        # Stamp full multi-tile footprint on empty interior floor when placing multi-tile decor
        footprint = {"U": (2, 2), "D": (1, 2), "T": (2, 1), "F": (2, 1), "N": (2, 1)}.get(ch)
        painted = [(r, c)]
        if footprint is not None and prev_ch == ".":
            fw, fh = footprint
            extra = [
                (r + dr, c + dc)
                for dr in range(fh)
                for dc in range(fw)
                if not (dr == 0 and dc == 0)
            ]
            if all(
                0 < rr < rows - 1 and 0 < cc < cols - 1 and self.grid[rr][cc] == "."
                for rr, cc in extra
            ):
                painted.extend(extra)

        for rr, cc in painted:
            self.grid[rr][cc] = ch
            self._sync_cell_visual(rr, cc)
        if prev_ch in DECOR_CHARS or ch in DECOR_CHARS:
            self._rebuild_decor_sprites()
        self.dirty = True
        self._refresh_header()

    def _resize_grid(self, d_cols: int, d_rows: int) -> None:
        old_rows = len(self.grid)
        old_cols = len(self.grid[0])
        new_cols = max(MIN_COLS, min(MAX_COLS, old_cols + d_cols))
        new_rows = max(MIN_ROWS, min(MAX_ROWS, old_rows + d_rows))
        if new_cols == old_cols and new_rows == old_rows:
            return

        self._push_undo()
        new_grid = [["." for _ in range(new_cols)] for _ in range(new_rows)]
        for r in range(min(old_rows - 1, new_rows - 1)):
            for c in range(min(old_cols - 1, new_cols - 1)):
                new_grid[r][c] = self.grid[r][c]

        for c in range(new_cols):
            new_grid[0][c] = "#"
            new_grid[new_rows - 1][c] = "#"
        for r in range(new_rows):
            new_grid[r][0] = "#"
            new_grid[r][new_cols - 1] = "#"

        if not any("P" in row for row in new_grid):
            new_grid[1][1] = "P"

        self.grid = new_grid
        self.dirty = True
        self._rebuild_grid_sprites()
        self._refresh_header()
        # Default keyboard/grid cursor to an interior cell so keyboard editing works immediately
        if len(self.grid) > 2 and len(self.grid[0]) > 2:
            self.hover_cell = (1, 1)
            self._sync_hover_preview()

    def _save_level(self) -> bool:
        has_player = any("P" in row for row in self.grid)
        has_treat = any("G" in row for row in self.grid)
        if not has_player:
            self._set_status("Place a Player (P) before saving!", arcade.color.SALMON, 3.0)
            return False
        if not has_treat:
            goal_label = "Cat" if self._world_theme() == "sewer" else "Treat"
            self._set_status(
                f"Place at least one {goal_label} (G) before saving!", arcade.color.SALMON, 3.0
            )
            return False

        world_dir = get_world_dir(self.world_number)
        world_dir.mkdir(parents=True, exist_ok=True)
        get_world_slides_dir(self.world_number).mkdir(parents=True, exist_ok=True)
        path = get_level_path(self.world_number, self.level_number)
        content = "\n".join("".join(row) for row in self.grid) + "\n"
        path.write_text(content, encoding="utf-8")
        self.dirty = False
        self._refresh_header()
        self._set_status(
            f"Saved {world_dir.name}/{self.level_number}.txt!", arcade.color.LIGHT_GREEN
        )
        return True

    def _switch_world(self, delta: int) -> None:
        world_ids = [w["id"] for w in get_worlds()]
        if self.world_number not in world_ids:
            world_ids.append(self.world_number)
            world_ids.sort()
        idx = world_ids.index(self.world_number)
        self.world_number = world_ids[(idx + delta) % len(world_ids)]
        self._build_palette()
        levels = get_world_levels(self.world_number)
        first_level = levels[0] if levels else 1
        self._load_level(first_level)
        self._set_status(
            f"Switched to World {self.world_number} (Level {first_level})",
            arcade.color.LIGHT_GRAY,
            1.8,
        )

    def _create_new_world(self) -> None:
        world_ids = [w["id"] for w in get_worlds()]
        next_world = (max(world_ids) + 1) if world_ids else 1
        self.world_number = next_world
        self.level_number = 1
        self.undo_stack.clear()
        self.grid = _make_blank_grid()
        self.dirty = True
        self._rebuild_grid_sprites()
        self._refresh_header()
        if len(self.grid) > 2 and len(self.grid[0]) > 2:
            self.hover_cell = (1, 1)
            self._sync_hover_preview()
        self._set_status(
            f"Created World {next_world} - Level 1 (unsaved)", arcade.color.GOLD, 2.5
        )

    def _switch_level(self, delta: int) -> None:
        levels = get_world_levels(self.world_number)
        if self.level_number not in levels:
            levels.append(self.level_number)
            levels.sort()
        idx = levels.index(self.level_number)
        target = levels[(idx + delta) % len(levels)]
        self._load_level(target)
        self._set_status(
            f"Loaded World {self.world_number} - Level {target}", arcade.color.LIGHT_GRAY, 1.5
        )

    def _create_new_level(self) -> None:
        levels = get_world_levels(self.world_number)
        next_num = (max(levels) + 1) if levels else 1
        self.level_number = next_num
        self.undo_stack.clear()
        self.grid = _make_blank_grid()
        self.dirty = True
        self._rebuild_grid_sprites()
        self._refresh_header()
        # Default keyboard/grid cursor to an interior cell so keyboard editing works immediately
        if len(self.grid) > 2 and len(self.grid[0]) > 2:
            self.hover_cell = (1, 1)
            self._sync_hover_preview()
        self._set_status(
            f"Created World {self.world_number} - Level {next_num} (unsaved)",
            arcade.color.GOLD,
            2.5,
        )

    def _clear_interior(self) -> None:
        self._push_undo()
        rows = len(self.grid)
        cols = len(self.grid[0])
        self.grid = _make_blank_grid(cols, rows)
        self.dirty = True
        self._rebuild_grid_sprites()
        self._refresh_header()
        # Default keyboard/grid cursor to an interior cell so keyboard editing works immediately
        if len(self.grid) > 2 and len(self.grid[0]) > 2:
            self.hover_cell = (1, 1)
            self._sync_hover_preview()
        self._set_status("Cleared map interior", arcade.color.LIGHT_GRAY, 1.8)

    def _playtest(self) -> None:
        if not self._save_level():
            return
        game_view = GameView(
            return_to_editor=(self.world_number, self.level_number),
            world_number=self.world_number,
        )
        game_view.setup(self.level_number, world_number=self.world_number)
        self.window.show_view(game_view)

    def _go_to_menu(self) -> None:
        from menu import MenuView

        self.window.show_view(MenuView())

    def _trigger_button(self, action: str) -> None:
        if action == "prev_world":
            self._switch_world(-1)
        elif action == "next_world":
            self._switch_world(1)
        elif action == "new_world":
            self._create_new_world()
        elif action == "prev_level":
            self._switch_level(-1)
        elif action == "next_level":
            self._switch_level(1)
        elif action == "new_level":
            self._create_new_level()
        elif action == "w_dec":
            self._resize_grid(-2, 0)
        elif action == "w_inc":
            self._resize_grid(2, 0)
        elif action == "h_dec":
            self._resize_grid(0, -2)
        elif action == "h_inc":
            self._resize_grid(0, 2)
        elif action == "undo":
            self._undo()
        elif action == "clear":
            self._clear_interior()
        elif action == "save":
            self._save_level()
        elif action == "playtest":
            self._playtest()
        elif action == "menu":
            self._go_to_menu()

    def on_show_view(self):
        self.window.background_color = MENU_BG_COLOR
        self.window.set_mouse_visible(True)
        update_virtual_camera(self.gui_camera, self.window)

    def on_resize(self, width: int, height: int):
        update_virtual_camera(self.gui_camera, self.window)

    def on_update(self, delta_time: float):
        if self.status_timer > 0.0:
            self.status_timer = max(0.0, self.status_timer - delta_time)

        # Keep hover & drag painting live in WSLg fullscreen even when XWayland stalls motion events
        from gamepad import gamepad

        if self.window.fullscreen and gamepad.wsl_cursor is not None:
            vx, vy = screen_to_virtual(self.gui_camera, self.window, 0.0, 0.0)
            if (vx, vy) != self.hover_mouse:
                self.hover_mouse = (vx, vy)
                cell = self._cell_at(vx, vy)
                self.hover_cell = cell
                self._sync_hover_preview()
                if cell is not None and self.painting_char is not None:
                    self._paint_cell(cell[0], cell[1], self.painting_char)

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float):
        vx, vy = screen_to_virtual(self.gui_camera, self.window, x, y)
        self.hover_mouse = (vx, vy)
        self.hover_cell = self._cell_at(vx, vy)
        self._sync_hover_preview()

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int):
        vx, vy = screen_to_virtual(self.gui_camera, self.window, x, y)
        self.hover_mouse = (vx, vy)
        self.hover_cell = self._cell_at(vx, vy)
        self._sync_hover_preview()

        if button == arcade.MOUSE_BUTTON_LEFT:
            for action, rect, _, _ in self.buttons:
                if _rect_contains(rect, vx, vy):
                    self._trigger_button(action)
                    return

            for item, rect in zip(self.active_palette, self.palette_rects):
                if _rect_contains(rect, vx, vy):
                    self.selected_char = item["char"]
                    self._sync_hover_preview()
                    return

            if self.hover_cell is not None:
                self._push_undo()
                self.painting_char = self.selected_char
                self._paint_cell(self.hover_cell[0], self.hover_cell[1], self.painting_char)

        elif button == arcade.MOUSE_BUTTON_RIGHT:
            if self.hover_cell is not None:
                self._push_undo()
                self.painting_char = "."
                self._paint_cell(self.hover_cell[0], self.hover_cell[1], ".")

    def on_mouse_drag(self, x: float, y: float, dx: float, dy: float, buttons: int, modifiers: int):
        vx, vy = screen_to_virtual(self.gui_camera, self.window, x, y)
        self.hover_mouse = (vx, vy)
        cell = self._cell_at(vx, vy)
        self.hover_cell = cell
        self._sync_hover_preview()
        if cell is not None and self.painting_char is not None:
            self._paint_cell(cell[0], cell[1], self.painting_char)

    def on_mouse_release(self, x: float, y: float, button: int, modifiers: int):
        self.painting_char = None

    def on_key_press(self, key: int, modifiers: int):
        if key == arcade.key.ESCAPE:
            self._go_to_menu()
            return

        # Tool selection via active palette hotkeys
        key_name_map = {
            "1": arcade.key.KEY_1,
            "2": arcade.key.KEY_2,
            "3": arcade.key.KEY_3,
            "4": arcade.key.KEY_4,
            "5": arcade.key.KEY_5,
            "6": arcade.key.KEY_6,
            "7": arcade.key.KEY_7,
            "8": arcade.key.KEY_8,
            "9": arcade.key.KEY_9,
            "0": arcade.key.KEY_0,
            "-": arcade.key.MINUS,
            "U": arcade.key.U,
            "I": arcade.key.I,
            "O": arcade.key.O,
            "K": arcade.key.K,
            "F": arcade.key.F,
            "X": arcade.key.X,
            "J": arcade.key.J,
            "M": arcade.key.M,
            "L": arcade.key.L,
            "Y": arcade.key.Y,
            "Q": arcade.key.Q,
        }
        key_to_char = {
            key_name_map[item["key"]]: item["char"]
            for item in self.active_palette
            if item["key"] in key_name_map
        }
        if key in key_to_char:
            self.selected_char = key_to_char[key]
            self._sync_hover_preview()
            return
        if key in (arcade.key.BACKSPACE, arcade.key.DELETE):
            if self.hover_cell is not None:
                self._push_undo()
                self._paint_cell(self.hover_cell[0], self.hover_cell[1], ".")
            else:
                self.selected_char = "."
                self._sync_hover_preview()
            return
        if key == arcade.key.SPACE and self.hover_cell is not None:
            self._push_undo()
            self._paint_cell(self.hover_cell[0], self.hover_cell[1], self.selected_char)
            return

        # Move grid cursor with Arrow keys or WASD
        move_map = {
            arcade.key.UP: (-1, 0),
            arcade.key.W: (-1, 0),
            arcade.key.DOWN: (1, 0),
            arcade.key.LEFT: (0, -1),
            arcade.key.A: (0, -1),
            arcade.key.RIGHT: (0, 1),
            arcade.key.D: (0, 1),
        }
        if key in move_map:
            dr, dc = move_map[key]
            rows = len(self.grid)
            cols = len(self.grid[0])
            r, c = self.hover_cell if self.hover_cell is not None else (1, 1)
            self.hover_cell = (max(0, min(rows - 1, r + dr)), max(0, min(cols - 1, c + dc)))
            self._sync_hover_preview()
            return

        if key == arcade.key.S:
            self._save_level()
        elif key == arcade.key.Z:
            self._undo()
        elif key == arcade.key.N:
            self._create_new_level()
        elif key == arcade.key.BRACKETLEFT:
            self._switch_level(-1)
        elif key == arcade.key.BRACKETRIGHT:
            self._switch_level(1)
        elif key in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.T):
            self._playtest()

    def on_draw(self):
        vp = self.gui_camera.viewport.lbwh_int
        fb_w, fb_h = self.window.get_framebuffer_size()
        if vp != (0, 0, fb_w, fb_h):
            self.clear(arcade.color.BLACK)
        self.clear(MENU_BG_COLOR, viewport=vp)

        mx, my = self.hover_mouse

        with self.gui_camera.activate():
            # Top & bottom bars
            arcade.draw_lbwh_rectangle_filled(
                0, VIRTUAL_HEIGHT - TOP_BAR_HEIGHT, VIRTUAL_WIDTH, TOP_BAR_HEIGHT, BAR_BG
            )
            arcade.draw_lbwh_rectangle_filled(0, 0, VIRTUAL_WIDTH, BOTTOM_BAR_HEIGHT, BAR_BG)

            # Dark backing behind the map grid
            arcade.draw_lbwh_rectangle_filled(
                self.grid_left, self.grid_bottom, self.grid_width, self.grid_height, (16, 20, 26)
            )

            # Map grid sprites
            self.floor_sprites.draw(pixelated=PIXELATED_SPRITES)
            self.decor_sprites.draw(pixelated=PIXELATED_SPRITES)
            self.tile_sprites.draw(pixelated=PIXELATED_SPRITES)
            for badge in self.cell_badge_map.values():
                badge.draw()

            # Clearly visible grid lines + crisp outer frame
            if self.grid_line_points:
                arcade.draw_lines(self.grid_line_points, (255, 255, 255, 110), 1.5)
            arcade.draw_lbwh_rectangle_outline(
                self.grid_left,
                self.grid_bottom,
                self.grid_width,
                self.grid_height,
                (220, 230, 245, 200),
                border_width=2,
            )

            # Hover ghost preview + bright cell highlight
            if self.hover_cell is not None:
                rows = len(self.grid)
                ts = self.tile_px
                hr, hc = self.hover_cell
                hx = self.grid_left + hc * ts
                hy = self.grid_bottom + (rows - 1 - hr) * ts
                if self.preview_sprite is not None and self.preview_sprite.visible:
                    self.preview_list.draw(pixelated=PIXELATED_SPRITES)
                highlight = (240, 120, 150) if self.selected_char == "." else arcade.color.GOLD
                arcade.draw_lbwh_rectangle_outline(hx, hy, ts, ts, highlight, border_width=3)

            # Top toolbar
            self.header_text.draw()
            self.size_text.draw()
            if self.coord_text.text:
                self.coord_text.draw()
            for _, rect, txt, bg in self.buttons:
                fill = BTN_HOVER_BG if _rect_contains(rect, mx, my) and bg == BTN_BG else bg
                arcade.draw_lbwh_rectangle_filled(*rect, fill)
                arcade.draw_lbwh_rectangle_outline(*rect, arcade.color.BLACK, border_width=2)
                txt.draw()

            # Bottom palette
            for item, rect in zip(self.active_palette, self.palette_rects):
                selected = item["char"] == self.selected_char
                fill = CARD_SELECTED_BG if selected else CARD_BG
                border = arcade.color.GOLD if selected else (90, 104, 120)
                bw = 4 if selected else 2
                arcade.draw_lbwh_rectangle_filled(*rect, fill)
                arcade.draw_lbwh_rectangle_outline(*rect, border, border_width=bw)

            self.palette_sprites.draw(pixelated=PIXELATED_SPRITES)
            for key_txt, lbl_txt in zip(self.palette_keys, self.palette_labels):
                key_txt.draw()
                lbl_txt.draw()

            if self.status_timer > 0.0:
                self.status_text.draw()
            self.help_text.draw()

            # Draw virtual cursor indicator so mouse alignment is immediately visible
            if 0 <= mx <= VIRTUAL_WIDTH and 0 <= my <= VIRTUAL_HEIGHT:
                arcade.draw_circle_outline(mx, my, 8, arcade.color.CYAN, border_width=2, num_segments=16)
