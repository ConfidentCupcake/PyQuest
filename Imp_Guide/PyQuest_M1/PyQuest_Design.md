# PyQuest: design document

PyQuest is a pixel-art game, built with pygame-ce, that teaches Python from the first variable up to
your own lexer, parser and syntax highlighter. "PyQuest" is a working title; rename it whenever you
like.

This document describes **what** the game is and **how** it is built. The code itself comes later,
in implementation guides that you type yourself (section 14).

**Status:** design only. No code exists yet, and no project folder has been created.

---

## 1. Goal

A beginner opens the game, knows no Python, and leaves able to write and understand programs like a
password generator, Hangman, a coffee machine built from classes, and finally a small language tool
chain. Every topic is explained, practised in short game rounds, and then **used in a real program**
that the player writes.

Two rules guide every design choice:

1. **The game is the course.** Each topic has an explanation, practice and a project, in a fixed
   order that gets harder step by step. Nothing important is only "in a quiz".
2. **The rules of a game round encode the knowledge.** This idea comes from Game-Anything (HKUDS),
   whose games are built so that the subject's rules decide who wins. In PyQuest a round is won by
   knowing Python, not by guessing or by speed alone:
   - you sort falling values into the right type bins
   - you predict what a program prints
   - your own code makes the coffee machine on screen brew

## 2. Decisions so far

| Topic | Decision |
|---|---|
| Engine | pygame-ce (2.5.8 is installed in the MyCodeEditor venv, with Python 3.14 wheels) |
| Form | A chapter map of a pixel town plus mini-games. Each chapter has lessons, drills, a project and a boss |
| Writing code | Both. An editor inside the game, and project files you can open in MyCodeEditor; the game notices when you save |
| Old Code Quest | Not reused. PyQuest starts completely fresh and takes only ideas |
| Language | English and German, switchable at any time |
| Look | Pixel art |
| First milestone | A small complete slice: chapter map, chapters 1 and 2, BMI calculator project, both languages |
| How it is built | Step-by-step implementation guides that you type, like Code Quest M1–M6 |
| Location | A new folder with its own git repository |

## 3. The first ten minutes

1. **Start.** The title screen shows a small pixel town at dusk. You choose your language (English or
   Deutsch), and can change it later in the settings.
2. **The map.** You stand in front of the **School**; every other building is dark. Arrow keys or WASD
   walk, and Enter at the door goes in.
3. **The first lesson,** "Values have types". It is a few short pages, each with a code example and a
   **Run** button. Before some examples run, the game first asks *"What do you think this prints?"*.
   Guessing first, then seeing the real result, makes the idea stick.
4. **The Type Sorter.** Values fall from the sky (`42`, `3.0`, `"42"`, `True`, `-7`, `"False"`). You
   steer each one into the bin `int`, `float`, `str` or `bool`. A wrong bin cracks, and the game shows
   why: *`"42"` has quotes, so it is a `str`*.
5. **The first drill.** Expressions fall like in the Linux quiz. You type the answer at a `>>>` prompt
   and a shot flies. Missed questions come back later.
6. **Chapter progress.** After the school's boss round, the **Gym** lights up: maths operators, and
   then the first project, the **BMI calculator**, written in the in-game editor and checked by tests.

## 4. The world

The chapter map is a small town seen from above. Every building is one chapter, and its project
belongs to that place. A building opens when the chapter before it is finished. Finished buildings
light up, and the boss defeated there leaves a trophy outside the door.

| # | Building | Chapter | Project |
|---|---|---|---|
| 1 | School | Values, types and variables | Greeting card |
| 2 | Gym | Maths and number types | **BMI calculator** |
| 3 | Workshop | Conditions: `if` / `elif` / `else` | **Calculator**, BMI with categories |
| 4 | Market | Modules, `random`, lists and slicing | Dice duel |
| 5 | Bank vault | `for` and `while` loops | **Password generator** |
| 6 | Library | Functions and breaking problems down | **Hangman** |
| 7 | Spy tower | Parameters, arguments, return values | **Caesar cipher** |
| 8 | Post office | Dictionaries, nesting | Grade book |
| 9 | Observatory | Scope: local and global | **Prime number checker** |
| 10 | Fairground | Constants and changing global state | **Number guessing game** |
| 11 | Café | Classes and objects | **Coffee machine** |
| 12 | Archive | Files, folders, paths, CSV, pandas | Weather log analysis |
| 13 | Factory | Comprehensions, `lambda`, generators, `yield` | Data pipeline |
| 14 | Printing press | Tokenizer and lexer | Lexer for a tiny language |
| 15 | Clock tower | Parser and interpreter | Calculator 2.0 (parses `2 * (3 + 4)`) |
| 16 | Lighthouse | Syntax highlighting | Your highlighter colours the game's editor |

**Bold** projects come from your list. The others are proposals so that every chapter ends in a
program; change them freely.

## 5. The curriculum

Each chapter lists its lessons, then the practice and the project. "(added)" marks topics that were
not in your list but that the projects need. Remove them if you disagree.

### Chapter 1 · School: values, types and variables

- **Lessons:**
  - What a program is
  - `print()`
  - Values and their types: `int`, `float`, `str`, `bool`
  - `type()`
  - Variables: creating, changing, naming rules
  - `input()` always returns a `str`
  - Converting with `int()`, `float()` and `str()`
- **Practice:**
  - Type Sorter
  - Drills: *what is the type?*, *what does this print?*, *which name is allowed?*
- **Project, "Greeting card":** asks for a name and an age, and prints a card with the age next year.
- **Boss:** a mixed drill with three lives.

### Chapter 2 · Gym: maths and number types

- **Lessons:**
  - Operators `+ - * / // % **`
  - Precedence (order of operations)
  - `/` always gives a `float`
  - `round()`
  - f-strings and number formatting (`{bmi:.1f}`)
  - Augmented assignment (`+=`)
  - Why `0.1 + 0.2` is not exactly `0.3`
- **Practice:**
  - Drills: *evaluate the expression*
  - Trace (from M2 on)
- **Project, BMI calculator:** reads weight in kg and height in m, then prints the BMI rounded to one
  decimal. It is checked with several inputs.
- **Boss:** an expression rush.

### Chapter 3 · Workshop: conditions

- **Lessons:**
  - Comparison operators
  - `True` and `False` as results
  - `and`, `or`, `not`
  - `if` / `else`
  - `elif` chains
  - Nested `if`
  - Several separate `if`s compared with one `elif` chain
  - Indentation as structure
- **Practice:**
  - Drills: *which branch runs?*
  - Line Puzzle (from M2 on)
- **Projects:**
  - **Calculator:** two numbers and an operator, with a friendly message for division by zero.
  - **BMI 2.0:** the chapter 2 program extended with categories (underweight, normal, …).

### Chapter 4 · Market: modules, `random` and lists

- **Lessons:**
  - `import`, `from … import …`, modules from the standard library
  - `random.randint`, `random.choice`, `random.shuffle`
  - Lists:
    - creating, indexing, negative indexes
    - `append`, `insert`, `remove`, `pop`, `len`
  - Slicing `[start:stop:step]`
  - Lists inside lists (first look)
- **Practice:**
  - Drills: *which element?*, *what does this slice give?*
  - Slice Shooter: shoot the elements a slice selects.
- **Project, Dice duel:** two players roll; the program keeps the rolls in lists and prints both
  totals and the winner.

### Chapter 5 · Bank vault: loops

- **Lessons:**
  - `for` over a list
  - `range()`
  - `while` with a condition
  - When to use `for` and when to use `while`
  - `break` and `continue`
  - Accumulating results (sum, count, build a string)
  - Infinite loops and how to stop them
- **Practice:**
  - Trace a loop step by step
  - Drills: *how many times does it run?*
- **Project, Password generator:** asks how many letters, digits and symbols to use. It builds the
  password with loops and `random`, and an advanced version shuffles it.

### Chapter 6 · Library: functions and breaking problems down

- **Lessons:**
  - Defining and calling a function
  - Why functions exist (reuse, naming a step)
  - Breaking a problem into steps
  - Flowcharts: start/end, process, decision, loop back
  - From flowchart to code
- **Practice:** Flowchart Builder (section 6). You build Hangman's flowchart from blocks before
  writing any code.
- **Project, Hangman:** a random word, guessed letters, lives, and the gallows drawn in text. It is
  split into small functions that follow the flowchart.

### Chapter 7 · Spy tower: arguments and return values

- **Lessons:**
  - Parameters and arguments
  - Positional arguments
  - Keyword arguments
  - Default values
  - `return`, and the difference between returning and printing
  - String methods the cipher needs (added): `lower`, `isalpha`, `index`
- **Practice:** Drills: *what does the call return?*, *which argument goes to which parameter?*
- **Project, Caesar cipher:** `encrypt(text, shift)` and `decrypt(text, shift)`. Non-letters stay
  unchanged, and the shift wraps around the alphabet.

### Chapter 8 · Post office: dictionaries and nesting

- **Lessons:**
  - Dictionaries: keys and values; adding, changing, looping over
  - Lists in dictionaries
  - Dictionaries in lists
  - Nested access step by step (`data["anna"]["grades"][0]`)
  - Tuples and sets (added, short)
- **Practice:**
  - Path Finder: type the access path to a highlighted value in a nested structure.
  - Drills.
- **Project, Grade book:** students with lists of grades. It prints each average and the best
  student.

### Chapter 9 · Observatory: scope

- **Lessons:**
  - Local and global scope
  - Why a variable made inside a function is not visible outside
  - Blocks (`if`, `for`) do not create a new scope in Python
- **Practice:** Scope Trace: for each line, say which variable a name refers to.
- **Project, Prime number checker:** `is_prime(n)`, then all primes up to a limit. The tests include 0,
  1, 2 and large numbers.

### Chapter 10 · Fairground: constants and changing globals

- **Lessons:**
  - The `global` keyword
  - Why changing globals makes programs hard to follow, and what to do instead (parameters and return
    values)
  - Constants written in UPPER_CASE
- **Project, Number guessing game:** difficulty levels set the number of attempts through constants,
  with "too high" / "too low" hints. It is written once with `global` and once without it.

### Chapter 11 · Café: classes and objects

- **Lessons:**
  - What objects and classes are
  - `class`, `__init__` and `self`
  - Attributes and methods
  - Several objects from one class
  - Objects working together
  - Reading another person's class and using it
- **Practice:**
  - Drills: *what does this attribute hold now?*
  - Bug Hunt with classes
- **Project, Coffee machine.** Three drinks, each with its own amounts of beans, water, milk and sugar
  and its own price. The machine:
  - checks that enough ingredients are available
  - takes coins and gives change when you pay too much
  - brews and reduces its stock
  - can print a report and be refilled

  You build it from classes (for example `Drink`, `Inventory`, `CoinBox`, `CoffeeMachine`). **The
  pixel coffee machine in the café runs your code:** when your class brews, the machine on screen
  fills a cup, and when your stock check fails, it shows a refill light.

### Chapter 12 · Archive: files and data

- **Lessons:**
  - Reading and writing text files, `with`
  - Folders and paths with `pathlib`
  - Errors and `try` / `except` (added: files need it)
  - CSV with the `csv` module
  - pandas `read_csv`: columns, filtering, mean
- **Project, Weather log:** read a CSV of daily temperatures, then print the warmest day, the average
  per month, and the days above a limit. You write it once with `csv` and once with pandas.

### Chapter 13 · Factory: functional tools

- **Lessons:**
  - List and dict comprehensions (added)
  - `lambda`
  - `sorted(key=…)`, `map` and `filter`
  - Generators and `yield`
  - Why generators save memory
- **Project, Data pipeline:** a generator chain that reads lines, cleans them, filters them and
  counts them.

### Chapters 14–16 · Printing press, Clock tower, Lighthouse: language tools

- **14 Lexer:**
  - Characters to tokens
  - Regular expressions with named groups
  - A `Token` class
  - Error positions
  - Project: a lexer for a tiny language (numbers, names, operators, parentheses).
- **15 Parser and interpreter:**
  - Grammar rules
  - Recursive descent
  - A syntax tree made of classes
  - Evaluating the tree
  - Project: **Calculator 2.0**, which understands `2 * (3 + 4.5)` with correct precedence. It closes
    the circle with chapter 3.
- **16 Syntax highlighting:**
  - Token categories to colours
  - Highlighting Python with the `tokenize` module
  - Project: your highlighter, switched on in the settings, colours the game's own editor.

## 6. Activity types

| Activity | How it plays | Knowledge in the rules | Chapters | In the first slice |
|---|---|---|---|---|
| **Lesson** | Short pages, runnable examples, "predict first" questions | Predicting, then checking | all | yes |
| **Shooter drill** | Questions fall; type the answer at `>>>`; a shot flies | Recall under light time pressure | all | yes |
| **Type Sorter** | Values fall; steer them into type bins | The type decides the bin | 1, 2 | yes |
| **Trace** | Step through a program; enter each variable's new value; variables shown as labelled boxes | Desk check: execute it in your head | 2, 5, 9 | M2 |
| **Line Puzzle** | Arrange shuffled lines (including indentation) into a working program | Order and nesting decide whether it runs | 3, 5, 6 | M2 |
| **Slice Shooter** | Given a slice, shoot exactly the selected elements | Slicing rules | 4 | M2 |
| **Flowchart Builder** | Connect blocks into a flowchart for a problem | Decomposition | 6 | M3 |
| **Path Finder** | Type the access path to a value in nested data | Nested indexing | 8 | M3 |
| **Bug Hunt** | A program crashes; read the traceback and fix it | Reading errors | 3 and later | M3 |
| **Project** | Editor, console and tests (section 7) | Your code must work | all | yes |
| **Boss** | A timed mix of the chapter's activities, three lives | Everything in the chapter | all | yes (as a hard drill) |

**Missed questions come back:** the drills and the boss keep a list of missed questions. They return
in later rounds of the same chapter and in a "Review" round on the map, until you answer them
correctly twice.

## 7. Projects: writing, running and checking code

### 7.1 The project screen

Three panels:
- **The task**, in your language, with a checklist of requirements.
- **The editor**: line numbers, Python colours, auto-indent, Tab as four spaces, undo, copy and paste.
- **The console**: the program's output, plus a prompt where you type answers to `input()`.

Buttons:
- **Run** (Ctrl+Enter): runs your program interactively.
- **Check** (Ctrl+T): runs the tests.
- **Hint**: one more hint each time.
- **Open folder**: shows the project file on disk.

### 7.2 Where the file lives, and MyCodeEditor

Every project is a real file: `<user folder>\projects\02_bmi\bmi.py`. The in-game editor saves to that
file. If you prefer MyCodeEditor:
1. Open the file there.
2. Save.
3. The game notices (it checks the file's modification time once a second), reloads the file, and runs
   the tests.

If the game's editor has unsaved changes at that moment, it asks which version to keep.

MyCodeEditor's `main()` does not yet open a file given on the command line. A later, optional step
adds that, so the game's button can open the file in MyCodeEditor directly. Until then you open the
file there yourself.

### 7.3 Running code

- Your program runs in a separate Python process: `python -u -X utf8 -I bmi.py`.
  - `-u` makes output appear at once, so prompts are visible before `input()` waits.
  - `-X utf8` makes umlauts work on Windows.
  - `-I` ignores the current folder and user site-packages.
- A background thread reads the output and passes it to the game loop through a queue. The game never
  freezes while your program runs, and **Stop** (Ctrl+C in the console) ends the process.
- **Tests always run with a time limit** (5 seconds by default), so an endless loop cannot hang a
  check.
- **Honest limit:** this is not a sandbox. Your code runs with your own user rights, like any program
  you start yourself. That is fine for your own learning code.

### 7.4 How a project is checked

- **Chapters 1–5 (before functions): input and output tests.**
  - Each test case gives the program its `input()` lines and checks what it prints.
  - The comparison is forgiving: numbers are found in the output and compared after rounding, and
    extra text is allowed. `Your BMI is 22.9` and `BMI: 22.9` both pass.
  - The case is described in your language: *"Weight 70, height 1.75 → expected 22.9"*.
- **From chapter 6 on: function tests.** A test script imports your file and calls your functions,
  for example `encrypt("abc", 3)` must return `"def"`. Messages are again in both languages.
- **The reference check:** every project has a reference solution. The content validator (section 12)
  makes sure the starter file fails the tests and the reference solution passes them.

## 8. Both languages: the content format

All course content lives in plain files in a `content/` folder, not in Python code. Text exists once
per language, while code exists only once, so a translation can never change an example.

```text
content/
  i18n/
    en.toml                 # menu and UI texts
    de.toml
  errors/
    en.toml                 # explanations of common Python errors
    de.toml
  chapters/
    01_school/
      chapter.toml          # id, building, order, what it unlocks
      lessons/
        01_values/
          en.md             # lesson text
          de.md
          examples/
            types.py        # shared by both languages
      drills.toml           # drill and sorter questions, texts in both languages
      boss.toml
      projects/
        greeting/
          project.toml      # title, task and checklist in en and de; test cases
          starter.py
          solution.py
```

Examples of the formats (final details come with guide 04):

```toml
# chapters/01_school/chapter.toml
id = "school"
order = 1
building = "school"
title = { en = "School: values and variables", de = "Schule: Werte und Variablen" }
```

```toml
# chapters/01_school/drills.toml
[[question]]
id = "type_of_float"
kind = "type"                       # answer is a type name
code = "3.0"
answer = "float"

[question.explain]
en = "A dot makes it a float, even when the value is whole."
de = "Ein Punkt macht daraus einen float, auch wenn der Wert ganzzahlig ist."
```

```markdown
<!-- chapters/01_school/lessons/01_values/en.md -->
# Values have types

Every value in Python has a **type**. The type decides what you can do with it.

::: example types.py predict
```

The lesson format is a small Markdown subset that PyQuest draws itself:
- headings
- paragraphs
- `**bold**` and `` `code` ``
- lists
- `::: example <file>` blocks that show a shared example with a Run button. `predict` adds a "what
  will it print?" question first.

**Rules:**
- If a German text is missing, the English one is shown.
- The validator lists every missing translation.
- Python's own error messages stay English (that is what Python prints). The game recognises the
  common ones (`NameError`, `TypeError`, `ValueError`, `IndentationError`, `SyntaxError`,
  `ZeroDivisionError`) and explains them underneath in your language.

## 9. Look and sound

### 9.1 Two layers

Pixel art and readable code need different handling:

1. **The world layer** is drawn on a small canvas of **480 × 270** pixels:
   - map, characters, buildings
   - mini-game sprites, particles
   - pixel frames around panels

   It is scaled up by a whole number with
   [`pygame.transform.scale_by`](https://pyga.me/docs/ref/transform.html#pygame.transform.scale_by):
   - ×2 for a 960 × 540 window
   - ×4 for 1920 × 1080 fullscreen

   Whole-number scaling keeps every pixel square and sharp. If the screen does not fit exactly, black
   bars fill the rest.
2. **The text layer** is drawn afterwards, directly at screen resolution: lesson text, code, the
   editor and the console. It uses a clear monospace font
   ([JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), SIL Open Font License, which covers
   umlauts). Long text uses the word wrap built into
   [`Font.render`](https://pyga.me/docs/ref/font.html#pygame.font.Font.render).

   Big headings and the HUD are drawn on the pixel layer instead. Until guide 05 picks a pixel font together
   with the art pack, they use pygame's built-in font without smoothing (guide 02).

### 9.2 Art and licences

- **Art:** start with a free **CC0** pixel-art pack, for example from Kenney (kenney.nl). The whole
  slice can then look finished without drawing anything. Your own sprites can replace pack sprites at
  any time. Good pixel editors are [Aseprite](https://www.aseprite.org/) (paid) and its free
  fork LibreSprite.
- **Sound:** short CC0 effects for typing, shots, correct, wrong and level up, plus quiet background
  music per area. The music can be switched off.
- **Licences:** every asset gets a line in `../../assets/CREDITS.md` with its source and licence. CC0 needs
  no credit, but the list keeps it clear what may be shipped.

### 9.3 Game feel

The Linux quiz shows what makes it fun:
- every correct answer *does* something: a shot, an explosion, a sound
- mistakes are clear but not punishing
- there is always a next small goal

PyQuest keeps all of that and adds:
- screen shake on hits
- buildings lighting up
- XP and a level shown on the map
- a short celebration after each project

## 10. Technical structure

```text
PyQuest/
  main.py                   # starts the game
  pyquest/
    settings.py             # sizes, colours, paths, timings
    app.py                  # window, main loop, state stack
    states/                 # title, map, lesson, drill, sorter, project, boss, settings
    world/                  # map, tiles, player character, buildings
    ui/                     # text, wrapping, panels, buttons, editor, console
    content/                # loading the content files, models, validator
    runner/                 # running code, reading output, tests
    i18n.py                 # t("key") with English fallback
    save.py                 # progress
  content/                  # course content (section 8)
  assets/                   # sprites, fonts, sounds, CREDITS.md
  tests/                    # pytest
```

**Main loop and states:**
- `app.py` keeps a **stack of states**, like the Linux quiz:
  - the map pushes a lesson, the lesson pushes a drill
  - Esc pops back
- Each state has `handle(event)`, `update(dt)`, `draw_world(world)` and `draw_screen(screen)`. `world`
  is the 480 × 270 canvas and `screen` is the full-resolution window. The App enlarges the canvas
  between the two calls (guide 02).

**Text input:**
- Typing uses pygame's `TEXTINPUT` events
  ([`pygame.key.start_text_input`](https://pyga.me/docs/ref/key.html#pygame.key.start_text_input)),
  which deliver real characters, including umlauts and `{}` on a German keyboard.
- Special keys (arrows, Backspace, Enter, Tab) come from `KEYDOWN` with key repeat on.
- Copy and paste use
  [`pygame.scrap.get_text` / `put_text`](https://pyga.me/docs/ref/scrap.html#pygame.scrap.get_text).

**Content:**
- TOML is read with the standard library's
  [`tomllib`](https://docs.python.org/3.14/library/tomllib.html), so no extra package is needed.
- The Markdown subset is parsed by PyQuest itself (guide 06).

**Running code:** [`subprocess.Popen`](https://docs.python.org/3.14/library/subprocess.html) with pipes,
plus a reader thread (section 7.3).

**Save data:**
- `%APPDATA%\PyQuest\save.json` holds the language, finished activities, XP, missed questions and
  project status.
- Project files live in `%APPDATA%\PyQuest\projects\`.
- The tests always use temporary folders instead.

**Packages:** `pygame-ce` for the game, and `pytest` for the tests. pandas is needed only from
chapter 12 on, when the player's own programs use it (it has Python 3.14 wheels).

## 11. Progress and motivation

- **XP** for lessons, drills, projects and bosses; **levels** shown on the map.
- **A chapter is finished** when its lessons, its project and its boss are done. Drills are
  recommended practice, not a gate.
- **Free play** in the settings opens every building, for people who already know the basics.
- **Review** on the map collects missed questions from all chapters (section 6).
- **Your projects stay yours:** every project file remains on disk, so you can look back at your
  BMI calculator after building the coffee machine.

## 12. Quality checks

- **pytest** covers all logic that does not draw: content loading, answer checking, the test runner,
  language fallback and the save file.
- **Screens** are tested without a window using SDL's dummy video driver
  (`SDL_VIDEODRIVER=dummy`): a state receives events, and the test checks what changed.
- **A content validator** (`python -m pyquest.content.validate`) checks:
  - every chapter loads
  - every id is unique
  - every text exists in English, with missing German listed
  - every example runs
  - every project starter fails and every reference solution passes its tests

## 13. Not planned for now

- **Online highscores or accounts.** The Linux quiz has them, but a learning game for one person does
  not need them.
- **A sandbox for player code.** PyQuest runs your own code on your own computer (section 7.3).
- **Generated questions and AI hints.** All content is hand-written first, so that it is correct and
  fits the order of the chapters.

## 14. Milestones

**M1: the slice.** Chapters 1 and 2, playable in both languages. It is built in these guides, each
one a step-by-step chapter that you type, in the same format as the Code Quest M1–M6 guides:

| Guide | Content |
|---|---|
| 00 | Setup: folder, git, venv, pygame-ce, project layout, first commit |
| 01 | Window, main loop, frame time (`dt`), state stack, title screen |
| 02 | The 480 × 270 pixel canvas, whole-number scaling, fullscreen, the text layer, fonts |
| 03 | Language tables, `t("key")`, language switch, settings screen |
| 04 | Content format, loader and validator, with the chapter 1 and 2 content |
| 05 | Town map: tiles, walking character, School and Gym, entering a building |
| 06 | Lesson screen: Markdown subset, runnable examples, "predict first" |
| 07 | Shooter drill (the Linux-quiz idea, written fresh), missed questions coming back |
| 08 | Type Sorter |
| 09 | The in-game code editor: cursor, selection, scrolling, clipboard, indent, undo, Python colours |
| 10 | Running code: process, reader thread, console with `input()`, Stop, time limits |
| 11 | Project screen: tests, the BMI calculator, noticing saves from MyCodeEditor |
| 12 | Save data, unlocking, boss round, XP, sounds and particles |

Later milestones (each one a set of guides):

| Milestone | Content |
|---|---|
| M2 | Chapters 3–5; Trace, Line Puzzle, Slice Shooter |
| M3 | Chapters 6–8; Flowchart Builder, Path Finder, Bug Hunt |
| M4 | Chapters 9–11; the café coffee machine driven by the player's classes |
| M5 | Chapters 12–13 |
| M6 | Chapters 14–16; using your own highlighter in the editor |
| M7 | Windows exe, optional MyCodeEditor command-line support for opening project files |

## 15. Still open

1. The final name and folder (working title `PyQuest`, for example `C:\Users\DaSchuhbauer\PyQuest`).
2. Which CC0 pixel pack to use. This is decided in guide 02 or 05, by looking at the packs together.
3. The "(added)" topics in section 5: `try` / `except`, string methods, tuples and sets,
   comprehensions.
4. Whether the project ideas I proposed (greeting card, dice duel, grade book, weather log, data
   pipeline) are the ones you want.

The order of the beginner topics follows your list, which resembles the order of popular beginner
Python courses. All lesson texts, examples and exercises for PyQuest are written fresh.

## 16. Sources

- pygame-ce: [project page](https://pypi.org/project/pygame-ce/), [documentation](https://pyga.me/docs/)
- Python 3.14: [`tomllib`](https://docs.python.org/3.14/library/tomllib.html),
  [`subprocess`](https://docs.python.org/3.14/library/subprocess.html)
- The idea that game rules should encode the knowledge: Game-Anything by HKUDS (GitHub, MIT licence)
- The playful drill loop: your own `Pygame_Linux_Test` (Linux-Quiz)
