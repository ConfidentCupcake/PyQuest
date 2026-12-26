"""Copy and paste, with a private fallback for systems without a clipboard."""

import pygame

_own = ""


def copy(text: str) -> None:
    global _own
    _own = text
    try:
        pygame.scrap.put_text(text)
    except pygame.error:
        pass


def paste() -> str:
    try:
        return (pygame.scrap.get_text() or _own).replace("\r\n", "\n").replace("\r", "\n")
    except pygame.error:
        return _own
