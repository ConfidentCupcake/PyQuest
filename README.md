# PyQuest

A pixel-art game that teaches Python, from the first variable to your own lexer and parser,
in English and German. Built with [pygame-ce](https://pyga.me/).

Walk through the **Town** (15 buildings) and, after the Lighthouse, take the ferry to the **Harbour**
(8 buildings). Every building is a chapter: lessons, a shooting drill, mini-games, a bug hunt, real
projects that are checked by tests, and a boss.

The **Arcade** next to the school is always open. There you can play every mini-game on its own and tick
the topics of its questions. It also has a **typing test** with English words, German words or Python
code, with twelve colour themes and its own settings (F2), inspired by [Monkeytype](https://monkeytype.com/) (no code or word lists were taken from it).

The Arcade also has special rounds: a **daily challenge** (the same ten questions for everybody), an
**endless boss** that gets faster, **survival**, a **boss rush** and **code golf**. A **placement test** opens the
right building for people who know some Python already (offered to new players, later in the settings).

Every lesson has six parts: what it is for, how it works, a program explained **line by line** with its real
values, typical mistakes, a small **exercise** that is checked at once, and optional extra pages.

The game helps while you learn: every mini-game begins with a short **tutorial**. After a wrong answer, Tab
explains the mistake and gives you a similar task. F8 opens the **glossary**, and F9 shows a program running
**line by line**. Missed questions come back after 1, 3 and 7 days at the fairground. Tab and then Enter on the
map shows **what you can do** in every topic, and a finished map gives you a **certificate** (Tab, then C).

Several people can play on one computer (**Player** on the title screen). Each has their own progress,
projects and settings. The **high scores** compare everybody in three areas: typing, the Arcade and the
course. Tab opens them in every building. A perfect round gives 1000 points: 70 % for right answers,
20 % for speed and 10 % for the lives that are left. In the Arcade shooter, every question is worth up to 100 points.
In a lesson, every right guess counts. Every round can be repeated to get more.

With a free Firebase project, everybody makes an account when the game starts, and the high scores are
compared **online**. [online/README.md](online/README.md) shows how to set it up. Without it, the game runs
only on this computer.

## Set up

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m tools.check_setup
```

## Play

```powershell
.\.venv\Scripts\python.exe main.py
```

| Key | What it does |
|---|---|
| Arrows or WASD | walk, choose |
| Enter | enter, confirm, next |
| Shift+Enter | new line in an answer |
| Esc | back, pause |
| Tab (on the map) | your progress |
| Tab (in a building) | high scores |
| Tab (after an answer) | explain the mistake, similar task |
| F8 | glossary |
| F9 (after an answer, in lessons and projects) | watch the program run line by line |
| F1 (before a mini-game) | its tutorial |
| Shift+F1 (in a project) | the tutorial of the editor |
| F2 / F3 (in the typing test) | settings / high scores |
| F11 | full screen |
| F5 / F6 (in a project) | run / check |
| F5 (in the exercise of a lesson) | check |
| F1 (in the exercise, after two wrong tries) | show a solution |
| Page Down / Page Up (in the exercise) | skip it / go back |
| F1 / F2 / F3 | task and hints / next file / open the project folder |

Your progress and your projects are saved in `%APPDATA%\PyQuest`, those of further players in the folder
`players` in there. The project files are normal `.py`
files: you can edit them in any editor while the game is running.

One optional project (weather with pandas) needs extra packages:

```powershell
.\.venv\Scripts\python.exe -m pip install pandas matplotlib
```

## How the program is built

| Folder | Content |
|---|---|
| `pyquest/states/` | one class per screen: map, building, lesson, mini-games, project ... |
| `pyquest/games/rules.py` | the rules of all mini-games, without any drawing |
| `pyquest/games/judge.py`, `pyquest/games/mistakes.py` | work out what went wrong, and similar questions |
| `pyquest/states/parts.py` | the special pages of a lesson: line by line, the exercise ... |
| `pyquest/states/modes.py` | the special rounds and the placement test |
| `pyquest/save.py`, `pyquest/skills.py` | the save file, when questions come back, how well a topic is known |
| `pyquest/games/typist.py` | the typing test, without any drawing |
| `pyquest/scores.py`, `pyquest/players.py` | points and boards, and who is playing |
| `pyquest/firebase.py`, `pyquest/cloud.py` | accounts and online high scores |
| `online/` | the settings and rules of the Firebase project |
| `pyquest/ui/themes.py` | the colours of the typing test |
| `pyquest/runner/` | runs the player's code in a separate process and checks it |
| `pyquest/ui/` | text, panels, the code editor |
| `content/chapters/` | the course: one folder per chapter |
| `content/tutorials.toml`, `content/glossary.toml`, `content/golf.toml` | tutorials, glossary, code golf |
| `content/typing/` | the word lists and Python programs of the typing test |
| `content/i18n/` | all texts of the menus |
| `content/maps/` | the two maps, for the [Tiled](https://www.mapeditor.org/) editor |
| `tools/` | makes the maps and pictures, and checks the course |

A chapter folder contains `chapter.toml`, `lessons.md`, `deeper.md`, `drills.toml`, `games.toml` and
`projects/<name>/` with `project.toml`, `starter/`, `solution/` and `tests.py`.

`lessons.md` holds the explanation of each lesson, `deeper.md` its other five parts. `read_deeper` in
`pyquest/content.py` describes the format.

In `drills.toml`, `level` says how hard a question is: 1 (no entry), 2 or 3.

## Check the code

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pytest -m slow
.\.venv\Scripts\python.exe -m tools.validate
.\.venv\Scripts\python.exe -m ruff check .
```

`pytest -m slow` plays all 23 chapters with key presses. `tools.validate` checks the course itself:
every question is answered by Python, every example and exercise runs, every solution has to pass its tests and
every starter file has to fail them. After changing a chapter, `tools.validate school` checks only that one.
