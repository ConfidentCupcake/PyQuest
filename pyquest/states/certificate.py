"""A certificate for a finished map. It is a picture on this computer, nothing is sent anywhere."""

import re

import pygame

from pyquest import settings
from pyquest.states.base import WIDTH, State
from pyquest.ui.entry import Entry
from pyquest.ui.panel import draw_panel

SIZE = (2338, 1654)  # A4, sideways, with 200 dots per inch
PAPER, INK, GOLD, SOFT = (252, 248, 236), (44, 36, 66), (190, 138, 40), (120, 110, 140)


def finished_maps(app) -> list[str]:
    return [name for name in settings.MAPS if app.course.share_done(name, app.save) == 1]


def last_day(app, name: str) -> str:
    """The day on which the last boss of this map was beaten."""
    return max(app.save["bosses"][chapter.id] for chapter in app.course.on_map(name))


def paint(app, name: str, player: str) -> pygame.Surface:
    """The page itself."""
    t, pick = app.texts.t, app.texts.pick
    page = pygame.Surface(SIZE)
    page.fill(PAPER)
    width, height = SIZE
    pygame.draw.rect(page, GOLD, (50, 50, width - 100, height - 100), 10)
    pygame.draw.rect(page, INK, (74, 74, width - 148, height - 148), 3)

    def write(text: str, size: int, color, **position) -> pygame.Rect:
        font = app.fonts.bold(size) if color in (GOLD, INK) else app.fonts.text(size)
        image = font.render(text, True, color)
        rect = image.get_rect(**position)
        return page.blit(image, rect)

    middle = width // 2
    cup = pygame.transform.scale_by(app.art.icon("GoldCup"), 12)
    page.blit(cup, cup.get_rect(center=(middle, 200)))
    write(t("certificate"), 96, GOLD, center=(middle, 370))
    size = 110
    while app.fonts.bold(size).size(player)[0] > width - 400:
        size -= 6
    write(player, size, INK, center=(middle, 540))
    write(t("certificate_text", map=t(name)), 40, SOFT, center=(middle, 660))
    day = last_day(app, name)
    day = ".".join(reversed(day.split("-"))) if app.texts.language == "de" else day
    write(day, 40, SOFT, center=(middle, 720))
    chapters = app.course.on_map(name)
    topics = [pick(c.title).partition(":")[2].strip() or pick(c.title) for c in chapters]
    projects = [pick(p.title) for c in chapters for p in c.projects if p.id in app.save["projects"]]
    for x, key, lines in ((190, "certificate_topics", topics), (1220, "projects", projects)):
        write(t(key), 44, GOLD, topleft=(x, 800))
        step = min(44, 620 / max(1, len(lines)))
        for row, line in enumerate(lines):
            size = min(30, int(step * 0.78))
            while app.fonts.text(size).size(line)[0] > 930:
                size -= 1
            write(line, size, SOFT, topleft=(x, round(870 + row * step)))
    write(t("certificate_note"), 26, SOFT, center=(middle, height - 118))
    return page


class CertificateState(State):
    """Type the name for the certificate. Enter writes the picture into a file."""

    opaque = False

    def __init__(self, app, name: str):
        super().__init__(app)
        self.name, self.entry, self.path, self.preview = name, Entry(app.save["name"], 32), None, None
        self.failed = False

    @property
    def folder(self):
        return self.app.project_dir.parent / "certificates"

    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE) or (self.path and self.is_enter(event)):
            self.sound("back")
            self.app.pop()
        elif self.path:
            return
        elif self.is_enter(event):
            if self.entry.text.strip():
                self.make(self.entry.text.strip())
        else:
            self.entry.handle(event)

    def make(self, player: str) -> None:
        page = paint(self.app, self.name, player)
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
        except OSError:
            self.failed = True
            return
        short = re.sub(r"\W+", "_", player).strip("_") or "player"
        path = self.folder / f"pyquest_{self.name}_{short}.png"
        try:
            pygame.image.save(page, path)
        except (pygame.error, OSError):  # for example because another program has the picture open
            self.failed = True
            self.sound("wrong")
            return
        self.path = path
        self.preview = pygame.transform.smoothscale(page, (238, 168))
        self.sound("win")

    def draw_world(self, world):
        draw_panel(world, (60, 20, 360, 232))
        self.heading(self.t("certificate"), 13, center=(WIDTH // 2, 36))
        if not self.path:
            self.answer_box(world)

    def answer_box(self, world) -> None:
        draw_panel(world, (110, 118, 260, 20), settings.PANEL_DARK, settings.ACCENT)

    def draw_screen(self, screen):
        if not self.path:
            self.text(screen, self.t("certificate_ask"), 9, center=(WIDTH // 2, 92))
            self.entry.draw(self, screen, (118, 121, 246, 14), 9, prompt="")
            self.text(screen, self.t("certificate_help"), 7.5, settings.DIM, center=(WIDTH // 2, 160))
            if self.failed:
                self.text(screen, self.t("certificate_failed"), 8, settings.BAD, center=(WIDTH // 2, 184))
            return
        view = self.app.view
        rect = view.rect_to_screen((121, 48, 238, 168))
        screen.blit(pygame.transform.smoothscale(self.preview, rect.size), rect)
        self.text(screen, self.t("certificate_saved"), 8, settings.GOOD, center=(WIDTH // 2, 225))
        path = str(self.path)
        path = path if len(path) <= 74 else "…" + path[-73:]
        self.text(screen, path, 6.5, settings.DIM, center=(WIDTH // 2, 238))
