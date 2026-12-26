"""PyQuest: a pixel-art game that teaches Python"""

import os

# Hide pygame's welcome line. Every game module is imported through this package,
# so this line runs before any of them imports pygame.
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
