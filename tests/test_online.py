"""Accounts and online high scores, against a stand-in for Firebase."""

import json
import time

import pygame
import pytest
from fake_firebase import FakeFirebase
from helpers import press, type_text

from pyquest.app import App
from pyquest.cloud import Account
from pyquest.firebase import load_config, pack, unpack
from pyquest.players import Players
from pyquest.states.account import PROBLEMS, AccountState, ManageState
from pyquest.states.looks import LooksState
from pyquest.states.map import MapState
from pyquest.states.players import NameState, PlayersState
from pyquest.states.scores import ScoresState
from pyquest.states.story import StoryState
from pyquest.states.title import TitleState
from pyquest.ui.rich import measure


@pytest.fixture
def server():
    fake = FakeFirebase()
    yield fake
    fake.close()


@pytest.fixture
def start(server, tmp_path):
    """start("a") is a game on a computer called a. Calling it again starts the game once more."""
    games = []

    def make(computer: str = "a") -> App:
        game = App(players=Players(tmp_path / computer), online=server.config)
        game.running = True
        games.append(game)
        game.push(TitleState(game))
        return game

    yield make
    for game in games:
        while game.states:
            game.states.pop().close()
    pygame.quit()


def settle(app, condition=None, seconds: float = 8.0) -> None:
    """Let the game run until all answers have come."""
    end = time.monotonic() + seconds
    while app.cloud.open or (condition and not condition()):
        assert time.monotonic() < end, "no answer"
        app.frame([], 0.016)
        time.sleep(0.002)


def fill(app, *texts) -> None:
    for text in texts:
        type_text(app, text)
        press(app, pygame.K_RETURN)
    settle(app)


def sign_up(app, name="Mia", email="mia@example.com", password="secret-12") -> None:
    fill(app, name, email, password)
    assert not isinstance(app.states[-1], AccountState), app.states[-1].note


def sync(app) -> None:
    app.cloud.wait = 0
    app.frame([], 0.016)
    settle(app)


def lines(server, board: str) -> dict:
    """An online board as {name: points}."""
    found = {}
    for path, fields in server.docs.items():
        if f"/boards/{board.replace('/', ':')}/entries/" in path:
            data = unpack({"mapValue": {"fields": fields}})
            found[data["name"]] = data["points"]
    return found


# --- without a project -------------------------------------------------------------------
def test_without_a_project_nobody_is_asked(app, tmp_path):
    assert load_config(tmp_path / "missing.json") == {}
    (tmp_path / "empty.json").write_text('{"apiKey": "", "projectId": ""}', encoding="utf-8")
    assert load_config(tmp_path / "empty.json") == {}
    app.push(TitleState(app))
    assert isinstance(app.states[-1], TitleState) and not app.cloud.signed_in


def test_values_survive_the_way_to_the_database():
    data = {"name": "Jürgen", "points": 61.4, "all": 10, "info": {"right": 9, "deep": {}}, "yes": True}
    assert unpack(pack(data)) == data


# --- the first screen -----------------------------------------------------------------------
def test_the_game_starts_with_an_account(server, start, tmp_path):
    app = start()
    assert isinstance(app.states[-1], AccountState)
    app.save["xp"] = 120
    sign_up(app)
    assert isinstance(app.states[-1], TitleState)
    assert app.save["name"] == "Mia" and app.save["xp"] == 120  # the progress from before stays
    press(app, pygame.K_RETURN)
    assert isinstance(app.states[-1], LooksState)  # what does the character look like?
    press(app, pygame.K_RETURN)
    assert isinstance(app.states[-1], StoryState)  # the story begins
    press(app, pygame.K_ESCAPE)
    assert isinstance(app.states[-1], MapState)
    stored = (tmp_path / "a" / "account.json").read_text(encoding="utf-8")
    assert "secret" not in stored  # the password is never saved
    again = start()
    assert isinstance(again.states[-1], TitleState) and again.cloud.signed_in


def test_mistakes_are_explained(server, start):
    app = start()
    screen = app.states[-1]
    fill(app, "M", "mia", "short")
    press(app, pygame.K_UP)
    for texts in (
        ("Mia", "mia", "secret-12"),
        ("Mia", "mia@example.com", "short"),
        ("!", "a@b.de", "secret-12"),
    ):
        for field, text in zip(("name", "email", "password"), texts, strict=True):
            screen.entries[field].text = text
        screen.row, screen.note = 2, ""
        press(app, pygame.K_RETURN)
        assert screen.note and not server.calls  # nothing was sent


def test_a_name_belongs_to_one_account(server, start):
    sign_up(start("a"))
    app = start("b")
    fill(app, "MIA", "ben@example.com", "secret-12")
    screen = app.states[-1]
    assert screen.mode == "name" and screen.note == app.texts.t("name_taken")
    press(app, *[pygame.K_BACKSPACE] * 3)
    fill(app, "Ben")
    assert app.cloud.signed_in and app.save["name"] == "Ben"


def test_a_wrong_password_and_an_email_that_is_known(server, start):
    sign_up(start("a"))
    app = start("b")
    fill(app, "Ben", "mia@example.com", "secret-12")
    assert app.states[-1].note == app.texts.t("online_email_exists")
    app.states[-1].go("login")
    app.states[-1].row = 1
    app.states[-1].entries["password"].clear()
    fill(app, "wrong")
    assert app.states[-1].note == app.texts.t("online_login_wrong")
    press(app, pygame.K_DOWN, pygame.K_DOWN, pygame.K_DOWN, pygame.K_RETURN)  # forgot
    settle(app)
    assert server.mails == ["mia@example.com"] and app.states[-1].good


def test_without_internet_the_game_can_still_be_played(server, start):
    server.broken = True
    app = start()
    screen = app.states[-1]
    assert "play_offline" not in screen.rows  # only offered when it is needed
    fill(app, "Mia", "mia@example.com", "secret-12")
    assert screen.note == app.texts.t("online_offline")
    press(app, pygame.K_UP, pygame.K_UP, pygame.K_UP, pygame.K_RETURN)
    assert isinstance(app.states[-1], TitleState) and not app.cloud.signed_in
    assert isinstance(start().states[-1], AccountState)  # the next start asks again


def test_the_language_can_be_changed_before_there_is_an_account(server, start):
    app = start()
    press(app, pygame.K_F2)
    assert app.texts.language == "de"
    sign_up(app)
    assert app.texts.language == "de"


# --- scores -------------------------------------------------------------------------------------
def test_scores_go_to_the_account_and_come_back(server, start):
    app = start("a")
    app.save.score("typing/en/time/30", 39.6, accuracy=95)  # from before there was an account
    sign_up(app)
    app.save.score("arcade/sorter", 800, right=9, all=10)
    app.save.score("school/drill", 640, right=9, all=10)
    app.save["xp"] = 530
    sync(app)
    assert lines(server, "typing/en/time/30") == {"Mia": 39.6}
    assert lines(server, "arcade/sorter") == {"Mia": 800}
    assert lines(server, "course/xp") == {"Mia": 530}
    assert lines(server, "chapter/school") == {"Mia": 640}
    assert not lines(server, "school/drill")  # only counts inside its building
    other = start("b")
    other.states[-1].go("login")
    fill(other, "mia@example.com", "secret-12")
    assert other.save["name"] == "Mia"
    assert other.save.best("typing/en/time/30") == 39.6 and other.save.best("school/drill") == 640
    other.save.score("arcade/sorter", 500)  # not better: the board stays
    sync(other)
    assert lines(server, "arcade/sorter") == {"Mia": 800} and lines(server, "course/xp") == {"Mia": 530}
    other.save.score("arcade/sorter", 900)
    sync(other)
    assert lines(server, "arcade/sorter") == {"Mia": 900}


def test_nothing_is_sent_when_nothing_is_new(server, start):
    app = start()
    app.save.score("arcade/sorter", 800)
    sign_up(app)
    sync(app)
    count = len(server.calls)
    for _ in range(5):
        sync(app)
    assert len(server.calls) == count


def test_scores_wait_for_the_internet(server, start):
    app = start()
    sign_up(app)
    sync(app)
    server.broken = True
    app.save.score("arcade/sorter", 700)
    sync(app)
    assert not lines(server, "arcade/sorter") and app.cloud.signed_in
    server.broken = False
    app.cloud.finish()  # at the end of the game
    assert lines(server, "arcade/sorter") == {"Mia": 700}


def test_a_faked_score_is_refused_and_the_others_arrive(server, start):
    app = start()
    sign_up(app)
    app.save.score("arcade/sorter", 5_000_000)
    app.save.score("arcade/weight", 700)
    sync(app)
    assert not lines(server, "arcade/sorter") and lines(server, "arcade/weight") == {"Mia": 700}
    count = len(server.calls)
    sync(app)
    assert len(server.calls) == count  # it is not tried again and again


def test_the_online_board(server, start):
    for number in range(11):
        app = start(f"c{number}")
        app.save.score("arcade/drill/10", 500 + number, right=5, all=10, topics=2)
        sign_up(app, f"Player{number}", f"p{number}@example.com")
        sync(app)
    app = start("me")
    app.save.score("arcade/drill/10", 100, right=1, all=10, topics=1)
    sign_up(app)
    sync(app)
    app.push(state := ScoresState(app, "arcade/drill/10"))
    settle(app, lambda: state.rows())
    rows = state.rows()
    assert [row.points for row in rows] == [*range(510, 501, -1), 100]
    assert rows[-1].me and state.unplaced(9, rows)  # your own best, without a place
    app.frame([], 0.016)
    press(app, pygame.K_TAB)
    assert [row.name for row in state.rows()] == ["Mia"]  # only this computer
    press(app, pygame.K_TAB)
    count = len(server.calls)
    for _ in range(30):
        app.frame([], 0.016)
    assert len(server.calls) == count  # the board is kept for a while


def test_an_online_board_without_connection(server, start):
    app = start()
    sign_up(app)
    sync(app)
    server.broken = True
    app.push(state := ScoresState(app, "arcade/drill/10"))
    settle(app, lambda: state.note == app.texts.t("online_offline"))


# --- the account later ------------------------------------------------------------------------------
def test_a_new_name_changes_all_boards(server, start):
    app = start()
    app.save.score("arcade/sorter", 800)
    sign_up(app)
    sync(app)
    app.push(NameState(app, app.player))
    press(app, *[pygame.K_BACKSPACE] * 3)
    fill(app, "Mila")
    sync(app)
    assert app.save["name"] == "Mila" and lines(server, "arcade/sorter") == {"Mila": 800}
    names = {path.rpartition("/")[2] for path in server.docs if "/names/" in path}
    assert names == {"mila"}  # the old name is free again


def test_every_player_has_an_account_of_their_own(server, start):
    app = start()
    sign_up(app)
    app.save["xp"] = 100
    app.push(PlayersState(app))
    press(app, pygame.K_DOWN, pygame.K_RETURN)
    assert isinstance(app.states[-1], AccountState)
    fill(app, "Ben", "ben@example.com", "secret-12")
    assert app.player == "2" and app.save["name"] == "Ben" and app.save["xp"] == 0
    press(app, pygame.K_UP, pygame.K_RETURN)
    assert app.player == "1" and app.account["email"] == "mia@example.com"
    app.cloud.sign_out()  # somebody else logs in here: they get their own player back
    app.push(AccountState(app))
    app.states[-1].entries["email"].text = "ben@example.com"
    app.states[-1].go("login")
    fill(app, "secret-12")
    assert app.player == "2" and Players(app.players.folder).data("1")["xp"] == 100


def test_signing_out_leads_back_to_the_login(server, start):
    app = start()
    sign_up(app)
    app.push(PlayersState(app))
    press(app, pygame.K_UP, pygame.K_RETURN)
    assert isinstance(app.states[-1], ManageState)
    press(app, pygame.K_RETURN)
    screen = app.states[-1]
    assert isinstance(screen, AccountState) and screen.mode == "login"
    assert screen.entries["email"].text == "mia@example.com"
    fill(app, "secret-12")
    assert app.cloud.signed_in and app.player == "1"


def test_an_account_can_be_deleted(server, start):
    app = start()
    for number in range(12):
        app.save.score(f"typing/en/time/{(15, 30, 60, 120)[number % 4]}", 30 + number)
        app.save.score(f"arcade/{('sorter', 'weight', 'trace')[number % 3]}", 300 + number)
    sign_up(app)
    sync(app)
    assert len(server.docs) > 8
    app.push(ManageState(app))
    press(app, pygame.K_DOWN, pygame.K_DOWN, pygame.K_RETURN)
    fill(app, "wrong")
    assert server.users and app.states[-1].note
    fill(app, "secret-12")
    assert not server.users and not server.docs
    assert isinstance(app.states[-1], AccountState) and app.save.best("arcade/sorter")


def test_an_account_that_is_gone_asks_for_the_login(server, start):
    sign_up(start())
    server.users.clear()
    app = start()
    app.save.score("arcade/sorter", 800)
    sync(app)
    assert not app.cloud.signed_in


def test_a_damaged_account_file(tmp_path):
    (tmp_path / "account.json").write_text("{oh", encoding="utf-8")
    assert Account(tmp_path / "account.json")["uid"] == ""
    (tmp_path / "account.json").write_text(json.dumps([1]), encoding="utf-8")
    assert Account(tmp_path / "account.json")["uid"] == ""


# --- how it looks --------------------------------------------------------------------------------------
def test_all_texts_fit(server, start, language):
    app = start()
    app.texts.language = language
    screen = app.states[-1]
    screen.unreachable = True
    for mode in screen.FIELDS:
        screen.go(mode)
        app.frame([], 0.016)
        assert max(rect.bottom for rect in screen.areas.values()) <= 242 - 45
        for name in screen.rows:
            text = screen.t(f"online_{name}" + "_field" * (name in screen.FIELDS[mode]))
            assert not text.startswith("online_")
            assert len(text) * screen.char_width(8) < (86 if name in screen.FIELDS[mode] else 216), text
        assert len(screen.t("online_help", back=screen.t("quit"))) * screen.char_width(6.5) < 306


def test_every_explanation_fits(server, start, language):
    app = start()
    app.texts.language = language
    hints = [
        "online_new_hint",
        "online_login_hint",
        "online_name_wrong",
        "online_mail_sent",
        *PROBLEMS.values(),
    ]
    for key in hints:
        assert measure(app, app.texts.t(key, count=8), 284, 7.5) <= 26, key
    assert measure(app, app.texts.t("online_delete_text"), 272, 8) <= 50


def test_the_check_for_a_real_project_works(server, capsys):
    from tools.check_online import main

    assert main(server.config) == 0, capsys.readouterr().out
    assert not server.users and not server.docs  # nothing is left behind
