"""Inside a building: its lessons, practice, projects and the boss."""

import pygame

from pyquest import settings
from pyquest.states.base import State
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel

ROW = 13
LIST = pygame.Rect(170, 28, 300, 224)


class BuildingState(State):
    has_glossary = True
    music = "lesson"
    key_repeat = True

    def __init__(self, app, chapter):
        super().__init__(app)
        self.chapter, self.scroll = chapter, 0
        self.entries = self.build()
        blocked = [i for i, entry in enumerate(self.entries) if entry[0] == "heading"]
        self.menu = Menu(len(self.entries), blocked)
        self.menu.selected = next(
            (i for i, e in enumerate(self.entries) if e[0] != "heading" and not self.done(e)), 1
        )

    @property
    def board(self) -> str:
        """The high scores that Tab opens."""
        return f"chapter/{self.chapter.id}"

    def build(self) -> list[tuple]:
        """Rows of the list as (kind, object)."""
        chapter, rows = self.chapter, []
        floors = sorted({lesson.floor for lesson in chapter.lessons})
        for floor in floors:
            rows.append(("heading", "lessons", f"floor_{floor}" if len(floors) > 1 else ""))
            rows += [("lesson", lesson) for lesson in chapter.lessons if lesson.floor == floor]
        rows.append(("heading", "practice", ""))
        rows.append(("game", "drill"))
        for kind, rounds in chapter.games.items():
            rows += [("bug", bug) for bug in rounds] if kind == "bug" else [("game", kind)]
        rows.append(("heading", "projects", ""))
        rows += [("project", project) for project in chapter.projects]
        rows.append(("heading", "boss", ""))
        rows.append(("boss", chapter))
        if chapter.id in self.app.save["bosses"] or self.app.save.options["free_play"]:
            rows.append(("game", "endless"))
        return rows

    def done(self, entry) -> bool:
        save, kind = self.app.save, entry[0]
        if kind == "lesson":
            return f"{self.chapter.id}/{entry[1].id}" in save["lessons"]
        if kind == "game":
            return f"{self.chapter.id}/{entry[1]}" in save["practice"]
        if kind == "bug":
            return entry[1].id in save["practice"]
        if kind == "project":
            return entry[1].id in save["projects"]
        return kind == "boss" and self.chapter.id in save["bosses"]

    def boss_ready(self) -> bool:
        course, save = self.app.course, self.app.save
        return (
            save.options["free_play"]
            or self.chapter.id in save["bosses"]
            or (course.lessons_done(self.chapter, save) and course.projects_done(self.chapter, save))
        )

    def handle(self, event):
        if self.menu.handle(self, event):
            self.open(self.entries[self.menu.selected])
        elif self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.pressed(event, pygame.K_TAB):
            from pyquest.states.scores import ScoresState

            self.sound("open")
            self.app.push(ScoresState(self.app, self.board))
        elif event.type == pygame.MOUSEWHEEL:
            self.menu.step(self, -event.y or 1)

    def open(self, entry) -> None:
        from pyquest.states.drill import BossState, DrillState
        from pyquest.states.lesson import LessonState
        from pyquest.states.modes import EndlessState
        from pyquest.states.games import GAMES
        from pyquest.states.project import ProjectState

        kind, app = entry[0], self.app
        if kind == "boss" and not self.boss_ready():
            self.sound("wrong")
            return
        self.sound("ok")
        if kind == "lesson":
            app.push(LessonState(app, self.chapter, entry[1]))
        elif kind == "game":
            games = {**GAMES, "drill": DrillState, "endless": EndlessState}
            app.push(games[entry[1]](app, self.chapter))
        elif kind in ("project", "bug"):
            app.push(ProjectState(app, entry[1], self.chapter))
        elif kind == "boss":
            app.push(BossState(app, self.chapter))

    def name(self) -> str:
        return f"{self.chapter.number}  {self.pick(self.chapter.title).split(':')[0]}"

    def note(self, entry) -> str:
        """The small text at the right end of a row."""
        if entry[0] == "boss" and not self.boss_ready():
            return self.t("boss_locked")
        if entry[0] in ("lesson", "game", "boss"):
            name = (
                f"lesson/{entry[1].id}"
                if entry[0] == "lesson"
                else "boss"
                if entry[0] == "boss"
                else entry[1]
            )
            best = self.app.save.best(f"{self.chapter.id}/{name}")
            return self.t("points", points=best) if best else ""
        if entry[0] != "project":
            return ""
        project = entry[1]
        if not project.optional:
            return "★" if project.id in self.app.save["stretch"] else ""
        needs = self.t("needs_packages", names=", ".join(project.needs))
        return self.t("optional") + (f", {needs}" if project.needs else "")

    def label(self, entry) -> str:
        if entry[0] in ("lesson", "project"):
            return self.pick(entry[1].title)
        if entry[0] == "game":
            return self.t(f"game_{entry[1]}")
        if entry[0] == "bug":
            return f"{self.t('game_bug')}: {self.pick(entry[1].title)}"
        return self.t("game_boss")

    # --- drawing ------------------------------------------------------------
    def update(self, dt):
        y = self.menu.selected * ROW
        self.scroll = max(min(self.scroll, y - ROW), y + 2 * ROW - LIST.h + 12, 0)

    def rows(self):
        """The visible rows with their rectangles."""
        self.menu.rects.clear()
        for number, entry in enumerate(self.entries):
            rect = pygame.Rect(LIST.x + 6, LIST.y + 6 + number * ROW - self.scroll, LIST.w - 12, ROW - 1)
            if LIST.top + 3 < rect.top and rect.bottom < LIST.bottom:
                self.menu.rects[number] = rect
                yield number, entry, rect

    def draw_world(self, world):
        art, chapter = self.app.art, self.chapter
        world.blit(art.backdrop(chapter.backdrop), (0, 0))
        self.banner(world)
        world.blit(
            pygame.transform.scale_by(art.character(chapter.npc, "down", self.app.time * 2 % 2), 4), (50, 158)
        )
        draw_panel(world, (8, 28, 154, 116))
        pygame.draw.polygon(world, settings.PANEL, [(76, 140), (90, 140), (83, 150)])
        draw_panel(world, LIST)
        self.heading(self.name(), 12, midleft=(12, 11))
        for number, entry, rect in self.rows():
            if entry[0] == "heading":
                pygame.draw.line(
                    world, settings.PANEL_EDGE, (rect.x, rect.bottom - 1), (rect.right, rect.bottom - 1)
                )
                continue
            if number == self.menu.selected:
                pygame.draw.rect(world, settings.PANEL_EDGE, rect, border_radius=2)
            box = pygame.Rect(rect.x + 3, rect.y + 3, 7, 7)
            if entry[0] == "scores":  # a small cup
                pygame.draw.rect(world, settings.ACCENT, (box.x, box.y, 7, 4), border_bottom_left_radius=2)
                pygame.draw.rect(world, settings.ACCENT, (box.x + 3, box.y + 3, 1, 3))
                pygame.draw.rect(world, settings.ACCENT, (box.x + 1, box.y + 6, 5, 1))
                continue
            if self.done(entry):
                pygame.draw.lines(
                    world,
                    settings.GOOD,
                    False,
                    [(box.x, box.y + 3), (box.x + 2, box.y + 5), (box.x + 6, box.y)],
                    2,
                )
            else:
                pygame.draw.rect(world, settings.DIM, box, 1)

    def draw_screen(self, screen):
        self.rich(screen, self.pick(self.chapter.greeting), (16, 35, 140, 106), 8)
        for number, entry, rect in self.rows():
            if entry[0] == "heading":
                title = self.t(entry[1]) + (f": {self.t(entry[2])}" if entry[2] else "")
                self.text(screen, title, 8, settings.ACCENT, midleft=(rect.x, rect.centery))
                continue
            color = settings.TEXT if number == self.menu.selected or not self.done(entry) else settings.DIM
            note = self.note(entry)
            if entry[0] == "boss" and not self.boss_ready():
                color = settings.DIM
            self.text(screen, self.label(entry), 8, color, midleft=(rect.x + 16, rect.centery))
            if note:
                self.text(
                    screen,
                    note,
                    7,
                    settings.ACCENT
                    if note == "★"
                    else settings.TEXT
                    if number == self.menu.selected
                    else settings.DIM,
                    midright=(rect.right - 4, rect.centery),
                )
        self.footer(screen, self.t("building_help"))
        if self.scroll + LIST.h < len(self.entries) * ROW + 12:
            self.text(screen, "▼", 8, settings.DIM, midright=(LIST.right - 4, LIST.bottom - 6))
        self.text(
            screen,
            self.pick(self.chapter.title).partition(":")[2].strip(),
            8,
            settings.TEXT,
            midright=(470, 12),
        )
