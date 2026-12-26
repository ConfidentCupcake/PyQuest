"""The Arcade: every mini-game without lessons, with the topics you choose."""

import dataclasses
import random

import pygame

from pyquest import settings
from pyquest.content import Chapter
from pyquest.states.base import WIDTH, State
from pyquest.states.building import BuildingState
from pyquest.states.drill import DrillState
from pyquest.states.message import MessageState
from pyquest.states.games import GAMES
from pyquest.ui.panel import draw_panel

QUESTIONS = ("drill", "endless")  # games that ask the questions of the buildings
COUNTS = (10, 20, 30, 0)  # questions in one round of the shooter; 0 stands for all of them
MIXED = (
    "sorter",
    "trace",
    "flow",
    "lines",
    "errors",
)  # games that play one or two rounds: shuffle all of them
TOPICS = pygame.Rect(10, 28, 460, 182)
ROW = 11
ENDLESS = ("endless_sorter", "endless_weight", "endless_slice")  # they make up their tasks themselves
MODES = ("daily", "endless", *ENDLESS, "survival", "rush", "golf")


def topics_for(course, game: str) -> list[Chapter]:
    """The chapters that have something for this game."""
    return [c for c in course.chapters if (c.drills if game in QUESTIONS else c.games.get(game))]


def mix(chapters: list[Chapter], game: str, calm: bool) -> Chapter:
    """One made-up chapter with the questions and rounds of all these chapters."""
    rounds = [spec for chapter in chapters for spec in chapter.games.get(game, [])]
    if game in MIXED:
        random.shuffle(rounds)
    return dataclasses.replace(
        chapters[0],
        id="arcade",
        order=99,
        calm=calm,
        lessons=[],
        projects=[],
        drills=[question for chapter in chapters for question in chapter.drills],
        games={game: rounds} if rounds else {},
    )


class ArcadeDrill(DrillState):
    """The shooter with questions from exactly the chosen topics."""

    def __init__(self, app, chapters: list[Chapter], calm: bool, count: int):
        super().__init__(app, mix(chapters, "drill", calm))
        self.chapters, self.count, self.asked = chapters, count, set()

    @property
    def board(self):
        return f"arcade/drill/{self.count}"

    @property
    def full(self):
        """100 points for every question, so that longer rounds are worth more."""
        return 100 * len(self.round.tasks)

    def details(self):
        return {**super().details(), "topics": len(self.chapters)}

    def questions(self):
        """The same number from every topic. Another round brings other questions first."""
        dice, missed = random.Random(self.seed), set(self.app.save.missed)
        piles = []
        for chapter in self.chapters:
            pile = chapter.drills[:]
            dice.shuffle(pile)
            pile.sort(key=lambda q: (q["id"] in self.asked, q["id"] not in missed), reverse=True)
            piles.append(pile)  # the next question is taken from the end
        count = min(self.count or len(self.chapter.drills), len(self.chapter.drills))
        picked = []
        while len(picked) < count:
            dice.shuffle(piles)
            for pile in piles:
                if pile and len(picked) < count:
                    picked.append(pile.pop())
        self.asked |= {q["id"] for q in picked}
        dice.shuffle(picked)
        return picked

    def rules_text(self):
        names = ", ".join(self.pick(c.title).split(":")[0] for c in self.chapters)
        count = min(self.count or len(self.chapter.drills), len(self.chapter.drills))
        return f"- {self.t('questions_lives', count=count)}\n- {self.t('topics')}: {names}"


class TopicState(State):
    """Choose the topics of a game, then start it."""

    key_repeat = True

    def __init__(self, app, game: str):
        super().__init__(app)
        self.game, self.topics = game, topics_for(app.course, game)
        self.columns = [[c for c in side if c in self.topics] for side in app.course.sides]
        stored = app.save["arcade"]["topics"].get(game)
        self.chosen = {c.id for c in self.topics if c.id in stored} if stored else self.known()
        self.buttons = ["all", "count", "calm", "start"] if game == "drill" else ["all", "start"]
        if game in ("sorter", "endless"):
            self.buttons.insert(1, "calm")
        self.column, self.row = 0 if self.columns[0] else 1, 0  # row -1: the buttons; column counts them
        self.note = ""

    def known(self) -> set[str]:
        """The first time, everything that is already open is chosen."""
        course, save = self.app.course, self.app.save
        found = {c.id for c in self.topics if course.can_enter(c, save)}
        return found or {self.topics[0].id}

    def close(self):
        self.remember()

    def remember(self) -> None:
        if self.chosen:
            self.app.save["arcade"]["topics"][self.game] = sorted(self.chosen)
        self.app.save.write()

    # --- input ----------------------------------------------------------------
    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.is_enter(event):
            self.start()
        elif self.pressed(event, pygame.K_SPACE):
            self.use()
        elif self.pressed(event, pygame.K_UP, pygame.K_w):
            self.move(0, -1)
        elif self.pressed(event, pygame.K_DOWN, pygame.K_s):
            self.move(0, 1)
        elif self.pressed(event, pygame.K_LEFT, pygame.K_a):
            self.move(-1, 0)
        elif self.pressed(event, pygame.K_RIGHT, pygame.K_d):
            self.move(1, 0)
        elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            point = self.app.view.to_world(event.pos)
            for place, rect in self.rects().items():
                if rect.collidepoint(point):
                    self.column, self.row = place
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self.use()
                    break

    def move(self, dx: int, dy: int) -> None:
        self.sound("move")
        if self.row < 0:  # on the buttons
            if dx:
                self.column = (self.column + dx) % len(self.buttons)
            else:
                self.column = min(int(self.column >= len(self.buttons) / 2), 1)
                if not self.columns[self.column]:
                    self.column = 1 - self.column
                self.row = len(self.columns[self.column]) - 1 if dy < 0 else 0
        elif dx:
            if self.columns[1 - self.column]:
                self.column = 1 - self.column
                self.row = min(self.row, len(self.columns[self.column]) - 1)
        else:
            self.row += dy
            if not 0 <= self.row < len(self.columns[self.column]):
                self.column, self.row = 0 if self.column == 0 else len(self.buttons) - 1, -1

    def use(self) -> None:
        """Space or a click: tick a topic, or use a button."""
        self.note, stored = "", self.app.save["arcade"]
        if self.row >= 0:
            self.chosen ^= {self.columns[self.column][self.row].id}
        else:
            button = self.buttons[self.column]
            if button == "start":
                self.start()
                return
            if button == "all":
                self.chosen = set() if len(self.chosen) == len(self.topics) else {c.id for c in self.topics}
            elif button == "count":
                place = COUNTS.index(stored["count"]) if stored["count"] in COUNTS else -1
                stored["count"] = COUNTS[(place + 1) % len(COUNTS)]
            elif button == "calm":
                stored["calm"] = not stored["calm"]
        self.sound("switch")

    def start(self) -> None:
        chapters = [c for c in self.topics if c.id in self.chosen]
        if not chapters:
            self.note = self.t("no_topic")
            self.sound("wrong")
            return
        self.sound("ok")
        self.remember()
        stored = self.app.save["arcade"]
        if self.game == "drill":
            self.app.push(ArcadeDrill(self.app, chapters, stored["calm"], stored["count"]))
        elif self.game == "endless":
            from pyquest.states.modes import EndlessState

            self.app.push(EndlessState(self.app, mix(chapters, "drill", stored["calm"])))
        else:
            self.app.push(GAMES[self.game](self.app, mix(chapters, self.game, stored["calm"])))

    # --- drawing ----------------------------------------------------------------
    def button_text(self, name: str) -> str:
        stored = self.app.save["arcade"]
        if name == "all":
            return self.t("none" if len(self.chosen) == len(self.topics) else "all")
        if name == "count":
            return f"{self.t('questions')}: {stored['count'] or self.t('all')}"
        if name == "calm":
            calm = stored["calm"] or self.app.save.options["calm"]
            return f"{self.t('calm_on')}: {self.t('on' if calm else 'off')}"
        return self.t("play")

    def rects(self) -> dict:
        """The place of every topic and button, as (column, row) -> rectangle."""
        found = {
            (column, row): pygame.Rect(TOPICS.x + 6 + column * 224, TOPICS.y + 15 + row * ROW, 222, ROW)
            for column, topics in enumerate(self.columns)
            for row in range(len(topics))
        }
        widths = [len(self.button_text(name)) * self.char_width(8) + 16 for name in self.buttons]
        x = (WIDTH - sum(widths) - 8 * (len(widths) - 1)) / 2
        for number, width in enumerate(widths):
            found[number, -1] = pygame.Rect(round(x), 219, round(width), 17)
            x += width + 8
        return found

    def draw_world(self, world):
        world.blit(self.app.art.backdrop("factory"), (0, 0))
        self.banner(world)
        self.heading(self.t(f"game_{self.game}"), 12, midleft=(12, 11))
        draw_panel(world, TOPICS)
        for place, rect in self.rects().items():
            chosen = place == (self.column, self.row)
            if place[1] < 0:
                start = self.buttons[place[0]] == "start"
                edge = settings.ACCENT if chosen else settings.GOOD if start else settings.PANEL_EDGE
                draw_panel(world, rect, settings.PANEL_EDGE if chosen else settings.PANEL, edge)
                continue
            if chosen:
                pygame.draw.rect(world, settings.PANEL_EDGE, rect, border_radius=2)
            box = pygame.Rect(rect.x + 3, rect.y + 2, 7, 7)
            if self.columns[place[0]][place[1]].id in self.chosen:
                pygame.draw.rect(world, settings.GOOD, box, border_radius=1)
                points = [(box.x + 1, box.y + 3), (box.x + 3, box.y + 5), (box.x + 5, box.y + 1)]
                pygame.draw.lines(world, settings.PANEL_DARK, False, points)
            else:
                pygame.draw.rect(world, settings.DIM, box, 1)

    def draw_screen(self, screen):
        for column, name in enumerate(("town", "overseas")):
            if self.columns[column]:
                x = TOPICS.x + 9 + column * 224
                self.text(screen, self.t(name), 8, settings.ACCENT, midleft=(x, TOPICS.y + 9))
        for place, rect in self.rects().items():
            if place[1] < 0:
                name = self.buttons[place[0]]
                color = settings.GOOD if name == "start" else settings.TEXT
                self.text(screen, self.button_text(name), 8, color, center=rect.center)
                continue
            chapter = self.columns[place[0]][place[1]]
            here = place == (self.column, self.row)
            color = settings.TEXT if here or chapter.id in self.chosen else settings.DIM
            title = f"{chapter.number:>2} {self.pick(chapter.title)}"[:47]
            self.text(screen, title, 7, color, midleft=(rect.x + 14, rect.centery))
        if self.game in QUESTIONS:
            count = sum(len(c.drills) for c in self.topics if c.id in self.chosen)
            info = self.t("questions_in", count=count, topics=len(self.chosen))
        else:
            info = self.t("topics_of", count=len(self.chosen), all=len(self.topics))
        color = settings.BAD if self.note else settings.TEXT
        self.text(screen, self.note or info, 8, color, midright=(470, 12))
        self.footer(screen, self.t("topics_help"))


class ArcadeState(BuildingState):
    """Looks like any other building, but offers only games."""

    def __init__(self, app):
        chapter = Chapter(
            "arcade",
            99,
            "town",
            {"en": "Arcade: play what you like", "de": "Spielhalle: spiel, was du willst"},
            "",
            "factory",
            "",
            "RobotGreen",
            {
                "en": "Beep! Every game is open here. Choose one, tick your topics and play. "
                "Try the typing test as well: how fast are you?",
                "de": "Piep! Hier ist jedes Spiel offen. Wähle eins, hake deine Themen an und leg los. "
                "Probier auch den Tipptest: Wie schnell bist du?",
            },
            [],
        )
        super().__init__(app, chapter)
        self.menu.selected = 2

    board = "arcade/drill/10"

    def build(self):
        games = [name for name in GAMES if topics_for(self.app.course, name)]
        return [
            ("scores", None),
            ("heading", "typing", ""),
            ("typing", None),
            ("heading", "game_modes", ""),
            *[("mode", name) for name in MODES],
            ("heading", "mini_games", ""),
            ("game", "drill"),
            *[("game", name) for name in games],
        ]

    def done(self, entry):
        if entry[0] == "scores":
            return False
        name = "typing" if entry[0] == "typing" else entry[1]
        return f"arcade/{name}" in self.app.save["practice"]

    def name(self):
        return self.pick(self.chapter.title).split(":")[0]

    def label(self, entry):
        if entry[0] == "scores":
            return self.t("scores")
        if entry[0] == "mode":
            return self.t(f"game_{entry[1]}")
        return self.t("game_typing") if entry[0] == "typing" else super().label(entry)

    def note(self, entry):
        save, scores = self.app.save, self.app.save["scores"]
        if entry[1] == "daily":
            played = any(save.today() in tries for tries in save["daily"].values())
            return "" if played else self.t("daily_new")
        start = "typing/" if entry[0] == "typing" else f"arcade/{entry[1]}"
        best = max((rounds[0][0] for board, rounds in scores.items() if board.startswith(start)), default=0)
        if not best or entry[0] == "scores":
            return ""
        return (
            self.t("best_speed", speed=round(best)) if start == "typing/" else self.t("points", points=best)
        )

    def open(self, entry):
        from pyquest.states.typing import TypingState

        self.sound("ok")
        if entry[0] == "scores":
            from pyquest.states.scores import ScoresState

            self.app.push(ScoresState(self.app, self.board))
            return
        if entry[0] == "typing":
            self.app.push(TypingState(self.app))
            return
        if entry[0] == "mode" and entry[1] != "endless":
            self.start_mode(entry[1])
            return
        topics = topics_for(self.app.course, entry[1])
        if len(topics) > 1:
            self.app.push(TopicState(self.app, entry[1]))
        else:
            self.app.push(GAMES[entry[1]](self.app, mix(topics, entry[1], self.app.save["arcade"]["calm"])))

    def start_mode(self, name: str) -> None:
        from pyquest.states import golf, modes

        if name == "rush" and not modes.RushState.beaten(self.app):
            self.app.push(MessageState(self.app, self.t("game_rush"), self.t("rush_none")))
            return
        if name in ENDLESS:
            from pyquest.states import endless

            self.app.push(endless.ENDLESS[name](self.app))
            return
        screens = {"daily": modes.DailyState, "survival": modes.SurvivalState, "rush": modes.RushState}
        self.app.push({**screens, "golf": golf.GolfMenu}[name](self.app))
