from pathlib import Path
import arcade

# World & Gameplay
TILE_SIZE = 64
PLAYER_SIZE = 64
PLAYER_HITBOX_SCALE = 0.60  # hitbox diameter as a fraction of PLAYER_SIZE (smaller = smoother doorways)
TREAT_SIZE = 16
DOG_WIDTH = 48
DOG_HEIGHT = 64
CAMERA_ZOOM = 2.0  # 2x pixel-art zoom (each 64x64 sprite renders as 128x128 at 1080p)
PLAYER_SPEED = 320.0  # max speed (pixels per second)
PLAYER_ACCELERATION = 3200.0  # acceleration (pixels per second^2)
PLAYER_FRICTION = 1800.0  # deceleration when no keys held (pixels per second^2)
PLAYER_TURN_SPEED = 720.0  # rotation speed (degrees per second)
PLAYER_JUMP_SPEED = 420.0  # upward jump impulse (virtual height units/sec)
PLAYER_JUMP_GRAVITY = 1500.0  # gravity pulling player back down (units/sec^2)
PLAYER_JUMP_COOLDOWN = 0.20  # seconds after landing before next jump
PLAYER_JUMP_CLEAR_HEIGHT = 12.0  # height above which player clears over dogs/plastics/lemons
PLAYER_JUMP_SCALE_BOOST = 0.45  # max visual scale increase at jump peak
FURNITURE_ELEVATION_RATIO = 0.50  # visual elevation/scale ratio when perched on chairs, beds, or tables
PLAYER_MAX_LIVES = 7  # total lives shared across all levels
PLAYER_HURT_INVINCIBLE_DURATION = 2.0  # seconds of invincibility after losing a life
PLAYER_HURT_FLASH_DURATION = 0.45  # seconds of red screen flash after losing a life
LEVEL_TRANSITION_CLOSE_DURATION = 0.55  # seconds for iris wipe to close on level clear
LEVEL_TRANSITION_HOLD_DURATION = 0.15  # brief dark beat while next level loads
LEVEL_TRANSITION_OPEN_DURATION = 0.55  # seconds for iris wipe to open on the next level
SLIDE_DISPLAY_DURATION = 4.0  # seconds each intro slide stays on screen (0 = manual only)
SLIDE_FADE_DURATION = 0.45  # seconds for fade-in / fade-out between intro slides
HEART_SIZE = 36  # HUD heart icon size in virtual 1080p pixels
HEART_SPACING = 44  # horizontal center-to-center spacing between hearts
TREAT_BAR_ICON_SIZE = 34  # HUD treat icon size next to the treat bar
TREAT_BAR_WIDTH = 256  # HUD treat progress bar width (aligns with the 7-heart bar)
TREAT_BAR_HEIGHT = 26  # HUD treat progress bar height
DOG_SPEED = 170.0  # base dog speed on Level 2 (pixels per second)
DOG_SPEED_STEP_PER_LEVEL = 0.10  # +10% dog speed per level after Level 2
DOG_CHASE_RANGE = 320.0  # distance at which roaming dogs turn toward the player
DOG_CHASE_STEP_PER_LEVEL = 0.12  # +12% chase range per level after Level 2
DOG_RANDOM_RUN_MIN = 1.2  # min seconds a random dog runs before stopping to turn
DOG_RANDOM_RUN_MAX = 2.6  # max seconds a random dog runs before stopping to turn
DOG_RANDOM_PAUSE = 1.0  # seconds a random dog stops to spin/turn
DOG_RANDOM_TURN_MIN = 300.0  # min spin angle (degrees) during pause (~360 deg +/- 60)
DOG_RANDOM_TURN_MAX = 420.0  # max spin angle (degrees) during pause (~360 deg +/- 60)
PLASTIC_SIZE = 64
PLASTIC_RADIUS = 220.0  # plastic pull aura radius (world pixels)
PLASTIC_STRENGTH = 2400.0  # max pull acceleration (pixels per second^2)
PLASTIC_AIR_FACTOR = 0.30  # reduced pull while the player is airborne/jumping
LEMON_SIZE = 64
PUDDLE_SIZE = 60
CAR_WIDTH = 52
CAR_HEIGHT = 90
CAR_SPEED = 275.0  # city street car speed (pixels per second)
CAR_SPEED_STEP_PER_LEVEL = 0.08  # +8% car speed per city level
SEWER_CAT_SPEED = 180.0  # fleeing cat speed in World 3 (catchable by the 320px/s player dog)
SEWER_CAT_FLEE_RANGE = 260.0  # distance at which sewer cats actively flee from the dog
WATER_CURRENT_SPEED = 165.0  # upward pull speed of nature river streams (world pixels/sec)
WATER_CURRENT_AIR_FACTOR = 0.25  # reduced stream pull while the player is airborne/jumping
COCKROACH_WIDTH = 16
COCKROACH_HEIGHT = 32
COCKROACH_SPEED = 200.0  # cockroach run speed (pixels per second)
COCKROACH_FLEE_RANGE = 280.0  # only flee from the player when within this distance (world pixels)
COCKROACH_DURATION = 10.0  # power-up duration (seconds)
COCKROACH_SPEED_MULT = 1.45  # player speed/accel multiplier while active
MAX_DELTA_TIME = 0.05
FPS_UPDATE_INTERVAL = 0.25
CONTROLLER_DEADZONE = 0.20

# Virtual 1080p canvas (automatically scaled to fit any monitor/window resolution)
VIRTUAL_WIDTH = 1920
VIRTUAL_HEIGHT = 1080

# Window (fallback size when Fullscreen is turned off)
FULLSCREEN = True
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "O Rei do Petisquinho"
ANTIALIASING = False
VSYNC = True
SHOW_FPS = True
DEV_MODE = False
DEV_UNDEFEATABLE = False

# Paths
LEVELS_DIR = Path(__file__).parent / "levels"
SETTINGS_FILE = Path(__file__).parent / "settings.json"
SPRITES_DIR = Path(__file__).parent / "assets" / "sprites"
SLIDES_DIR = Path(__file__).parent / "assets" / "slides"

# Custom Sprites (drop PNG/JPG/WEBP images into assets/sprites/ or change paths here)
PIXELATED_SPRITES = True
PLAYER_SPRITE = SPRITES_DIR / "player.png"
# Base orientation of player.png in degrees (0 = faces up, -90 = right, 180 = down, 90 = left)
PLAYER_SPRITE_BASE_ANGLE = 0.0
WALL_SPRITE = SPRITES_DIR / "wall.png"
TREAT_SPRITE = SPRITES_DIR / "treat.png"
TREAT_BAR_ICON_SPRITE = SPRITES_DIR / "treat_1.png"
TREAT_SPRITES = [
    SPRITES_DIR / "treat_1.png",
    SPRITES_DIR / "treat_2.png",
    SPRITES_DIR / "treat_3.png",
    SPRITES_DIR / "treat_4.png",
    SPRITES_DIR / "treat_5.png",
]
FLOOR_SPRITE = SPRITES_DIR / "floor.png"
KITCHEN_FLOOR_SPRITE = SPRITES_DIR / "floor_kitchen.png"
SIDEWALK_SPRITE = SPRITES_DIR / "sidewalk.png"
ASPHALT_SPRITE = SPRITES_DIR / "asphalt.png"
BUILDING_WALL_SPRITE = SPRITES_DIR / "building_wall.png"
PARK_GRASS_SPRITE = SPRITES_DIR / "park_grass.png"
DOG_SPRITE = SPRITES_DIR / "dog.png"
DOG_BROWN_SPRITE = SPRITES_DIR / "dog_brown.png"
DOG_DARK_SPRITE = SPRITES_DIR / "dog_dark.png"
DOG_SPRITE_BASE_ANGLE = 0.0
CAR_SPRITES = [
    SPRITES_DIR / "car_red.png",
    SPRITES_DIR / "car_blue.png",
    SPRITES_DIR / "car_taxi.png",
]
PLASTIC_SPRITE = SPRITES_DIR / "plastic.png"
LEMON_SPRITE = SPRITES_DIR / "lemon.png"
PUDDLE_SPRITE = SPRITES_DIR / "puddle.png"
COCKROACH_SPRITE = SPRITES_DIR / "cockroach.png"
COCKROACH_SPRITE_BASE_ANGLE = 0.0
HEART_FULL_SPRITE = SPRITES_DIR / "heart.png"
HEART_EMPTY_SPRITE = SPRITES_DIR / "heart_empty.png"
RUG_SPRITE = SPRITES_DIR / "rug.png"
BED_SPRITE = SPRITES_DIR / "bed.png"
TABLE_SPRITE = SPRITES_DIR / "table.png"
CHAIR_SPRITE = SPRITES_DIR / "chair.png"
SOFA_SPRITE = SPRITES_DIR / "sofa.png"
BOX_SPRITE = SPRITES_DIR / "box.png"
OVEN_SPRITE = SPRITES_DIR / "oven.png"
COUNTER_SPRITE = SPRITES_DIR / "counter.png"
BENCH_SPRITE = SPRITES_DIR / "bench.png"
TRASHCAN_SPRITE = SPRITES_DIR / "trashcan.png"
BUSH_SPRITE = SPRITES_DIR / "bush.png"
HYDRANT_SPRITE = SPRITES_DIR / "hydrant.png"
SEWER_FLOOR_SPRITE = SPRITES_DIR / "sewer_floor.png"
SEWER_WATER_SPRITE = SPRITES_DIR / "sewer_water.png"
SEWER_WALL_SPRITE = SPRITES_DIR / "sewer_wall.png"
MOSS_PATCH_SPRITE = SPRITES_DIR / "moss_patch.png"
SEWER_PIPE_SPRITE = SPRITES_DIR / "sewer_pipe.png"
BARREL_SPRITE = SPRITES_DIR / "barrel.png"
GIANT_MUSHROOM_SPRITE = SPRITES_DIR / "giant_mushroom.png"
CRYSTAL_SPRITE = SPRITES_DIR / "crystal.png"
TOXIC_SLIME_SPRITE = SPRITES_DIR / "toxic_slime.png"
SLIME_MONSTER_SPRITE = SPRITES_DIR / "slime_monster.png"
SEWER_GATOR_SPRITE = SPRITES_DIR / "sewer_gator.png"
SEWER_WISP_SPRITE = SPRITES_DIR / "sewer_wisp.png"
SEWER_WORM_SPRITE = SPRITES_DIR / "sewer_worm.png"
WHIRLPOOL_SPRITE = SPRITES_DIR / "whirlpool.png"
SPORE_BLOCKER_SPRITE = SPRITES_DIR / "spore_blocker.png"
NATURE_GRASS_SPRITE = SPRITES_DIR / "nature_grass.png"
RIVER_WATER_SPRITE = SPRITES_DIR / "river_water.png"
FOREST_TREE_SPRITE = SPRITES_DIR / "forest_tree.png"
FLOWER_PATCH_SPRITE = SPRITES_DIR / "flower_patch.png"
FALLEN_LOG_SPRITE = SPRITES_DIR / "fallen_log.png"
TREE_STUMP_SPRITE = SPRITES_DIR / "tree_stump.png"
BERRY_BUSH_SPRITE = SPRITES_DIR / "berry_bush.png"
BOULDER_SPRITE = SPRITES_DIR / "boulder.png"
BRAMBLE_SPRITE = SPRITES_DIR / "bramble.png"
SNAKE_SPRITE = SPRITES_DIR / "snake.png"
WOLF_SPRITE = SPRITES_DIR / "wolf.png"
HORNET_SPRITE = SPRITES_DIR / "hornet.png"
WILD_BOAR_SPRITE = SPRITES_DIR / "wild_boar.png"
QUICKSAND_SPRITE = SPRITES_DIR / "quicksand.png"
BEEHIVE_SPRITE = SPRITES_DIR / "beehive.png"
MENU_BG_IMAGE = SPRITES_DIR / "menu.png"
MENU_BG_DIM_ALPHA = 90  # subtle dark overlay (0-255) over menu_bg image for text readability

# Colors & UI
MENU_BG_COLOR = arcade.color.DARK_SLATE_GRAY
GAME_BG_COLOR = arcade.color.CHARCOAL
WALL_COLOR = arcade.color.SLATE_GRAY
PLAYER_COLOR = arcade.color.CORNFLOWER_BLUE
TREAT_COLOR = arcade.color.GOLD
DOG_COLOR = arcade.color.CRIMSON
PLASTIC_COLOR = arcade.color.MEDIUM_VIOLET_RED
PLASTIC_AURA_COLOR = (210, 70, 220)
LEMON_COLOR = arcade.color.YELLOW_GREEN
COCKROACH_COLOR = (139, 90, 43)
RUG_COLOR = (162, 54, 62)
BED_COLOR = (76, 146, 178)
TABLE_COLOR = (176, 114, 62)
CHAIR_COLOR = (182, 78, 68)
SOFA_COLOR = (92, 140, 102)
BOX_COLOR = (192, 142, 88)
OVEN_COLOR = (188, 194, 202)
COUNTER_COLOR = (218, 212, 200)
KITCHEN_FLOOR_COLOR = (224, 232, 236)
SIDEWALK_COLOR = (192, 188, 178)
ASPHALT_COLOR = (66, 70, 78)
BUILDING_WALL_COLOR = (78, 86, 98)
PARK_GRASS_COLOR = (78, 152, 68)
BENCH_COLOR = (168, 108, 56)
TRASHCAN_COLOR = (62, 108, 88)
BUSH_COLOR = (68, 148, 64)
HYDRANT_COLOR = (212, 44, 42)
PUDDLE_COLOR = (92, 174, 224)
CAR_COLOR = (208, 48, 52)
SEWER_FLOOR_COLOR = (102, 110, 108)
SEWER_WATER_COLOR = (28, 92, 84)
SEWER_WALL_COLOR = (56, 66, 70)
MOSS_PATCH_COLOR = (52, 128, 78)
SEWER_PIPE_COLOR = (96, 110, 114)
BARREL_COLOR = (128, 82, 44)
GIANT_MUSHROOM_COLOR = (166, 78, 224)
CRYSTAL_COLOR = (68, 224, 208)
TOXIC_SLIME_COLOR = (82, 218, 76)
SEWER_MONSTER_COLOR = (128, 62, 174)
NATURE_GRASS_COLOR = (104, 158, 86)
RIVER_WATER_COLOR = (36, 132, 184)
FOREST_TREE_COLOR = (34, 80, 38)
FLOWER_PATCH_COLOR = (116, 178, 86)
FALLEN_LOG_COLOR = (122, 78, 44)
TREE_STUMP_COLOR = (168, 124, 74)
BERRY_BUSH_COLOR = (54, 136, 54)
BOULDER_COLOR = (134, 140, 146)
BRAMBLE_COLOR = (96, 62, 42)
NATURE_DANGER_COLOR = (68, 156, 74)
QUICKSAND_COLOR = (194, 154, 82)
BEEHIVE_COLOR = (244, 184, 46)
POWERUP_GLOW_COLOR = (255, 225, 50)
SHADOW_COLOR = (0, 0, 0, 100)
WALL_SHADOW_SIZE = 10  # thickness of wall drop shadows in world pixels
ENTITY_SHADOW_OFFSET_X = 6
ENTITY_SHADOW_OFFSET_Y = -6
TEXT_BORDER_WIDTH = 2
TEXT_BORDER_COLOR = arcade.color.BLACK
UI_FONT_NAME = "Kenney Mini Square"
TITLE_FONT_NAME = "Kenney Pixel Square"

# Playable Worlds (each world lives in levels/<id>/ with numbered 1.txt, 2.txt, ...)
WORLDS = [
    {
        "id": 1,
        "name": "World 1 - The House",
        "folder": "1",
        "theme": "house",
    },
    {
        "id": 2,
        "name": "World 2 - The City",
        "folder": "2",
        "theme": "city",
    },
    {
        "id": 3,
        "name": "World 3 - The Sewers",
        "folder": "3",
        "theme": "sewer",
    },
    {
        "id": 4,
        "name": "World 4 - Nature",
        "folder": "4",
        "theme": "nature",
    },
]

# Playable Characters (drop player.png, player_2.png .. player_5.png into assets/sprites/)
CHARACTERS = [
    {
        "name": "Sushi",
        "sprite": PLAYER_SPRITE,
        "color": arcade.color.CORNFLOWER_BLUE,
    },
    {
        "name": "Malbec",
        "sprite": SPRITES_DIR / "player_2.png",
        "color": arcade.color.EMERALD,
    },
    {
        "name": "Tom",
        "sprite": SPRITES_DIR / "player_3.png",
        "color": arcade.color.CRIMSON,
    },
    {
        "name": "Tina",
        "sprite": SPRITES_DIR / "player_4.png",
        "color": arcade.color.AMETHYST,
    },
    {
        "name": "Mia",
        "sprite": SPRITES_DIR / "player_5.png",
        "color": arcade.color.DARK_ORANGE,
    },
]
