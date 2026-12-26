"""The colour themes of the typing test. To add one, write another line in THEMES."""

from dataclasses import dataclass

Color = tuple[int, int, int]


@dataclass(frozen=True)
class Theme:
    back: Color  # the background
    pill: Color  # behind the options
    focus: Color  # behind the option that the arrow keys have reached
    bright: Color  # text that is typed, and what is switched on
    soft: Color  # text that is still to come, and what is switched off
    quiet: Color  # small remarks
    wrong: Color = (255, 82, 83)
    extra: Color = (196, 68, 86)  # letters too many
    caret: Color | None = None  # the letter inside the block cursor; None: the background


THEMES = {
    "orchid": Theme(
        (17, 24, 31), (41, 33, 54), (72, 56, 96), (238, 218, 234), (207, 107, 221), (118, 113, 180),
        caret=(150, 50, 170),
    ),
    "midnight": Theme(
        (15, 20, 40), (27, 35, 66), (48, 61, 108), (226, 233, 255), (106, 142, 235), (98, 112, 168),
    ),
    "ocean": Theme((10, 34, 43), (18, 52, 64), (30, 80, 96), (222, 246, 244), (62, 176, 184), (84, 134, 146)),
    "matcha": Theme(
        (36, 44, 34), (50, 61, 47), (74, 90, 68), (236, 240, 220), (148, 184, 110), (126, 142, 114),
    ),
    "terminal": Theme((8, 12, 8), (18, 30, 18), (30, 58, 32), (190, 255, 190), (46, 178, 74), (68, 122, 78)),
    "coffee": Theme(
        (40, 31, 27), (56, 44, 38), (84, 66, 56), (243, 230, 214), (200, 148, 98), (148, 124, 108),
    ),
    "sunset": Theme(
        (44, 24, 46), (64, 35, 62), (98, 52, 84), (255, 234, 206), (255, 146, 92), (164, 112, 148),
        (255, 84, 122), (212, 72, 112),
    ),
    "candy": Theme(
        (52, 26, 50), (74, 38, 70), (110, 58, 102), (255, 240, 248), (255, 130, 190), (176, 118, 160),
        (255, 104, 84), (214, 88, 76),
    ),
    "lava": Theme(
        (22, 16, 16), (42, 27, 25), (76, 42, 36), (255, 236, 214), (242, 124, 44), (146, 106, 92),
        (255, 70, 90), (200, 56, 74),
    ),
    "pixel": Theme(
        (24, 20, 37), (40, 34, 62), (98, 86, 140), (255, 255, 255), (236, 176, 60), (140, 132, 176),
    ),
    "paper": Theme(
        (244, 238, 224), (230, 221, 202), (208, 196, 170), (48, 42, 38), (142, 104, 58), (132, 120, 104),
        (204, 36, 44), (170, 40, 60),
    ),
    "snow": Theme(
        (246, 248, 252), (226, 232, 242), (198, 209, 228), (28, 36, 54), (60, 104, 190), (108, 122, 150),
        (208, 30, 52), (172, 40, 66),
    ),
}  # fmt: skip


def find(name: str) -> Theme:
    return THEMES.get(name) or THEMES["orchid"]
