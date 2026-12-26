"""Three mini-games without an end: Type Sorter, Weight Rack and Slice Shooter."""

import random

from pyquest import settings
from pyquest.games import endless
from pyquest.states.arcade import mix
from pyquest.states.modes import Stages
from pyquest.states.play import SliceState, SorterState, WeightState
from pyquest.ui.panel import draw_bar


class EndlessGame(Stages):
    """A mini-game with made-up tasks. Every stage is a little faster, until the top speed."""

    game = home = ""  # the game it comes from, and the building of that game
    make = None  # a function of pyquest.games.endless: (dice, stage) -> task
    rounds = None  # the rules
    SECONDS = 40  # for one task in the first stage
    FASTEST = 0.4

    def __init__(self, app):
        calm = app.save["arcade"]["calm"]
        super().__init__(app, mix([app.course.by_id[self.home]], self.game, calm))
        self.left = 1.0

    @property
    def lesson_name(self):
        return self.game

    def source(self):
        dice = random.Random(self.seed)
        return lambda number: type(self).make(dice, number // self.STAGE + 1)

    @property
    def pace(self) -> float:
        """The share of the time that is left in this stage. Calm keeps the speed of the first one."""
        return 1.0 if self.calm else max(self.FASTEST, 0.9 ** (self.stage - 1))

    def begin_round(self):
        if self.coach:
            super().begin_round()
            return
        self.news = 0.0
        self.round = self.rounds(self.source())
        self.next_task()

    def next_task(self):
        super().next_task()
        self.left = 1.0

    def play_update(self, dt):
        super().play_update(dt)
        if not (self.coach or self.feedback or self.calm or self.phase != "play"):
            self.left -= dt / (self.SECONDS * self.pace)
            if self.left <= 0:
                self.left = 0.0
                self.submit()  # what is there when the time is up counts

    def submit(self) -> None:
        """Take the answer as it is."""

    def rules_text(self):
        return "\n".join(f"- {self.t(f'stages_rule_{n}', count=self.STAGE)}" for n in (1, 2, 3))

    def play_world(self, world):
        super().play_world(world)
        if not self.coach:
            draw_bar(world, (330, 10, 140, 6), self.round.index % self.STAGE / self.STAGE, settings.ACCENT)
            if not self.calm and self.SECONDS:
                color = settings.BAD if self.left < 0.3 else settings.INFO
                draw_bar(world, (330, 19, 140, 4), self.left, color)

    def reward(self):
        return self.app.save.finish("practice", f"arcade/{self.name}", self.xp)


class EndlessWeightState(EndlessGame, WeightState):
    name, board, game, home = "endless_weight", "arcade/endless_weight", "weight", "gym"
    make, rounds = endless.expression, endless.EndlessWeight

    def submit(self):
        self.lift_bar()


class EndlessSliceState(EndlessGame, SliceState):
    name, board, game, home = "endless_slice", "arcade/endless_slice", "slice", "market"
    make, rounds, SECONDS = endless.cut, endless.EndlessSlices, 25

    def submit(self):
        self.shoot()


class EndlessSorterState(EndlessGame, SorterState):
    """Here the speed of the fall is the time."""

    name, board, game, home = "endless_sorter", "arcade/endless_sorter", "sorter", "school"
    make, SECONDS, STAGE = endless.value, 0, 8
    SPEED = 0.16

    def begin_round(self):
        if self.coach:
            SorterState.begin_round(self)
            return
        self.news = 0.0
        self.round = endless.EndlessSorter(self.source(), self.SPEED * (0.6 if self.calm else 1))

    def play_update(self, dt):
        before = self.stage
        SorterState.play_update(self, dt)
        self.news = max(0.0, self.news - dt)
        if not self.coach and self.stage > before:
            self.round.speed = self.SPEED / self.pace * (0.6 if self.calm else 1)
            self.announce()


ENDLESS = {game.name: game for game in (EndlessSorterState, EndlessWeightState, EndlessSliceState)}
