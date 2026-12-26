"""Formatted text: paragraphs, lists, **bold** and `code`, wrapped to a width."""

import functools
import re

import pygame

from pyquest import settings

CODE_COLOR = (255, 214, 140)
PIECE = re.compile(r"\*\*(?P<bold>.+?)\*\*|`(?P<code>[^`]+)`")


def _words(text: str):
    """Split one paragraph into (word, style) pairs. Spaces are kept as words of their own."""
    position = 0
    for match in PIECE.finditer(text):
        yield from ((w, "plain") for w in re.findall(r"\s+|\S+", text[position : match.start()]))
        yield from ((w, match.lastgroup) for w in re.findall(r"\s+|\S+", match.group(match.lastgroup)))
        position = match.end()
    yield from ((w, "plain") for w in re.findall(r"\s+|\S+", text[position:]))


@functools.lru_cache(maxsize=512)
def layout(text: str, width: int, char_width: float) -> tuple:
    """Lines of (x, piece, style); x is counted in characters. The font is monospaced, so this is exact."""
    limit, lines = max(8, int(width / char_width)), []
    for paragraph in text.strip("\n").split("\n"):
        paragraph = paragraph.rstrip()
        if not paragraph:
            lines.append(())
            continue
        indent, x, line = 0, 0, []
        if paragraph.lstrip().startswith("- "):
            indent = 2
            line.append((0, "•", "bullet"))
            paragraph, x = paragraph.lstrip()[2:], 2
        glued = []  # pieces without a space between them must stay together

        def place(pieces, x, line, indent=indent):
            size = sum(len(word) for word, _ in pieces)
            if x + size > limit and x > indent:
                lines.append(tuple(line))
                line, x = [], indent
            for word, style in pieces:
                while len(word) > limit - indent:
                    line.append((x, word[: limit - x], style))
                    word = word[limit - x :]
                    lines.append(tuple(line))
                    line, x = [], indent
                line.append((x, word, style))
                x += len(word)
            return x, line

        for word, style in _words(paragraph):
            if word.isspace():
                x, line = place(glued, x, line)
                glued = []
                if x > indent and x < limit:
                    if style == "code":
                        line.append((x, " ", style))
                    x += 1
            else:
                glued.append((word, style))
        x, line = place(glued, x, line)
        lines.append(tuple(line))
    return tuple(lines)


def measure(app, text: str, width: float, size: float) -> float:
    """The height, in canvas pixels, that draw_rich needs."""
    char = app.fonts.text(size * app.view.scale).size("M" * 20)[0] / 20 / app.view.scale
    return len(layout(text, width, char)) * size * 1.35


def draw_rich(
    app, screen, text: str, rect, size: float = 8, color=settings.TEXT, scroll: float = 0, links=None
) -> float:
    """Draw formatted text inside rect (canvas pixels) and return its full height.

    links is a list for the words that are in the glossary. Each is underlined once; the list then
    holds (place on the screen, entry of the glossary).
    """
    rect, scale = pygame.Rect(rect), app.view.scale
    font = app.fonts.text(size * scale)
    char = font.size("M" * 20)[0] / 20 / scale
    step = size * 1.35
    lines = layout(text, rect.w, char)
    old_clip = screen.get_clip()
    screen.set_clip(app.view.rect_to_screen(rect.inflate(4, 2)).clip(old_clip))
    for number, line in enumerate(lines):
        y = rect.y + number * step - scroll
        if y < rect.y - step or y > rect.bottom:
            continue
        for x, piece, style in line:
            place = app.view.to_screen((rect.x + x * char, y))
            if style == "code":
                w = round(len(piece) * char * scale)
                pygame.draw.rect(
                    screen,
                    settings.PANEL_DARK,
                    (place[0] - scale // 2, place[1], w + scale, round(step * scale * 0.95)),
                )
            tint = {"code": CODE_COLOR, "bold": settings.ACCENT, "bullet": settings.ACCENT}.get(style, color)
            image = font.render(piece, True, tint)
            screen.blit(image, place)
            word = app.glossary.look_up(piece, style == "code") if links is not None else None
            if word and not any(word is other for _, other in links):
                box = pygame.Rect(place, image.get_size())
                links.append((box, word))
                for x_dot in range(box.x, box.right - 1, 2 * scale):
                    pygame.draw.rect(
                        screen, settings.INFO, (x_dot, box.bottom - 1, scale, max(1, scale // 2))
                    )
    screen.set_clip(old_clip)
    return len(lines) * step
