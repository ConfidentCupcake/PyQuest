"""The high scores of everybody on this computer: typing, the Arcade and the course."""

import pygame

from pyquest import scores, settings
from pyquest.games.typist import RECORD_ACCURACY
from pyquest.save import Save
from pyquest.games import golf
from pyquest.looks import LOOKS
from pyquest.states.arcade import COUNTS, MODES, topics_for
from pyquest.states.base import State
from pyquest.states.games import GAMES
from pyquest.states.account import problem
from pyquest.states.typing import AMOUNTS, SOURCES
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel

TABS = ("typing", "arcade", "course")
LIST, TABLE = pygame.Rect(8, 28, 166, 224), pygame.Rect(180, 28, 292, 224)
ROW, PLACES = 12, 10
MEDALS = ((255, 204, 92), (200, 210, 226), (214, 142, 92))


class ScoresState(State):
    key_repeat = True

    def __init__(self, app, board: str = "course/xp"):
        super().__init__(app)
        self.everyone, self.every_round = app.everyone(), False
        self.online = app.cloud.signed_in  # the lists of all accounts, or only of this computer
        self.rest, self.note, self.last, self.outside = (
            0.0,
            "",
            "",
            False,
        )  # rest: how long the selection has not moved
        start = board.split("/")[0]
        if start not in (
            "typing",
            "arcade",
            "chapter",
            "course",
            "daily",
            "golf",
        ):  # a game or boss inside a building
            board, start = f"chapter/{start}", "chapter"
        self.show(
            TABS.index({"chapter": "course", "daily": "arcade", "golf": "arcade"}.get(start, start)), board
        )

    # --- the lists --------------------------------------------------------------
    def show(self, tab: int, board: str = "") -> None:
        """Open one of the three areas."""
        self.tab, self.scroll = tab % len(TABS), 0
        self.entries = getattr(self, f"list_{TABS[self.tab]}")()  # (board or "", text); "" is a heading
        blocked = [i for i, entry in enumerate(self.entries) if not entry[0]]
        place = next((i for i, entry in enumerate(self.entries) if entry[0] == board), 0)
        self.menu = Menu(len(self.entries), blocked, place)

    def list_typing(self) -> list[tuple[str, str]]:
        known = {board for _, _, data in self.everyone for board in data["scores"]}
        found = []
        for source in SOURCES:
            found.append(("", self.t(f"typing_{source}")))
            for extra in ("", "+punctuation", "+numbers", "+punctuation+numbers"):
                marks = " @" * ("punctuation" in extra) + " #" * ("numbers" in extra)
                for kind, amounts in AMOUNTS.items():
                    for count in amounts:
                        board = f"typing/{source}{extra}/{kind}/{count}"
                        if not extra or board in known:  # with extras only where somebody has a record
                            name = "typing_seconds" if kind == "time" else "typing_count"
                            found.append((board, self.t(name, count=count) + marks))
        return found

    def list_arcade(self) -> list[tuple[str, str]]:
        found = [("", self.t("game_drill"))]
        for count in COUNTS:
            text = self.t("count_questions", count=count) if count else self.t("all_questions")
            found.append((f"arcade/drill/{count}", text))
        found.append(("", self.t("game_modes")))
        day = self.app.save.today()
        for version in ("beginner", "expert"):
            found.append((f"daily/{day}/{version}", f"{self.t('game_daily')}: {self.t(f'daily_{version}')}"))
        found += [(f"arcade/{name}", self.t(f"game_{name}")) for name in MODES if name != "daily"]
        found.append(("", self.t("mini_games")))
        games = [name for name in GAMES if topics_for(self.app.course, name)]
        golf_boards = [("", self.t("game_golf"))]
        golf_boards += [(f"golf/{task['id']}", self.pick(task["title"])) for task in golf.TASKS]
        return found + [(f"arcade/{name}", self.t(f"game_{name}")) for name in games] + golf_boards

    def list_course(self) -> list[tuple[str, str]]:
        found = [("", self.t("tab_course"))]
        found += [("course/xp", self.t("board_xp")), ("course/points", self.t("board_points"))]
        for name in settings.MAPS:
            found.append(("", self.t(name)))
            for chapter in self.app.course.on_map(name):
                title = self.pick(chapter.title).split(":")[0]
                found.append((f"chapter/{chapter.id}", f"{chapter.number:>2} {title}"))
        return found

    @property
    def board(self) -> str:
        return self.entries[self.menu.selected][0]

    @property
    def single(self) -> bool:
        """True for a board of rounds, which can also show every round of a player."""
        return not self.online and self.board.split("/")[0] in ("typing", "arcade", "golf")

    def rows(self) -> list[scores.Row]:
        """What the table shows."""
        return self.online_rows() if self.online else self.local_rows(self.everyone)

    def online_rows(self) -> list[scores.Row]:
        """The best of all accounts. If you are not among them, your own best comes last."""
        cloud = self.app.cloud
        if self.rest < 0.25 and self.board not in cloud.boards:
            self.note = self.t("scores_loading")  # do not load every board that is only passed by
            return []
        self.outside = False  # True: the last row is yours, but you are not among the best
        found, error = cloud.rows(self.board)
        self.note = problem(self, error) if error else "" if found is not None else self.t("scores_loading")
        found = (found or [])[:PLACES]
        if found and not any(row.me for row in found):
            mine = self.local_rows([player for player in self.everyone if player[1]])
            found = found[: PLACES - 1] + mine[:1]
            self.outside = bool(mine)
        return found

    def unplaced(self, place: int, rows: list) -> bool:
        return self.online and self.outside and place == len(rows) - 1

    def local_rows(self, everyone: list[tuple]) -> list[scores.Row]:
        kind, _, name = self.board.partition("/")
        if self.board == "course/xp":
            return scores.xp_rows(everyone)
        if self.board == "course/points":
            return scores.chapter_rows(self.app.course.chapters, everyone)
        if kind == "chapter":
            return scores.chapter_rows([self.app.course.by_id[name]], everyone)
        return scores.rows(self.board, everyone, self.every_round and not self.online)

    def info(self, row: scores.Row) -> str:
        info = row.info
        if "beaten" in info:
            return self.t("info_rush", **info)
        if "medals" in info:
            return self.t("info_golf", **info)
        if "stage" in info:
            return self.t("info_stage", **info)
        if "bosses" in info:
            return self.t("board_course", **info)
        if "of" in info:
            return self.t("board_lines_of", done=info["done"], all=info["of"])
        if "accuracy" in info:
            return self.t("info_accuracy", accuracy=info["accuracy"])
        if "topics" in info:
            return self.t("info_topics", **info)
        if "all" in info:
            return self.t("info_right", **info)
        return self.t("right_so_far", count=info["right"]) if "right" in info else ""

    def amount(self, row: scores.Row) -> str:
        if self.board == "course/xp":
            return f"{self.t('level', level=Save.level_for(row.points))}, {row.points} XP"
        if self.board.startswith("typing/"):
            return f"{row.points:.1f} {self.t('typing_wpm')}"
        if self.board.startswith("golf/"):
            return self.t("characters", count=1000 - row.points)
        return self.t("points", points=row.points)

    def date(self, day: str) -> str:
        if self.app.texts.language == "de" and day:
            return ".".join(reversed(day.split("-")))
        return day

    # --- input --------------------------------------------------------------------
    def tabs(self) -> list[pygame.Rect]:
        char, x, found = self.char_width(8), 470, []
        for name in reversed(TABS):
            width = round(len(self.t(f"tab_{name}")) * char + 14)
            x -= width
            found.insert(0, pygame.Rect(x, 3, width, 17))
            x -= 5
        return found

    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE, pygame.K_F3):
            self.sound("back")
            self.app.pop()
        elif self.pressed(event, pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            self.sound("switch")
            self.show(self.tab + (-1 if event.key in (pygame.K_LEFT, pygame.K_a) else 1))
        elif self.pressed(event, pygame.K_TAB):
            if self.app.cloud.signed_in:
                self.sound("switch")
                self.online = not self.online
        elif self.pressed(event, pygame.K_SPACE) and self.single:
            self.sound("switch")
            self.every_round = not self.every_round
        elif event.type == pygame.MOUSEWHEEL:
            self.menu.step(self, -1 if event.y > 0 else 1)
        elif event.type == pygame.MOUSEMOTION:
            pass  # only a click changes the board, so that the mouse may rest anywhere
        else:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                point = self.app.view.to_world(event.pos)
                for number, rect in enumerate(self.tabs()):
                    if rect.collidepoint(point) and number != self.tab:
                        self.sound("switch")
                        self.show(number)
                        return
            self.menu.handle(self, event)

    def update(self, dt):
        self.rest = self.rest + dt if self.last == self.board else 0.0
        self.last = self.board
        y = self.menu.selected * ROW
        self.scroll = max(min(self.scroll, y - ROW), y + 2 * ROW - LIST.h + 12, 0)

    # --- drawing --------------------------------------------------------------------
    def places(self):
        """The visible entries of the list with their rectangles."""
        self.menu.rects.clear()
        for number, entry in enumerate(self.entries):
            rect = pygame.Rect(LIST.x + 5, LIST.y + 5 + number * ROW - self.scroll, LIST.w - 10, ROW)
            if LIST.top + 3 < rect.top and rect.bottom < LIST.bottom:
                self.menu.rects[number] = rect
                yield number, entry, rect

    def line(self, place: int) -> pygame.Rect:
        """One row of the table."""
        return pygame.Rect(TABLE.x + 6, TABLE.y + 24 + place * 19, TABLE.w - 12, 18)

    def draw_world(self, world):
        world.blit(self.app.art.backdrop("factory"), (0, 0))
        self.banner(world)
        world.blit(self.app.art.icon("GoldCup"), (10, 6))
        self.heading(self.t("scores"), 12, midleft=(28, 11))
        for number, rect in enumerate(self.tabs()):
            here = number == self.tab
            fill, edge = (
                (settings.PANEL_EDGE, settings.ACCENT) if here else (settings.PANEL, settings.PANEL_EDGE)
            )
            draw_panel(world, rect, fill, edge)
        draw_panel(world, LIST)
        draw_panel(world, TABLE)
        for number, _, rect in self.places():
            if number == self.menu.selected:
                pygame.draw.rect(world, settings.PANEL_EDGE, rect, border_radius=2)
        rows = self.rows()[:PLACES]
        for place, row in enumerate(rows):
            rect = self.line(place)
            if row.me:
                pygame.draw.rect(world, (62, 54, 94), rect, border_radius=2)
            if place < len(MEDALS) and not self.unplaced(place, rows):
                pygame.draw.circle(world, MEDALS[place], (rect.x + 9, rect.centery), 7)
            if row.look in LOOKS:  # a name from the internet is never used as a file name unchecked
                world.blit(self.app.art.character(row.look), (rect.x + 20, rect.y + 1))

    def draw_screen(self, screen):
        for name, rect in zip(TABS, self.tabs(), strict=True):
            color = settings.ACCENT if name == TABS[self.tab] else settings.TEXT
            self.text(screen, self.t(f"tab_{name}"), 8, color, center=rect.center)
        for number, (board, text), rect in self.places():
            color = settings.TEXT if number == self.menu.selected else settings.DIM
            x = rect.x + (8 if board else 1)
            self.text(screen, text, 7.5, color if board else settings.ACCENT, midleft=(x, rect.centery))
        if self.scroll + LIST.h < len(self.entries) * ROW + 10:
            self.text(screen, "▼", 8, settings.DIM, midright=(LIST.right - 4, LIST.bottom - 6))
        self.draw_table(screen)
        help_text = self.t("scores_help")
        if self.app.cloud.signed_in:
            other = self.t("scores_here" if self.online else "scores_online")
            help_text += "    " + self.t("scores_switch", what=other)
        self.footer(screen, help_text)

    def draw_table(self, screen) -> None:
        title = self.entries[self.menu.selected][1].strip()
        heading = next(text for board, text in reversed(self.entries[: self.menu.selected]) if not board)
        self.text(screen, f"{heading}: {title}", 8.5, settings.ACCENT, midleft=(TABLE.x + 8, TABLE.y + 13))
        found = self.rows()
        if self.single and found:
            what = self.t("best_rounds" if self.every_round else "every_round")
            text = self.t("scores_rounds", what=what)
            self.text(screen, text, 6.5, settings.DIM, midright=(TABLE.right - 8, TABLE.y + 13))
        if self.app.cloud.signed_in and not (self.single and found):
            where = self.t("scores_online" if self.online else "scores_here")
            self.text(screen, where, 7.5, settings.INFO, midright=(TABLE.right - 8, TABLE.y + 13))
        if self.online and self.note:
            self.text(screen, self.note, 8, settings.DIM, center=(TABLE.centerx, 128))
        elif not found:
            self.text(screen, self.t("nobody"), 9, settings.DIM, center=(TABLE.centerx, 120))
            if self.tab == 0:
                note = self.t("typing_minimum", accuracy=RECORD_ACCURACY)
                self.text(screen, note, 7, settings.DIM, center=(TABLE.centerx, 136))
        for place, row in enumerate(found[:PLACES]):
            rect = self.line(place)
            away = self.unplaced(place, found[:PLACES])
            color = (40, 34, 62) if place < len(MEDALS) and not away else settings.DIM
            self.text(screen, "–" if away else str(place + 1), 8, color, center=(rect.x + 9, rect.centery))
            color = settings.ACCENT if row.me else settings.TEXT
            self.text(screen, row.name, 8.5, color, midleft=(rect.x + 40, rect.centery))
            self.text(screen, self.amount(row), 8.5, color, topright=(rect.right - 5, rect.y - 1))
            small = "   ".join(part for part in (self.info(row), self.date(row.day)) if part)
            self.text(screen, small, 6, settings.DIM, bottomright=(rect.right - 5, rect.bottom))
