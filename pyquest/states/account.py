"""Make an account, log in, and everything you can do with your account later."""

import re

import pygame

from pyquest import settings
from pyquest.cloud import NAME, PASSWORD
from pyquest.states.base import WIDTH, State
from pyquest.ui.entry import Entry
from pyquest.ui.menu import Menu
from pyquest.ui.panel import draw_panel

EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
PANEL = pygame.Rect(84, 20, 312, 222)
# What Firebase answers -> the text that explains it
PROBLEMS = {
    "OFFLINE": "online_offline",
    "EMAIL_EXISTS": "online_email_exists",
    "INVALID_EMAIL": "online_email_wrong",
    "INVALID_LOGIN_CREDENTIALS": "online_login_wrong",
    "EMAIL_NOT_FOUND": "online_login_wrong",
    "INVALID_PASSWORD": "online_login_wrong",
    "WEAK_PASSWORD": "online_password_short",
    "PASSWORD_DOES_NOT_MEET_REQUIREMENTS": "online_password_weak",
    "TOO_MANY_ATTEMPTS_TRY_LATER": "online_too_often",
    "QUOTA_EXCEEDED": "online_too_often",
    "RESOURCE_EXHAUSTED": "online_full",
    "USER_DISABLED": "online_disabled",
    "NAME_TAKEN": "name_taken",
    "NAME_MISSING": "online_name_missing",
}


def problem(state: State, code: str) -> str:
    """A sentence for an error code. Unknown ones are shown, so that they can be looked up."""
    if code in PROBLEMS:
        return state.t(PROBLEMS[code], count=PASSWORD)
    return state.t("online_problem", code=code)


class AccountState(State):
    """The first screen of the game. must=False: a further player, so Esc goes back to the list."""

    opaque = False
    key_repeat = True
    FIELDS = {"new": ("name", "email", "password"), "login": ("email", "password"), "name": ("name",)}
    BUTTONS = {
        "new": ("create", "have_account"),
        "login": ("log_in", "no_account", "forgot"),
        "name": ("save_name",),
    }

    def __init__(self, app, must: bool = True):
        super().__init__(app)
        self.must = must
        self.entries = {
            "name": Entry(app.save["name"] if must else "", 12),
            "email": Entry(app.account["email"] if must else "", 80),
            "password": Entry("", 80, secret=True),
        }
        self.row, self.busy, self.note, self.good, self.unreachable = 0, False, "", False, False
        self.go("login" if must and app.account["uid"] else "new")
        self.areas = {}  # row -> rectangle, for the mouse

    @property
    def rows(self) -> tuple[str, ...]:
        """The fields, then the buttons."""
        extra = ("play_offline",) if self.unreachable and self.must else ()
        return self.FIELDS[self.mode] + self.BUTTONS[self.mode] + extra

    @property
    def field(self) -> Entry | None:
        return self.entries.get(self.rows[self.row])

    # --- input -----------------------------------------------------------------
    def handle(self, event):
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            if self.must:
                self.app.quit()
            elif not self.busy:
                self.app.pop()
        elif self.busy:
            pass
        elif self.pressed(event, pygame.K_F2):
            self.change_language()
        elif self.pressed(event, pygame.K_F3):
            self.entries["password"].secret = not self.entries["password"].secret
        elif self.pressed(event, pygame.K_DOWN) or (
            self.pressed(event, pygame.K_TAB) and not self.back(event)
        ):
            self.move(1)
        elif self.pressed(event, pygame.K_UP, pygame.K_TAB):
            self.move(-1)
        elif self.is_enter(event):
            if self.field and self.row + 1 < len(self.FIELDS[self.mode]):
                self.move(1)
            else:
                self.use(self.BUTTONS[self.mode][0] if self.field else self.rows[self.row])
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            point = self.app.view.to_world(event.pos)
            for row, rect in self.areas.items():
                if rect.collidepoint(point):
                    self.row = row
                    if not self.field:
                        self.use(self.rows[row])
                    break
        elif self.field and self.field.handle(event):
            self.note = ""

    @staticmethod
    def back(event) -> bool:
        return bool(getattr(event, "mod", 0) & pygame.KMOD_SHIFT)

    def move(self, step: int) -> None:
        self.row = (self.row + step) % len(self.rows)
        self.sound("move")

    def change_language(self) -> None:
        names, options = settings.LANGUAGES, self.app.save.options
        options["language"] = names[(names.index(options["language"]) + 1) % len(names)]
        self.app.texts.language = options["language"]
        self.note = ""
        self.sound("switch")

    def go(self, mode: str) -> None:
        self.mode, self.note = mode, ""
        self.row = next((i for i, f in enumerate(self.FIELDS[mode]) if not self.entries[f].text), 0)

    def use(self, button: str) -> None:
        if button in ("have_account", "no_account"):
            self.sound("switch")
            self.go("login" if button == "have_account" else "new")
        elif button == "play_offline":
            self.sound("ok")
            self.app.cloud.offline = True
            self.app.pop()
        elif button == "forgot":
            self.forgot()
        elif not self.complaint():
            self.send(button)

    def complaint(self) -> bool:
        """Look at the fields before anything is sent. True if something is missing."""
        for number, name in enumerate(self.FIELDS[self.mode]):
            text = self.entries[name].text.strip()
            if name == "name" and not NAME.fullmatch(" ".join(text.split())):
                self.note = self.t("online_name_wrong")
            elif name == "email" and not EMAIL.fullmatch(text):
                self.note = self.t("online_email_wrong")
            elif name == "password" and len(self.entries[name].text) < (
                PASSWORD if self.mode == "new" else 1
            ):
                self.note = self.t("online_password_short", count=PASSWORD)
            else:
                continue
            self.row, self.good = number, False
            self.sound("wrong")
            return True
        return False

    def send(self, button: str) -> None:
        cloud, fresh = self.app.cloud, not self.must
        name = " ".join(self.entries["name"].text.split())
        email, password = self.entries["email"].text.strip(), self.entries["password"].text
        self.busy, self.note = True, ""
        self.sound("ok")
        if button == "create":
            cloud.register(email, password, name, fresh, self.answered)
        elif button == "log_in":
            cloud.login(email, password, fresh, self.answered)
        else:
            cloud.choose_name(name, fresh, self.answered)

    def answered(self, error: str) -> None:
        if self not in self.app.states:
            return
        self.busy = False
        if not error:
            self.sound("level")
            self.app.pop()
            return
        self.sound("wrong")
        self.unreachable = error == "OFFLINE"
        if error in ("NAME_TAKEN", "NAME_MISSING") and self.app.cloud.pending:
            self.go("name")  # the account exists; only the name is still to be found
        self.note, self.good = problem(self, error), False

    def forgot(self) -> None:
        email = self.entries["email"].text.strip()
        if not EMAIL.fullmatch(email):
            self.note, self.good, self.row = self.t("online_email_wrong"), False, 0
            self.sound("wrong")
            return
        self.busy = True

        def done(error):
            self.busy, self.good = False, not error
            self.note = problem(self, error) if error else self.t("online_mail_sent")

        self.app.cloud.send_password_mail(email, done)

    # --- drawing -----------------------------------------------------------------
    def draw_world(self, world):
        draw_panel(world, PANEL)
        title = {"new": "online_new", "login": "online_login", "name": "online_name"}[self.mode]
        self.heading(self.t(title), 13, center=(WIDTH // 2, PANEL.y + 15))
        self.areas.clear()
        fields = self.FIELDS[self.mode]
        for row, name in enumerate(self.rows):
            here = row == self.row and not self.busy
            if name in fields:
                rect = pygame.Rect(PANEL.x + 96, PANEL.y + 32 + row * 23, 204, 18)
                draw_panel(world, rect, settings.PANEL_DARK, settings.ACCENT if here else settings.PANEL_EDGE)
            else:
                top = PANEL.y + 36 + len(fields) * 23
                rect = pygame.Rect(PANEL.x + 46, top + (row - len(fields)) * 19, PANEL.w - 92, 16)
                fill = settings.PANEL_EDGE if here else settings.PANEL
                draw_panel(world, rect, fill, settings.ACCENT if here else settings.PANEL_EDGE)
            self.areas[row] = rect

    def draw_screen(self, screen):
        fields = self.FIELDS[self.mode]
        for row, name in enumerate(self.rows):
            rect = self.areas[row]
            if name in fields:
                here = row == self.row
                color = settings.TEXT if here else settings.DIM
                self.text(
                    screen, self.t(f"online_{name}_field"), 8, color, midleft=(PANEL.x + 12, rect.centery)
                )
                place = (rect.x + 7, rect.y + 2, rect.w - 12, rect.h - 4)
                entry = self.entries[name]
                if here:
                    entry.draw(self, screen, place, 8.5, "")
                else:
                    shown = "*" * len(entry.text) if entry.secret else entry.text
                    room = int((rect.w - 12) / self.char_width(8.5))
                    self.text(screen, shown[:room], 8.5, settings.TEXT, midleft=(place[0], rect.centery))
            else:
                color = settings.GOOD if name == self.BUTTONS[self.mode][0] else settings.TEXT
                self.text(screen, self.t(f"online_{name}"), 8, color, center=rect.center)
        note, color = self.note, settings.GOOD if self.good else settings.BAD
        if self.busy:
            note, color = self.t("online_wait"), settings.INFO
        elif not note:
            note = self.t("online_login_hint" if self.mode == "login" else "online_new_hint")
            color = settings.DIM
        box = (PANEL.x + 14, PANEL.bottom - 45, PANEL.w - 28, 26)
        self.rich(screen, note, box, 7.5, color)
        help_text = self.t("online_help", back=self.t("quit" if self.must else "back"))
        self.text(screen, help_text, 6.5, settings.DIM, center=(WIDTH // 2, PANEL.bottom - 9))


class ManageState(State):
    """Your account: sign out, a new password, or delete it."""

    opaque = False
    key_repeat = True
    ITEMS = ("online_sign_out", "online_new_password", "online_delete", "back")

    def __init__(self, app):
        super().__init__(app)
        self.menu, self.entry = Menu(len(self.ITEMS)), None  # entry: the password that confirms deleting
        self.busy, self.note, self.good = False, "", False

    def handle(self, event):
        if self.busy:
            return
        if self.pressed(event, pygame.K_ESCAPE):
            self.sound("back")
            if self.entry:
                self.entry, self.note = None, ""
            else:
                self.app.pop()
        elif self.entry:
            if self.is_enter(event) and self.entry.text:
                self.busy, self.note = True, ""
                self.app.cloud.delete(self.entry.clear(), self.deleted)
            else:
                self.entry.handle(event)
        elif self.menu.handle(self, event):
            self.use(self.ITEMS[self.menu.selected])

    def use(self, item: str) -> None:
        self.sound("ok")
        self.note = ""
        if item == "back":
            self.app.pop()
        elif item == "online_sign_out":
            self.app.cloud.sign_out()
            self.leave()
        elif item == "online_delete":
            self.entry = Entry("", 80, secret=True)
        else:
            self.busy = True
            self.app.cloud.send_password_mail(self.app.account["email"], self.mailed)

    def leave(self) -> None:
        """Back to the title, which asks for an account again."""
        from pyquest.states.title import TitleState

        while len(self.app.states) > 1 and not isinstance(self.app.states[-1], TitleState):
            self.app.states.pop().close()
        self.app.activate()

    def mailed(self, error: str) -> None:
        self.busy, self.good = False, not error
        self.note = problem(self, error) if error else self.t("online_mail_sent")

    def deleted(self, error: str) -> None:
        self.busy = False
        if error:
            self.note, self.good = problem(self, error), False
            self.sound("wrong")
        else:
            self.sound("ok")
            self.leave()

    def draw_world(self, world):
        draw_panel(world, (90, 56, 300, 156))
        self.heading(self.t("online_account"), 12, center=(WIDTH // 2, 72))
        self.menu.rects.clear()
        if self.entry:
            draw_panel(world, (150, 152, 180, 18), settings.PANEL_DARK, settings.BAD)
            return
        for row in range(len(self.ITEMS)):
            rect = self.menu.rects[row] = pygame.Rect(120, 102 + row * 18, 240, 16)
            if row == self.menu.selected:
                pygame.draw.rect(world, settings.PANEL_EDGE, rect, border_radius=2)

    def draw_screen(self, screen):
        self.text(screen, self.app.account["email"][:48], 8, settings.DIM, center=(WIDTH // 2, 88))
        if self.entry:
            self.rich(screen, self.t("online_delete_text"), (104, 100, 272, 50), 8)
            self.entry.draw(self, screen, (157, 154, 168, 14), 8.5, "")
        for row, rect in self.menu.rects.items():
            item = self.ITEMS[row]
            color = settings.BAD if item == "online_delete" else settings.TEXT
            self.text(screen, self.t(item), 9, color, center=rect.center)
        note, color = self.note, settings.GOOD if self.good else settings.BAD
        if self.busy:
            note, color = self.t("online_wait"), settings.INFO
        elif not note and self.entry:
            note, color = self.t("online_delete_help"), settings.DIM
        self.rich(screen, note, (104, 180, 272, 28), 7.5, color)
