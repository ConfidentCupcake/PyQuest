"""Who is playing? Every player has their own progress, projects, settings and high scores."""

import pygame

from pyquest import settings
from pyquest.save import Save
from pyquest.states.base import WIDTH, State
from pyquest.ui.entry import Entry
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel

SHOWN = 8  # rows of the list


class NameState(State):
    """Asks for a name. player=None makes a new player."""

    opaque = False
    key_repeat = True
    LONGEST = 12

    def __init__(self, app, player: str | None, then=None):
        super().__init__(app)
        self.player, self.then, self.note, self.busy = player, then, "", False
        self.entry = Entry(app.save["name"] if player == app.player else "", self.LONGEST)

    def handle(self, event):
        if self.busy:
            return
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.is_enter(event):
            self.confirm()
        elif self.entry.handle(event):
            self.note = ""

    def confirm(self) -> None:
        app, name = self.app, " ".join(self.entry.text.split())
        others = [
            app.player_name(player, app.players.data(player) or {"name": ""})
            for player in app.players.ids()
            if player not in (self.player, app.player)
        ]
        if self.player != app.player:
            others.append(app.player_name(app.player, app.save.data))
        if app.cloud.signed_in and self.player == app.player:
            self.rename_online(name)
            return
        if not name or name.casefold() in map(str.casefold, others):
            self.note = self.t("name_taken" if name else "name_empty")
            self.sound("wrong")
            return
        if self.player is None:
            app.switch_player(app.players.add(name, app.save.options))
        else:
            app.save["name"] = name
            app.save.write()
        self.finish()

    def finish(self) -> None:
        self.sound("ok")
        self.app.pop()
        if self.then:
            self.then()

    def rename_online(self, name: str) -> None:
        """The name of an account has to be free everywhere, not only on this computer."""
        from pyquest.cloud import NAME
        from pyquest.states.account import problem

        def done(error):
            self.busy = False
            if error:
                self.note = problem(self, error)
                self.sound("wrong")
            elif self in self.app.states:
                self.finish()

        if not NAME.fullmatch(name):
            self.note = self.t("online_name_wrong")
            self.sound("wrong")
            return
        self.busy = True
        self.app.cloud.rename(name, done)

    def draw_world(self, world):
        draw_panel(world, (110, 90, 260, 84))
        self.heading(self.t("who_plays"), 12, center=(WIDTH // 2, 106))
        draw_panel(world, (160, 122, 160, 18), settings.PANEL_DARK, settings.ACCENT)

    def draw_screen(self, screen):
        self.entry.draw(self, screen, (168, 124, 146, 14), 9, "")
        note = self.t("online_wait") if self.busy else self.note or self.t("name_help")
        color = settings.BAD if self.note else settings.DIM
        self.text(screen, note, 7, color, center=(WIDTH // 2, 158))


class PlayersState(State):
    """The list of all players on this computer."""

    opaque = False
    key_repeat = True

    def enter(self):
        app = self.app
        self.players = []
        for player in app.players.ids():
            data = app.save.data if player == app.player else app.players.data(player)
            if data:
                level = self.t("level", level=Save.level_for(data["xp"]))
                self.players.append((player, app.player_name(player, data), f"{level}   {data['xp']} XP"))
        place = next(i for i, entry in enumerate(self.players) if entry[0] == app.player)
        self.extra = ["new_player"] + ["online_row"] * app.cloud.signed_in  # the rows below the names
        self.menu = Menu(len(self.players) + len(self.extra), selected=place)

    def handle(self, event):
        app = self.app
        if self.menu.handle(self, event):
            if self.menu.selected >= len(self.players):
                self.sound("ok")
                self.use(self.extra[self.menu.selected - len(self.players)])
            else:
                self.choose()
                app.pop()
        elif self.pressed(event, pygame.K_F2) and self.menu.selected < len(self.players):
            self.choose()
            app.push(NameState(app, app.player))
        elif self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            app.pop()

    def use(self, row: str) -> None:
        from pyquest.states.account import AccountState, ManageState

        app = self.app
        if row == "online_row":
            app.push(ManageState(app))
        else:  # with accounts, every player needs one
            app.push(AccountState(app, must=False) if app.cloud.enabled else NameState(app, None))

    def choose(self) -> None:
        player = self.players[self.menu.selected][0]
        if player != self.app.player:
            self.app.switch_player(player)
        self.sound("ok")

    @property
    def first(self) -> int:
        """The first visible row."""
        return max(0, self.menu.selected - SHOWN + 1)

    def draw_world(self, world):
        draw_panel(world, (90, 36, 300, 196))
        self.heading(self.t("players"), 12, center=(WIDTH // 2, 52))
        self.menu.rects.clear()
        for row in range(self.first, min(self.menu.count, self.first + SHOWN)):
            rect = self.menu.rects[row] = pygame.Rect(102, 66 + (row - self.first) * 18, 276, 16)
            if row == self.menu.selected:
                pygame.draw.rect(world, settings.PANEL_EDGE, rect, border_radius=2)

    def draw_screen(self, screen):
        for row, rect in self.menu.rects.items():
            if row >= len(self.players):
                name = self.extra[row - len(self.players)]
                text = self.t(name, email=self.app.account["email"])[:44]
                color = settings.GOOD if name == "new_player" else settings.INFO
                self.text(screen, text, 9, color, midleft=(rect.x + 8, rect.centery))
                continue
            player, name, info = self.players[row]
            color = settings.ACCENT if player == self.app.player else settings.TEXT
            self.text(screen, name, 9, color, midleft=(rect.x + 8, rect.centery))
            color = settings.TEXT if row == self.menu.selected else settings.DIM
            self.text(screen, info, 8, color, midright=(rect.right - 8, rect.centery))
        self.text(screen, self.t("players_help"), 7, settings.DIM, center=(WIDTH // 2, 221))
