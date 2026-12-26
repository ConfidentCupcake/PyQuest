"""Values that several modules must agree on: the name, folders, sizes, colours and timings."""

import os
from pathlib import Path

TITLE = "PyQuest"

# The project folder is the parent of the pyquest package, whatever folder Python was started from.
BASE_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = BASE_DIR / "content"
ASSET_DIR = BASE_DIR / "assets"
GLASS = (122, 158, 189)  # window panes in assets/own; they are replaced by LAMP when a light is on
LAMP = (255, 226, 120)
PACK_DIR = ASSET_DIR / "packs"

# Per-user data: the save file and your project files. On Windows APPDATA is
# C:\Users\<you>\AppData\Roaming; other systems use ~/.local/share.
# Nothing is created here. The save code creates the folder when it writes the first time.
USER_DIR = Path(os.environ.get("APPDATA") or Path.home() / ".local" / "share") / TITLE
SAVE_FILE = USER_DIR / "save.json"
PROJECT_DIR = USER_DIR / "projects"

MAPS = ("town", "harbour", "island")  # in the order in which they open
LANGUAGES = ("en", "de")
DEFAULT_LANGUAGE = "en"

WINDOW_SIZE = (960, 540)
FPS = 60
MAX_FRAME_TIME = 0.1  # seconds; a longer frame (window dragged, computer busy) counts as this long

# The pixel canvas. The world is drawn at this size and enlarged by a whole number.
WORLD_SIZE = (480, 270)
TILE = 16

# Colours as (red, green, blue), each from 0 to 255
BARS = (0, 0, 0)  # around the canvas when the window does not fit it exactly
BACKGROUND = (24, 20, 37)
PANEL = (40, 34, 62)
PANEL_EDGE = (98, 86, 140)
PANEL_DARK = (28, 24, 44)  # code, consoles and input lines
TEXT = (236, 236, 244)
DIM = (150, 146, 172)
ACCENT = (255, 204, 92)
GOOD = (120, 214, 130)
BAD = (255, 122, 122)
INFO = (110, 190, 255)

# Fonts. If the file is missing, the first installed font of the list is used instead.
FONT_DIR = ASSET_DIR / "fonts"
TEXT_FONT = FONT_DIR / "JetBrainsMono-Regular.ttf"
BOLD_FONT = FONT_DIR / "JetBrainsMono-Bold.ttf"
TEXT_FONT_FALLBACKS = ("jetbrainsmono", "consolas", "cascadiamono", "menlo", "dejavusansmono", "couriernew")
PIXEL_FONT = PACK_DIR / "ninja" / "ui" / "NormalFont.ttf"

# Rules of the course
OLD_QUESTION_SHARE = 0.2  # drills from chapter 3 on mix in this share of earlier questions
CHECK_LIMIT = 30  # seconds until a whole project check is stopped
OUTPUT_LIMIT = 200_000  # characters a program may print before it is stopped
