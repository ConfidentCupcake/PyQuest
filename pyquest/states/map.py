"""Walking around on a map. Town, Harbour and Island are the same screen with different map files."""

import ast
import math
import subprocess

import pygame

from pyquest import looks, settings
from pyquest.content import MASTER
from pyquest.runner.python import command, find_python
from pyquest.states.base import HEIGHT, WIDTH, State
from pyquest.states.story import StoryState
from pyquest.states.town import GOLD, Town
from pyquest.story import next_scene
from pyquest.tiled import Place, T, TileMap
from pyquest.ui.panel import draw_bar, draw_panel

SPEED = 95  # canvas pixels per second
REACH = 15  # how close to a door you must stand
WINDOWS = {("town", 84), ("town", 88), ("town", 125), ("farm", 128)}
TINT = {"town": (255, 232, 238), "harbour": (255, 226, 206), "island": (255, 244, 214)}
MUSIC = {"island": "town"}  # the other maps have a track of their own
NIGHT = (92, 88, 130)
KEYS = {
    "left": (pygame.K_LEFT, pygame.K_a),
    "right": (pygame.K_RIGHT, pygame.K_d),
    "up": (pygame.K_UP, pygame.K_w),
    "down": (pygame.K_DOWN, pygame.K_s),
}


class MapState(State):
    has_glossary = True

    def __init__(self, app, name: str | None = None):
        super().__init__(app)
        self.name = name or app.save["map"]
        app.save["map"] = self.name
        self.music = MUSIC.get(self.name, self.name)
        self.map = TileMap(self.name)
        x, y = app.save["position"].get(self.name) or self.map.start
        if self.map.is_blocked(x, y):
            x, y = self.map.start
        self.x, self.y, self.facing, self.step = float(x), float(y), "down", 0.0
        self.held = []
        self.time = 0.0
        size = (self.map.width * T, self.map.height * T)
        self.picture = pygame.Surface(size)
        self.map.paint(app.art, self.map.ground, self.picture)
        self.things = pygame.Surface(size, pygame.SRCALPHA)
        self.map.paint(app.art, self.map.things, self.things)
        self.picture.blit(self.things, (0, 0))
        self.picture.fill(TINT[self.name], special_flags=pygame.BLEND_RGB_MULT)
        self.dark, self.lights, self.roof = {}, {}, {}
        for place in self.map.places:
            if place.kind == "door":
                self.prepare(place)
        self.walkers, self.town = [], Town(self)
        self.note, self.note_time = "", 0.0

    def enter(self):
        self.held.clear()
        self.own_game = self.find_own_game()
        self.town.look()
        self.invite()
        self.look_for_outfits()
        scene = next_scene(self.app.course, self.app.save, self.name)
        if scene:
            self.app.push(StoryState(self.app, scene))

    def invite(self) -> None:
        """The people whose quests can be solved now stand near their building."""
        places = self.map.places
        places[:] = [place for place in places if place.kind != "quest"]
        doors = {place.name: place for place in places if place.kind == "door"}
        for quest in self.app.course.quests_on(self.name, self.app.save):
            door = doors[quest.quest["at"]]
            spots = [(door.x + dx, door.y + dy) for dy in (4, 12, 0) for dx in (34, -40, 44, 28)]
            x, y = next((spot for spot in spots if not self.map.is_blocked(*spot)), (door.x, door.y + 12))
            places.append(Place(quest.id, "quest", x, y, pygame.Rect(0, 0, 0, 0)))

    def look_for_outfits(self) -> None:
        """Say when there is a new outfit. The first ones and those of an old save are not news."""
        save, names = self.app.save, looks.unlocked(self.app.course, self.app.save)
        fresh = [name for name in names if name not in save["looks"] and name not in looks.FIRST]
        if fresh and not save.options["free_play"]:
            self.note, self.note_time = self.t("look_new", name=self.t(f"look_{fresh[-1]}")), 6.0
            save["looks"] += fresh
            self.sound("level")

    def find_own_game(self) -> tuple | None:
        """The file and the title of the player's game from the Shipyard, once its checks have passed."""
        path = self.app.project_dir / "shipyard" / "own_game" / "game.py"
        if "own_game" not in self.app.save["projects"] or not path.exists():
            return None
        title = path.parent.name
        try:
            for node in ast.parse(path.read_text(encoding="utf-8")).body:
                if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "TITLE":
                    title = str(ast.literal_eval(node.value))
        except (OSError, ValueError, SyntaxError):
            pass  # unfinished changes: the ship keeps a simple name
        return path, title[:28]

    def close(self):
        self.remember()

    def remember(self) -> None:
        self.app.save["position"][self.name] = [round(self.x), round(self.y)]
        self.app.save.write()

    def building(self, place, lit: bool = False) -> pygame.Surface:
        """The picture of one building alone, whether it is made of tiles or of one image."""
        if place.image:
            return self.app.art.landmark(place.image, lit)
        return self.things.subsurface(place.area.clip(self.things.get_rect()))

    def prepare(self, place) -> None:
        """A dark copy of the building, and the windows that light up once the chapter is finished."""
        dark = self.building(place).copy()
        dark.fill((*NIGHT, 255), special_flags=pygame.BLEND_RGBA_MULT)
        self.dark[place.name] = dark
        # The sign hangs on the roof: below the first pixel of the building in the column above the door.
        column = min(dark.get_width() - 1, round(place.x) - place.area.x)
        top = next((y for y in range(dark.get_height()) if dark.get_at((column, y)).a), 0)
        self.roof[place.name] = top + (6 if place.image else 14)
        area, lights = place.area, []
        for row in range(area.top // T, area.bottom // T):
            for column in range(area.left // T, area.right // T):
                gid = self.map.things[row * self.map.width + column]
                if gid and self.map.tile(gid) in WINDOWS:
                    lights.append((column * T + 4, row * T + 4, 8, 8))
        self.lights[place.name] = lights

    # --- input --------------------------------------------------------------
    def handle(self, event):
        if event.type in (pygame.KEYDOWN, pygame.KEYUP):
            for direction, keys in KEYS.items():
                if event.key in keys:
                    if direction in self.held:
                        self.held.remove(direction)
                    if event.type == pygame.KEYDOWN:
                        self.held.append(direction)
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            self.app.pop()
        elif self.pressed(event, pygame.K_TAB):
            from pyquest.states.progress import ProgressState

            self.app.push(ProgressState(self.app))
        elif self.pressed(event, pygame.K_c):
            from pyquest.states.looks import LooksState

            self.sound("open")
            self.app.push(LooksState(self.app))
        elif self.is_enter(event) and self.near():
            self.use(self.near())

    def near(self):
        """The place in front of the player, or None."""
        spots = [
            (math.hypot(p.x - self.x, p.y - self.y), p)
            for p in self.map.places
            if p.kind != "picture" and (p.kind != "berth" or self.own_game)
        ]
        distance, place = min(spots, key=lambda spot: spot[0])
        return place if distance <= REACH else None

    def use(self, place) -> None:
        from pyquest.states.building import BuildingState

        app, course, save = self.app, self.app.course, self.app.save
        self.remember()
        if place.kind == "ferry":
            goal = self.goal(place)
            if course.map_open(goal, save):
                from pyquest.states.ferry import FerryState

                self.sound("open")
                app.replace(FerryState(app, goal))
            else:
                self.sound("wrong")
        elif place.kind == "berth":
            self.sound("open")
            path = self.own_game[0]
            subprocess.Popen(
                command(find_python(save.options["python"]), path),
                cwd=path.parent,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        elif place.kind == "quest":
            from pyquest.states.project import ProjectState

            self.sound("open")
            app.push(ProjectState(app, self.quest(place)))
        elif place.kind == "fair":
            from pyquest.states.drill import ReviewState

            if not self.fair_open():
                self.sound("wrong")
            elif save.due or save.missed:
                app.push(ReviewState(app))
            else:
                self.message("fair", "fair_empty")
        elif place.kind == "arcade":
            from pyquest.states.arcade import ArcadeState

            self.sound("open")
            app.push(ArcadeState(app))
        elif place.kind == "plot":
            from pyquest.states.project import plot_state

            if self.plot_open():
                app.push(plot_state(app))
            else:
                self.sound("wrong")
        else:
            chapter = course.by_id[place.name]
            if course.is_open(chapter, save):
                self.sound("open")
                app.push(BuildingState(app, chapter))
            else:
                from pyquest.states.drill import BossState

                app.push(BossState(app, course.before(chapter), unlocks=chapter))

    def goal(self, place) -> str:
        """Where a ferry goes."""
        if place.name == "island_ferry":
            return "island"
        return "town" if self.name == "harbour" else "harbour"

    def quest(self, place):
        return next(quest for quest in self.app.course.quests if quest.id == place.name)

    def message(self, title: str, text: str) -> None:
        from pyquest.states.message import MessageState

        self.app.push(MessageState(self.app, self.t(title).split(":")[0], self.t(text)))

    def fair_open(self) -> bool:
        gym = self.app.course.on_map("town")[1]
        return self.app.save.options["free_play"] or self.app.course.finished(gym, self.app.save)

    def plot_open(self) -> bool:
        bank = self.app.course.on_map("town")[4]
        return self.app.save.options["free_play"] or self.app.course.finished(bank, self.app.save)

    def label(self, place) -> tuple[str, str]:
        """The two lines that are shown while you stand at a place."""
        course, save = self.app.course, self.app.save
        if place.kind == "ferry":
            goal = self.goal(place)
            text = "take_ferry" if course.map_open(goal, save) else f"{goal}_closed"
            return self.t(goal), self.t(text)
        if place.kind == "quest":
            quest = self.quest(place)
            if quest.id in save["quests"]:
                return self.pick(quest.title), self.t("quest_done")
            return self.pick(quest.title), self.t("quest_open", ask=self.pick(quest.quest["ask"]))
        if place.kind == "berth":
            return self.own_game[1], self.t("play_own")
        if place.kind == "fair":
            return self.t("fair"), self.t("enter_building" if self.fair_open() else "fair_closed")
        if place.kind == "arcade":
            return self.t("arcade"), self.t("enter_building")
        if place.kind == "plot":
            return self.t("plot"), self.t("enter_building" if self.plot_open() else "plot_closed")
        chapter = course.by_id[place.name]
        title = f"{chapter.number}  {self.pick(chapter.title)}"
        if not course.is_open(chapter, save):
            before = self.pick(course.before(chapter).title).split(":")[0]
            return title, self.t("skip_offer", title=before)
        if chapter.after:
            best = self.pick(course.by_id[chapter.after].title).split(":")[0]
            return title, f"{self.t('enter_building')}    {self.t('best_after', title=best)}"
        stage = self.town.stages.get(chapter.id)
        if stage == "mastered":
            return f"{title}  ({self.t('mastered')})", self.t("enter_building")
        if stage == "finished":
            return title, self.t("master_hint", count=MASTER)
        return title, self.t("enter_building")

    # --- movement -----------------------------------------------------------
    def update(self, dt):
        self.time += dt
        self.note_time = max(0.0, self.note_time - dt)
        self.town.update(dt)
        if self.held:
            self.facing = self.held[-1]
            dx = ("right" in self.held) - ("left" in self.held)
            dy = ("down" in self.held) - ("up" in self.held)
            length = SPEED * dt / (math.hypot(dx, dy) or 1)
            if not self.hits(self.x + dx * length, self.y):
                self.x += dx * length
            if not self.hits(self.x, self.y + dy * length):
                self.y += dy * length
            self.step += dt * 8 * bool(dx or dy)
        else:
            self.step = 0
        for walker in self.walkers:
            walker["x"] += walker["dir"] * 22 * dt
            if self.map.is_blocked(walker["x"] + walker["dir"] * 10, walker["y"]):
                walker["dir"] *= -1

    def hits(self, x: float, y: float) -> bool:
        """The player's feet are a box 10 pixels wide and 5 high."""
        return any(self.map.is_blocked(x + dx, y + dy) for dx in (-5, 4) for dy in (-5, -1))

    # --- drawing ------------------------------------------------------------
    @property
    def camera(self) -> tuple[int, int]:
        return (
            round(max(0, min(self.map.width * T - WIDTH, self.x - WIDTH / 2))),
            round(max(0, min(self.map.height * T - HEIGHT, self.y - HEIGHT / 2))),
        )

    def draw_world(self, world):
        art, course, save, (cx, cy) = self.app.art, self.app.course, self.app.save, self.camera
        world.blit(self.picture, (-cx, -cy))
        self.town.draw_ground(world, cx, cy)
        actors = [(self.y, art.character(self.app.hero, self.facing, self.step), self.x)]
        for walker in self.walkers:
            facing = "right" if walker["dir"] > 0 else "left"
            actors.append((walker["y"], art.character(walker["name"], facing, self.time * 5), walker["x"]))
        for place in self.map.places:
            if place.kind == "door":
                self.draw_building(world, place, cx, cy)
            elif place.kind == "quest":
                person = self.quest(place).quest["person"]
                actors.append((place.y, art.character(person, "down"), place.x))
            elif place.image and (place.kind != "berth" or self.own_game):
                picture = art.landmark(place.image)
                bob = round(math.sin(self.time * 1.5) * 1.5) if place.kind in ("ferry", "berth") else 0
                world.blit(
                    picture,
                    picture.get_rect(midbottom=(place.area.centerx - cx, place.area.bottom - cy + bob)),
                )
        for y, image, x in sorted(actors, key=lambda actor: actor[0]):
            pygame.draw.ellipse(world, (40, 34, 50), (x - cx - 6, y - cy - 3, 12, 5))
            world.blit(image, (round(x) - cx - 8, round(y) - cy - 15))
        self.draw_signs(world, cx, cy)
        self.town.draw_night(world, cx, cy)
        self.town.draw_party(world)
        place = self.near()
        if place:
            draw_panel(world, (60, HEIGHT - 50, 360, 34))
            bounce = abs(math.sin(self.time * 5)) * 3
            pygame.draw.polygon(
                world,
                settings.ACCENT,
                [
                    (place.x - cx - 4, place.y - cy - 34 - bounce),
                    (place.x - cx + 4, place.y - cy - 34 - bounce),
                    (place.x - cx, place.y - cy - 29 - bounce),
                ],
            )
        draw_panel(world, (4, 4, 118, 24))
        level = save.level
        base = sum(100 + 50 * i for i in range(level - 1))
        draw_bar(world, (10, 18, 88, 5), (save["xp"] - base) / (50 + 50 * level))
        world.blit(art.icon("town:107" if course.share_done(self.name, save) < 1 else "GoldCup"), (103, 7))

    def draw_signs(self, world, cx: int, cy: int) -> None:
        """A bubble above everybody who asks for a program: "!", or a tick when it is done."""
        for place in self.map.places:
            if place.kind != "quest":
                continue
            x, y = round(place.x - cx), round(place.y - cy - 24)
            if place.name in self.app.save["quests"]:
                points = [(x - 3, y), (x - 1, y + 2), (x + 3, y - 3)]
                pygame.draw.lines(world, settings.GOOD, False, points, 2)
                continue
            y -= round(abs(math.sin(self.time * 3)) * 2)
            pygame.draw.rect(world, (250, 250, 250), (x - 5, y - 7, 10, 11), border_radius=3)
            pygame.draw.polygon(world, (250, 250, 250), [(x - 2, y + 3), (x + 2, y + 3), (x, y + 6)])
            pygame.draw.rect(world, settings.BAD, (x - 1, y - 5, 2, 5))
            pygame.draw.rect(world, settings.BAD, (x - 1, y + 1, 2, 2))

    def draw_building(self, world, place, cx: int, cy: int) -> None:
        art, course, save = self.app.art, self.app.course, self.app.save
        if place.area.right < cx or place.area.left > cx + WIDTH:
            return
        chapter = course.by_id.get(place.name)
        if chapter is None:
            return
        spot = (place.area.x - cx, place.area.y - cy)
        is_open, finished = course.is_open(chapter, save), course.finished(chapter, save)
        if not is_open:
            world.blit(self.dark[place.name], spot)
        elif place.image:
            world.blit(self.building(place, lit=finished), spot)
        if finished:
            for x, y, w, h in self.lights[place.name]:
                glow = (255, 226, 120) if (self.time + x) % 3 > 0.2 else (255, 206, 90)
                pygame.draw.rect(world, glow, (x - cx, y - cy, w, h))
            self.town.draw_flag(world, place.x - cx + 14, spot[1] + self.roof[place.name] + 2, place.name)
        icon = art.icon(chapter.icon)
        sign = pygame.Rect(0, 0, icon.get_width() + 6, icon.get_height() + 6)
        sign.midbottom = (place.x - cx, place.area.y - cy + self.roof[place.name])
        fill = settings.PANEL if is_open else settings.PANEL_DARK
        edge = settings.ACCENT if finished else settings.PANEL_EDGE
        if self.town.stages.get(place.name) == "mastered":
            fill, edge = GOLD, (255, 240, 190)
        draw_panel(world, sign, fill, edge)
        world.blit(icon, icon.get_rect(center=sign.center))

    def draw_screen(self, screen):
        save = self.app.save
        self.text(
            screen,
            f"{self.t('level', level=save.level)}   {save['xp']} XP",
            7,
            settings.TEXT,
            midleft=(10, 12),
        )
        if self.town.party:
            self.strip(screen, self.t("party_title"), 60, 14, settings.ACCENT)
        elif self.note_time:
            self.strip(screen, self.note, 40, 8, settings.ACCENT)
        if self.own_game:
            ship = next((p for p in self.map.places if p.kind == "berth"), None)
            x, y = (ship.area.centerx, ship.area.bottom + 6) if ship else (0, 0)
            if ship and 0 < x - self.camera[0] < WIDTH and y - self.camera[1] < HEIGHT - 16:
                self.strip(
                    screen, self.own_game[1], y - self.camera[1], 7, settings.ACCENT, x - self.camera[0]
                )
        place = self.near()
        if place:
            title, line = self.label(place)
            self.text(screen, title, 9, settings.ACCENT, center=(WIDTH // 2, HEIGHT - 40))
            self.text(screen, line, 7.5, settings.TEXT, center=(WIDTH // 2, HEIGHT - 26))
        self.footer(screen, self.t("map_help"))
