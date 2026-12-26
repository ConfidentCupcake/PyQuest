"""Guide 00: the environment and the settings module."""
from importlib.metadata import version

import pygame

from pyquest import settings
from tools.check_setup import check


def test_environment_has_no_problems():
    assert check() == []


def test_pygame_is_the_community_edition():
    assert hasattr(pygame, "IS_CE")
    assert int(version("pygame-ce").split(".")[0]) >= 2


def test_project_paths_point_into_the_project():
    assert (settings.BASE_DIR / "pyquest" / "settings.py").is_file()
    assert settings.CONTENT_DIR.parent == settings.BASE_DIR
    assert settings.USER_DIR.name == settings.TITLE
    assert settings.SAVE_FILE.parent == settings.USER_DIR


def test_a_display_works_without_a_window():
    pygame.display.init()
    try:
        screen = pygame.display.set_mode((64, 36))
        screen.fill((255, 0, 0))
        assert screen.get_at((10, 10)) == pygame.Color(255, 0, 0)
    finally:
        pygame.display.quit()
