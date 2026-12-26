"""The window, the main loop and the stack of screens."""

import pygame

from pyquest import settings
from pyquest.art import Art
from pyquest.audio import Audio
from pyquest.cloud import Cloud
from pyquest.content import Course
from pyquest.firebase import load_config
from pyquest.glossary import Glossary
from pyquest.i18n import Texts
from pyquest.players import FIRST, Players
from pyquest.save import Save
from pyquest.ui.fonts import Fonts
from pyquest.ui.text import screen_heading
from pyquest.ui.view import View


class App:
    """Owns the window and runs the main loop. The top state on the stack is the active screen."""

    def __init__(self, save: Save | None = None, project_dir=None, players=None, online: dict | None = None):
        """Without arguments, the player who played last goes on. Tests bring their own save.

        online holds the settings of the Firebase project; an empty dictionary means: no accounts.
        """
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        self.screen = pygame.display.set_mode(settings.WINDOW_SIZE, pygame.RESIZABLE)
        self.world = pygame.Surface(settings.WORLD_SIZE)  # the pixel canvas
        self.overlay = pygame.Surface(settings.WORLD_SIZE, pygame.SRCALPHA)
        self.view = View(self.screen.get_size())
        self.fonts = Fonts()
        self.fullscreen = False
        self.clock = pygame.time.Clock()
        self.states, self.headings = [], []
        self.running = False
        self.time = 0.0  # drives all idle animations
        self.players = players or Players(None if save else settings.USER_DIR)
        self.player = FIRST if save else self.players.current
        self.save = save or self.players.save(self.player)
        folder = settings.PROJECT_DIR if save else self.players.projects(self.player)
        self.project_dir = project_dir or folder
        self.account = self.players.account(self.player)
        if online is None:
            online = {} if save else load_config()
        self.cloud = Cloud(self, online)
        self.texts = Texts(self.save.options["language"])
        self.audio = Audio(self.save.options)
        self.art = Art()
        self.course = Course()
        self.glossary = Glossary()

    # --- the players --------------------------------------------------------
    def switch_player(self, player: str) -> None:
        """Somebody else goes on with their own progress, projects and settings."""
        self.save.write()
        self.players.choose(player)
        self.player, self.save = player, self.players.save(player)
        self.project_dir = self.players.projects(player)
        self.account = self.players.account(player)
        self.cloud.boards.clear()
        self.texts.language = self.save.options["language"]
        self.audio.options = self.save.options
        self.audio.apply_volume()

    def player_name(self, player: str, data: dict) -> str:
        return data["name"] or self.texts.t("player_number", number=player)

    @property
    def hero(self) -> str:
        """The name of the picture of your character."""
        return self.save["look"] or "Boy"

    def everyone(self) -> list[tuple[str, bool, dict]]:
        """All players as (name, is it the one who plays now, save data)."""
        found = []
        for player in self.players.ids():
            me = player == self.player
            data = self.save.data if me else self.players.data(player)
            if data:
                found.append((self.player_name(player, data), me, data))
        return found

    # --- the stack ---------------------------------------------------------
    def push(self, state) -> None:
        """Show a new screen on top. The one below waits until it is on top again."""
        self.states.append(state)
        self.activate()

    def pop(self) -> None:
        """Close the top screen. Closing the last one ends the game."""
        self.states.pop().close()
        if self.states:
            self.activate()
        else:
            self.running = False

    def replace(self, state) -> None:
        """Close the top screen and show another one in its place."""
        self.states.pop().close()
        self.push(state)

    def activate(self) -> None:
        top = self.states[-1]
        if top.key_repeat:
            pygame.key.set_repeat(350, 35)
        else:
            pygame.key.set_repeat()
        self.audio.music(top.music)
        top.enter()

    def quit(self) -> None:
        self.running = False

    def look_up(self) -> None:
        """F8: the glossary, unless this screen is just asking a question."""
        from pyquest.states.glossary import GlossaryState

        if not self.states:
            return
        top = self.states[-1]
        if isinstance(top, GlossaryState):
            self.pop()
        elif top.has_glossary:
            self.audio.play("open")
            self.push(GlossaryState(self, top.glossary_words()))

    # --- the window --------------------------------------------------------
    def toggle_fullscreen(self) -> None:
        """Switch between the whole monitor and a normal window."""
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(settings.WINDOW_SIZE, pygame.RESIZABLE)

    # --- the loop ----------------------------------------------------------
    def frame(self, events: list, dt: float) -> None:
        """One frame: events, update, draw. run() calls it; tests call it directly."""
        dt = min(dt, settings.MAX_FRAME_TIME)
        self.time += dt
        self.cloud.update(dt)
        for event in events:
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.toggle_fullscreen()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F8:
                self.look_up()
            elif self.states:
                self.states[-1].handle(event)
        if self.states:
            self.states[-1].update(dt)
        if self.states:
            self.draw()

    def draw(self) -> None:
        """The topmost opaque screen, then every overlay above it. Each has a pixel and a text layer."""
        self.view = View(self.screen.get_size())
        first = max((i for i, state in enumerate(self.states) if state.opaque), default=0)
        self.screen.fill(settings.BARS)
        for number, state in enumerate(self.states[first:]):
            layer = self.world if number == 0 else self.overlay
            if number:
                layer.fill((0, 0, 0, 150))
            self.headings.clear()
            state.draw_world(layer)
            self.screen.blit(pygame.transform.scale_by(layer, self.view.scale), self.view.rect)
            for text, size, color, position in self.headings:
                screen_heading(self.screen, self.view, self.fonts, text, size, color, **position)
            state.draw_screen(self.screen)

    def run(self, first_state) -> None:
        """Show first_state and loop until the game ends, then close the window."""
        self.push(first_state)
        self.running = True
        while self.running:
            dt = self.clock.tick(settings.FPS) / 1000
            self.frame(pygame.event.get(), dt)
            pygame.display.flip()
        for state in reversed(self.states):
            state.close()
        self.save.write()
        pygame.quit()
        self.cloud.finish()
