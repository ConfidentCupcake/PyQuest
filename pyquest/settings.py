"""
Values that several modules must agree on: the name, the folders and the language.

Later guides add sizes, colors and timings here.
"""
import os
from pathlib import Path

TITLE = 'PyQuest'

# The project folder is the parent of the pyquest package, whatever folder Python was started from.
BASE_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = BASE_DIR / "content"
ASSET_DIR = BASE_DIR / "assets"

# Per-user data: save the filr and your project files, On Windows APPDATA is 
# C:\Users\<you>\AppData\Roaming; other systems use ~/.local/share.
# Nothing is created here. The save code creates the folder when it writes the first time. 
USER_DIR = Path(os.environ.get('APPDATA') or Path.home() / '.local' / 'share') / TITLE
SAVE_FILE = USER_DIR / 'save.json'
PROJECT_DIR = USER_DIR / 'projects'

LANGUAGES = ('en', 'de')
DEFAULT_LANGUAGE = 'en'

# Window and timing (guide 01). Guide 02 puts the pixel canvas behind the window
WINDOW_SIZE = (960, 540)
FPS = 60
MAX_FRAME_TIME = 0.1    # seconds; a longer frame (window dragged, computer busy) counts as this long

# Colors as (red, green, blue), each from 0 to 255
BACKGROUND = (24, 20, 37)
TEXT = (236, 236, 244) 
DIM = (140, 136, 160)
ACCENT = (255, 204, 92)
