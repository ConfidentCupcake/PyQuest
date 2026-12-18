# CHAPTER 1: Window, main loop and screens

Guide 00 ended with an environment and four tests, but no window. This guide adds:

- `python main.py` opens a window with a title screen
- a menu you control with the keyboard (*Start* opens a message, *Quit* ends the game)
- a title that floats gently up and down

Underneath sit the two structures every later guide builds on:

- **the main loop**: events, then update, then draw, sixty times a second
- **the state stack**: the title, the map, a lesson and a drill are separate *states*; the one on top is
  active

**Baseline:**
- The project as guide 00 leaves it (13 files, one commit).
- No `../../main.py`, no `pyquest/app.py`, no `pyquest/states` folder.

**The reference build:** every step was typed into a scratch copy of the guide-00 project and run on
2026-12-18 with Python 3.14.10 and pygame-ce 2.5.8. **Actual** lines report that run. Windows were
opened with SDL's dummy driver, so nothing appeared on screen; the screenshots described below were
saved from memory.

---

## LESSON 1: A loop that does not depend on the computer's speed

**Behavior:**
- A 960 × 540 window titled *PyQuest*.
- Sixty times a second the game:
  1. reads what happened (keys, the close button)
  2. lets the active screen react and move on by exactly the time that passed
  3. draws the screen
  4. shows the result
- Up/Down choose a menu entry, Enter confirms, Esc quits.
- *Start* puts a message screen on top; Esc on that screen goes back to the title.

### 1. From the behavior to the API

Search terms that lead to the right pages:
- *pygame main loop*
- *pygame Clock tick delta time*
- *pygame event QUIT*
- *pygame render text center*
- *game state stack*

In the pygame-ce docs, the left menu lists one page per module: `display`, `event`, `time`, `font`,
`Surface`, `Rect`, `key`. The function you need is usually on the page of the thing it acts on.
Drawing text onto the window, for example, is `Font.render` (font page) plus `Surface.blit` (Surface
page).

| Needed behavior | Module / member | Arguments and effect | Source |
|---|---|---|---|
| Start pygame's modules | `pygame.init()` | Starts display, font, sound…; returns `(passed, failed)` and never raises | [pygame.init](https://pyga.me/docs/ref/pygame.html#pygame.init) |
| A window | `pygame.display.set_mode((960, 540))` | Opens the window and returns its `Surface`, which you draw on | [set_mode](https://pyga.me/docs/ref/display.html#pygame.display.set_mode) |
| Its title | `pygame.display.set_caption("PyQuest")` | Text in the title bar | [set_caption](https://pyga.me/docs/ref/display.html#pygame.display.set_caption) |
| Show what was drawn | `pygame.display.flip()` | Copies the finished picture to the screen | [flip](https://pyga.me/docs/ref/display.html#pygame.display.flip) |
| What happened since the last frame | `pygame.event.get()` | A list of `Event`s; removes them from the queue | [event.get](https://pyga.me/docs/ref/event.html#pygame.event.get) |
| Time per frame, at most 60 fps | `pygame.time.Clock().tick(60)` | Waits if the frame was too fast; returns the milliseconds since the last call | [Clock.tick](https://pyga.me/docs/ref/time.html#pygame.time.Clock.tick) |
| A font | `pygame.font.Font(None, 40)` | `None` = pygame's built-in font; 40 = size in pixels | [font.Font](https://pyga.me/docs/ref/font.html#pygame.font.Font) |
| Text as a picture | `font.render(text, True, colour)` | A new `Surface` with the text on it | [Font.render](https://pyga.me/docs/ref/font.html#pygame.font.Font.render) |
| Place it | `image.get_rect(center=(x, y))` | A `Rect` the size of the image, moved so its centre is at `(x, y)` | [Surface.get_rect](https://pyga.me/docs/ref/surface.html#pygame.Surface.get_rect) |
| Draw it | `screen.blit(image, rect)` | Copies the image onto the window surface | [Surface.blit](https://pyga.me/docs/ref/surface.html#pygame.Surface.blit) |
| Which key | `event.key == pygame.K_RETURN` | `K_UP`, `K_DOWN`, `K_w`, `K_s`, `K_ESCAPE`, `K_KP_ENTER`… | [key constants](https://pyga.me/docs/ref/key.html#key-constants-label) |
| A fake key press for tests | `pygame.event.Event(pygame.KEYDOWN, key=...)` | An event object identical to a real one | [event.Event](https://pyga.me/docs/ref/event.html#pygame.event.Event) |

**Not from a library: the state stack.** `App`, `State`, `TitleState`, `MessageState` and `draw_text`
are our own design. Your Linux quiz uses the same pattern in `game/engine.py`:
- `Game.push`, `Game.pop` and `self.states[-1]`
- `step(dt)`
- `run()`, which caps `dt` with `min(..., 0.1)`

PyQuest takes the idea, not the code.

**Original declaration: `pygame.init`**

```text
init() -> (numpass, numfail)
    Initialize all imported pygame modules. No exceptions will be raised if a module fails, but the
    total number if successful and failed inits will be returned as a tuple.
```

- **Use case:** one call at start-up, so the display and font modules are ready.
- **Return value:** the pair is ignored here. A module that fails (for example sound on a computer
  without an audio device) does not stop the game; guide 12 checks the sound module separately.
- **Connection:** `App.__init__` calls it first, before `set_mode`.

**Original declaration: `pygame.display.set_mode`, `set_caption` and `flip`**

```text
set_mode(size=(0, 0), flags=0, depth=0, display=0, vsync=0) -> Surface
set_caption(title, icontitle=None, /) -> None
flip() -> None
    This will update the contents of the entire display.
```

- **`set_mode(size)`:**
  - `size` is `(960, 540)`, from `settings.WINDOW_SIZE`. The other parameters keep their defaults.
  - The returned `Surface` *is* the window's picture. Everything is drawn onto it, and nothing is
    visible until `flip()`.
- **`set_caption(title)`:** only the first parameter is used. The `/` means it is positional-only, so you
  cannot write `title=`.
- **`flip()`:** shows the finished picture. It is called once per frame, after everything has been drawn,
  so you never see half a frame.

**Original declaration: `pygame.time.Clock.tick`**

```text
tick(framerate=0, /) -> int
    This method should be called once per frame. It will compute how many milliseconds have passed
    since the previous call. If you pass the optional framerate argument the function will delay to
    keep the game running slower than the given ticks per second.
```

- **Use case:** two jobs in one call. It limits the speed to `settings.FPS` = 60 frames per second, and
  it tells you how much time the last frame took.
- **Parameter:** `framerate=60`, positional.
- **Return value:** milliseconds as an `int`, for example `16` or `17` at 60 fps. Dividing by 1000 gives
  **seconds**, the unit every speed in the game uses ("200 pixels per second").
- **Why this matters:**
  - A game that moves things "5 pixels per frame" runs twice as fast on a computer that manages twice
    as many frames.
  - A game that moves "speed × dt" runs the same everywhere. That is the core of the small example.

**Original declaration: `pygame.event.get` and `pygame.event.Event`**

```text
get(eventtype=None, pump=True, exclude=None) -> Eventlist
    This will get all the messages and remove them from the queue.
Event(type, dict) -> Event
Event(type, **attributes) -> Event
```

- **`get()` without arguments** returns everything that happened since the last call: key presses, mouse
  moves, and `pygame.QUIT` when the window's close button is clicked.

  If you never call it, Windows marks the window as *not responding*. That is why it runs every frame
  even when nothing needs it.
- **`Event(pygame.KEYDOWN, key=pygame.K_RETURN)`** builds the same object a real Enter press produces.
  The tests use it to "press keys" without a keyboard.

**Original declarations: text**

```text
Font(filename=None, size=20) -> Font
render(text, antialias, color, bgcolor=None, wraplength=0) -> Surface
get_rect(**kwargs) -> Rect
    Returns a new rectangle covering the entire Surface. [...] You can pass keyword argument values to
    this function. These named values will be applied to the attributes of the Rect before it is
    returned.
blit(source, dest=(0, 0), area=None, special_flags=0) -> Rect
```

- **`Font(None, 40)`:** `None` is pygame's built-in font (the font page calls it *freesansbold*), and 40
  is its size in pixels. Guide 02 replaces it with real font files.

  Loading a font takes time, so every screen creates its fonts **once**, in `__init__`, not in `draw()`,
  which runs 60 times a second.
- **`render(text, True, colour)`:**
  - `antialias=True` smooths the edges.
  - `colour` is an `(r, g, b)` tuple.
  - `bgcolor` stays `None` (transparent).
  - `wraplength` stays `0`, meaning one line; guide 06 uses it for paragraphs.
- **`get_rect(center=(480, 150))`:** returns a `Rect` the size of the text, already moved so that its
  centre sits at that point.
  - Any of `Rect`'s position names works: `topleft`, `midbottom`, `center`, … (listed on the
    [Rect page](https://pyga.me/docs/ref/rect.html#pygame.Rect)).
  - Rect coordinates are integers, so a float like `150 + bob` is cut to a whole number (checked:
    `155.9` becomes `155`).
- **`blit(image, rect)`:** copies the text picture to that position. Only `source` and `dest` are used.

### 2. Writing the small example, from the first line

The small example is a box that crosses a window at 200 pixels per second.

1. **Setup.** `import pygame` and `pygame.init()`. Then `set_mode((640, 360))` gives you `screen`, and
   `set_caption` names the window. Create one `Clock`; you need the same object every frame, because it
   remembers when it was last called.
2. **Movement state.** `SPEED = 200` is pixels per second. `x = 0.0` is a float, because `200 × 0.0167`
   is not a whole number and must not be cut off every frame. `running = True` controls the loop.
3. **The loop.** Its first line is `dt = clock.tick(60) / 1000`:
   - it waits until 1/60 s has passed since the last frame
   - it returns the real time in seconds
4. **Events.** Go through `pygame.event.get()`. Only `QUIT` matters here: it sets `running = False`,
   and the loop ends after this frame.
5. **Update.** `x = (x + SPEED * dt) % screen.get_width()`. `%` wraps the box back to the left edge.
6. **Draw.** Fill the whole surface with the background colour, which erases the last frame. Then
   draw the box with `pygame.draw.rect(screen, colour, (x, 160, 40, 40))`. Then `flip()`.
7. **After the loop.** `pygame.quit()` closes the window.

Change `tick(60)` to `tick(20)`. The box moves in coarser steps, but it still takes the same 3.2 seconds
per crossing (640 px ÷ 200 px/s), because the step size grows with `dt`.

### 3. Complete small runnable example

`../../playground/moving_box.py` (Step 1.1):

```python
"""A box that crosses the window at the same speed, whatever the frame rate."""
import pygame

pygame.init()
screen = pygame.display.set_mode((640, 360))
pygame.display.set_caption("Moving box")
clock = pygame.time.Clock()

SPEED = 200          # pixels per second
x = 0.0
running = True
while running:
    dt = clock.tick(60) / 1000           # seconds since the last frame
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    x = (x + SPEED * dt) % screen.get_width()
    screen.fill((24, 20, 37))
    pygame.draw.rect(screen, (255, 204, 92), (x, 160, 40, 40))
    pygame.display.flip()
pygame.quit()
```

**Run:**

```powershell
.\.venv\Scripts\python.exe playground\moving_box.py
```

**Expected:**
- A dark 640 × 360 window titled *Moving box*.
- A yellow square moves from left to right and reappears on the left, once every 3.2 seconds.
- Closing the window ends the program.

**Actual:**
- Run offscreen with a helper that clicks "close" after 30 frames: the program ended normally.
- The saved picture showed the square at x ≈ 96, which is 30 frames × 1/60 s × 200 px/s, minus the
  short first frame.
- It has not been run as a visible window.

**What it proves:** the loop, `dt` and drawing work. It does not have screens, a menu or tests; that is
the project part.

### 4. Applying the example to the project

The example's single loop is split into parts, so later guides can add screens without touching the
loop:

- **The loop moves into `App`** (`../../pyquest/app.py`). `App.__init__` does the setup: `init`, `set_caption`,
  `set_mode` and `Clock`.
- **`App.run`** keeps the `while` loop, `tick` and `flip`.
- **`App.frame(events, dt)`** does events, update and draw for **one** frame. Tests call `frame` directly
  with fake events and an exact `dt`, so no test depends on the clock or the keyboard. `run` is the only
  place that touches real time and the real event queue.
- **Screens become classes.** The example's "update x" and "draw the box" become `update(dt)` and
  `draw(screen)` of a `State`; reacting to events becomes `handle(event)`. `App` keeps a list
  `self.states` and calls these three methods on the **last** element only.
  - `push(state)` puts a screen on top.
  - `pop()` removes it, and the one below is active again, unchanged.
  - Popping the last screen ends the game.
- **`dt` is capped** at `settings.MAX_FRAME_TIME` = 0.1 s. While you drag a window on Windows, the loop
  stands still; the next `tick` may report several seconds. Without the cap, everything would jump that
  far at once. Your Linux quiz does the same with `min(..., 0.1)`.
- **Text drawing gets a helper.** Every screen draws text with render, get_rect and blit.
  `draw_text(surface, font, text, colour, center=...)` does those three lines and returns the rectangle,
  which later screens use for clicking.
- **Hiding pygame's welcome line moves into `../../pyquest/__init__.py`.** Python runs a package's
  `__init__.py` before any module inside it, so this one line covers `../../main.py` and every later module.
- **Tests need a fresh game each time.** `conftest.py` gets a fixture named `app`. A test that has a
  parameter `app` receives a new `App` (window in memory), and the fixture calls `pygame.quit()`
  afterwards. Each one costs about half a second for `pygame.init()`.

### 5. Exact project implementation

| Sequence | Operation | File | Symbol/location | Why | Existing/new |
|---|---|---|---|---|---|
| 1.1 | CREATE | `../../playground/moving_box.py` | whole file | The small example | new |
| 1.2 | REPLACE | `../../pyquest/__init__.py` | whole file | Hide the welcome line for the whole game | guide 00 |
| 1.3 | INSERT | `../../pyquest/settings.py` | end of file | Window size, frame rate, colours | guide 00 |
| 1.4 | CREATE | `../../pyquest/ui/__init__.py` | whole file | New package | new |
| 1.5 | CREATE | `../../pyquest/ui/text.py` | `draw_text` | Text in one call | new |
| 1.6 | CREATE | `../../pyquest/states/__init__.py` | whole file | New package | new |
| 1.7 | CREATE | `../../pyquest/states/base.py` | `State`, `ENTER_KEYS` | The screen interface | new |
| 1.8 | CREATE | `../../pyquest/app.py` | `App` | Window, loop, stack | new |
| 1.9 | CREATE | `../../pyquest/states/message.py` | `MessageState` | A simple second screen | new |
| 1.10 | CREATE | `../../pyquest/states/title.py` | `TitleState` | The title screen | new |
| 1.11 | CREATE | `../../main.py` | `main()` | Start command | new |
| 1.12 | REPLACE | `../../tests/conftest.py` | whole file | The `app` fixture | guide 00 |
| 1.13 | CREATE | `../../tests/test_app.py` | 8 tests | Loop, stack, screens | new |
| 1.14 | INSERT | `../../README.md` | before `## Check the code` | How to play | guide 00 |
| 1.15 | — | git | commit | Save the state | — |

**Source baseline:** the guide-00 files, exactly as printed in `00_Setup.md`. Every **BEFORE** block
below is copied from there.

The order makes every step runnable: `title.py` imports `message.py`, which imports `base.py` and
`text.py`; `app.py` needs only `settings`.

---

### IMPLEMENTATION STEP 1.1 — Create `../../playground/moving_box.py`

**Operation:** CREATE
**File:** `../../playground/moving_box.py`
**Where:** `playground` folder.
**Why:** The small example of section 3.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** See section 1.

**Original method and explanation:** See section 1:
- `init`
- `set_mode`, `set_caption` and `flip`
- `Clock.tick` and `event.get`

`pygame.draw.rect(surface, color, rect)` draws a filled rectangle
([draw.rect](https://pyga.me/docs/ref/draw.html#pygame.draw.rect)).

**Writing walkthrough:** As in section 2.

**CODE TO ADD (complete new file):**

```python
"""A box that crosses the window at the same speed, whatever the frame rate."""
import pygame

pygame.init()
screen = pygame.display.set_mode((640, 360))
pygame.display.set_caption("Moving box")
clock = pygame.time.Clock()

SPEED = 200          # pixels per second
x = 0.0
running = True
while running:
    dt = clock.tick(60) / 1000           # seconds since the last frame
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    x = (x + SPEED * dt) % screen.get_width()
    screen.fill((24, 20, 37))
    pygame.draw.rect(screen, (255, 204, 92), (x, 160, 40, 40))
    pygame.display.flip()
pygame.quit()
```

**AFTER:** `../../playground/moving_box.py` contains exactly the block above.

**Explanation:** See section 3.

**Verify:** `.\.venv\Scripts\python.exe playground\moving_box.py`
**Expected:** The moving square from section 3; the close button ends it.
**Actual:** Ended normally offscreen after 30 frames; square at x ≈ 96.
**Common failure:** The window freezes and Windows says *not responding*: the `for event in
pygame.event.get()` loop is missing or not inside the `while` loop.

---

### IMPLEMENTATION STEP 1.2 — Replace `../../pyquest/__init__.py`

**Operation:** REPLACE
**File:** `../../pyquest/__init__.py`
**Where:** The whole file.
**Source baseline:** Guide 00, Step 0.9.

**BEFORE / OLD (exact source block to replace):**

```python
"""PyQuest: a pixel-art game that teaches Python."""
```

**Sources and API choice:**
- `PYGAME_HIDE_SUPPORT_PROMPT` is explained in guide 00, section 1.
- A package's `__init__.py` runs when the package is first imported, before any of its submodules
  ([regular packages](https://docs.python.org/3.14/reference/import.html#regular-packages)).

**Original method and explanation:**
- `../../main.py` starts with `from pyquest.app import App`.
- To import `pyquest.app`, Python first runs `../../pyquest/__init__.py`, and only then `pyquest/app.py`,
  whose `import pygame` would print the welcome line.
- So the variable is set in time, for every way into the game.

**Writing walkthrough:** Keep the docstring. Add `import os`, a two-line comment that explains *why the
line is here*, and the `setdefault` call.

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
"""PyQuest: a pixel-art game that teaches Python."""
import os

# Hide pygame's welcome line. Every game module is imported through this package,
# so this line runs before any of them imports pygame.
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
```

**AFTER (combined result with unchanged context):** `../../pyquest/__init__.py` contains exactly the block
above.

**Explanation:** `../../tools/check_setup.py` and `tests/conftest.py` keep their own line. They also run
without importing `pyquest` first.

**Verify:** `.\.venv\Scripts\python.exe -c "import pyquest.settings, pygame"`
**Expected:** No output at all.
**Actual:** No output in the reference build.

---

### IMPLEMENTATION STEP 1.3 — Insert window, timing and colours into `../../pyquest/settings.py`

**Operation:** INSERT
**File:** `../../pyquest/settings.py`
**Where:** At the end of the file, after `DEFAULT_LANGUAGE = "en"`.
**Source baseline:** Guide 00, Step 0.10.

**BEFORE (exact original neighboring lines copied from source):**

```python
LANGUAGES = ("en", "de")
DEFAULT_LANGUAGE = "en"
```

**Sources and API choice:**
- The window size `(960, 540)` is the design's 480 × 270 pixel canvas at scale 2 (design, section 9.1).
  Guide 02 adds the canvas.
- Colours are `(r, g, b)` tuples, which every pygame drawing function accepts.

**Original method and explanation:** Plain constants. `MAX_FRAME_TIME` is the cap from section 4.

**Writing walkthrough:**
1. Leave one empty line after the language block.
2. Add a comment that says which guide added the block.
3. Add the three timing values.
4. Add another comment and the four colours:
   - `BACKGROUND`: a dark violet-blue
   - `TEXT`: almost white
   - `DIM`: grey for hints
   - `ACCENT`: warm yellow for headings and selection

**CODE TO INSERT (entire code for this step):**

```python

# Window and timing (guide 01). Guide 02 puts the pixel canvas behind the window.
WINDOW_SIZE = (960, 540)
FPS = 60
MAX_FRAME_TIME = 0.1   # seconds; a longer frame (window dragged, computer busy) counts as this long

# Colours as (red, green, blue), each from 0 to 255
BACKGROUND = (24, 20, 37)
TEXT = (236, 236, 244)
DIM = (140, 136, 160)
ACCENT = (255, 204, 92)
```

**AFTER (the exact resulting surrounding code):**

```python
LANGUAGES = ("en", "de")
DEFAULT_LANGUAGE = "en"

# Window and timing (guide 01). Guide 02 puts the pixel canvas behind the window.
WINDOW_SIZE = (960, 540)
FPS = 60
MAX_FRAME_TIME = 0.1   # seconds; a longer frame (window dragged, computer busy) counts as this long

# Colours as (red, green, blue), each from 0 to 255
BACKGROUND = (24, 20, 37)
TEXT = (236, 236, 244)
DIM = (140, 136, 160)
ACCENT = (255, 204, 92)
```

**Explanation:** The colours are placeholders until guide 02 picks the palette of the pixel-art pack.

**Verify:** `.\.venv\Scripts\python.exe -c "from pyquest import settings; print(settings.WINDOW_SIZE, settings.FPS)"`
**Expected:** `(960, 540) 60`
**Actual:** Used by every test of Step 1.13, which pass.
**Do not change:** The paths and languages above the insertion.

---

### IMPLEMENTATION STEP 1.4 — Create `../../pyquest/ui/__init__.py`

**Operation:** CREATE
**File:** `../../pyquest/ui/__init__.py`
**Where:** New folder `pyquest/ui`.
**Why:** The package for drawing helpers. Guide 09's editor and guide 10's console live here later.

**BEFORE (original source):** Folder and file do not exist.

**Sources and API choice:** A [regular package](https://docs.python.org/3.14/reference/import.html#regular-packages),
as in guide 00.

**Original method and explanation:** A docstring is all it needs.

**Writing walkthrough:** Create the folder `pyquest\ui` (in MyCodeEditor's file tree, or with
`New-Item -ItemType Directory pyquest\ui`), then the file with its one line.

**CODE TO ADD (complete new file):**

```python
"""Drawing helpers shared by all screens."""
```

**AFTER:** `../../pyquest/ui/__init__.py` contains exactly this line.

**Explanation:** —

**Verify:** Step 1.5.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 1.5 — Create `../../pyquest/ui/text.py`

**Operation:** CREATE
**File:** `../../pyquest/ui/text.py`
**Where:** `pyquest/ui` folder.
**Why:** Every screen draws text; three pygame calls become one helper.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** `Font.render`, `Surface.get_rect(**kwargs)` and `Surface.blit`, all from
section 1.

**Original method and explanation:** See "Original declarations: text" in section 1.
`draw_text` is **our** function, not part of pygame.

**Writing walkthrough:**
1. Import `pygame`, which is only needed for the type hints.
2. Define `draw_text(surface, font, text, color, **position)`.

   `**position` collects every keyword argument the caller adds, for example `center=(480, 150)`, into
   a dictionary. The helper does not need to know which position name is used; it passes the dictionary
   unchanged to `get_rect(**position)`, which already understands all of them.
3. In the body:
   - render the text with antialiasing
   - ask the image for its rectangle at the wanted position
   - `blit`
   - return the rectangle

**CODE TO ADD (complete new file):**

```python
"""Drawing text. Guide 02 adds the game's own fonts."""
import pygame


def draw_text(surface: pygame.Surface, font: pygame.font.Font, text: str, color, **position) -> pygame.Rect:
    """Draw one line of text and return the rectangle it covers.

    position goes to Surface.get_rect, for example center=(480, 100) or topleft=(20, 20).
    """
    image = font.render(text, True, color)
    rect = image.get_rect(**position)
    surface.blit(image, rect)
    return rect
```

**AFTER:** `../../pyquest/ui/text.py` contains exactly the block above.

**Explanation:** `color` has no type hint on purpose. pygame accepts tuples, `pygame.Color` and colour
names, and the helper passes it on unchanged.

**Verify:** Used by Steps 1.9 and 1.10; `test_title_screen_draws_the_title` (Step 1.13) checks drawn
pixels.
**Expected:** That test passes.
**Actual:** Passed in the reference build.
**Common failure:** Writing `get_rect(position)` without `**`. pygame then reports
`TypeError: get_rect only accepts keyword arguments` (checked).

---

### IMPLEMENTATION STEP 1.6 — Create `../../pyquest/states/__init__.py`

**Operation:** CREATE
**File:** `../../pyquest/states/__init__.py`
**Where:** New folder `pyquest/states`.
**Why:** The package for all screens (design, section 10).

**BEFORE (original source):** Folder and file do not exist.

**Sources and API choice:** Regular package.

**Original method and explanation:** —

**Writing walkthrough:** Create the folder `pyquest\states`, then this one-line file.

**CODE TO ADD (complete new file):**

```python
"""The screens of the game. Each one is a State."""
```

**AFTER:** `../../pyquest/states/__init__.py` contains exactly this line.

**Explanation:** —

**Verify:** Step 1.7.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 1.7 — Create `../../pyquest/states/base.py`

**Operation:** CREATE
**File:** `../../pyquest/states/base.py`
**Where:** `pyquest/states` folder.
**Why:** The three methods every screen has, written down once, and the two Enter keys every menu
needs.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- `pygame.K_RETURN` is the main Enter key, and `pygame.K_KP_ENTER` is Enter on the number pad (both in
  the [key constants](https://pyga.me/docs/ref/key.html#key-constants-label)).
- The `State` class is our own.

**Original method and explanation:**
- The methods have only docstrings. A docstring is a complete function body, so they do nothing.
- A screen that only needs `draw` overrides only `draw`; the other two quietly do nothing.
- The Linux quiz's `BaseState` writes `pass` for the same effect.

**Writing walkthrough:**
1. Import `pygame` for the key constants.
2. Define `ENTER_KEYS` as a tuple, so every screen can write `event.key in ENTER_KEYS`.
3. Then the class:
   - `__init__` stores the `app`, so every screen can call `self.app.push(...)`, `pop()` and `quit()`.
   - The three methods document *when* the App calls them: `handle` once per event, then `update` once
     with `dt`, then `draw` once with the window surface.

**CODE TO ADD (complete new file):**

```python
"""The base class of every screen."""
import pygame

# Both Enter keys: the main one and the one on the number pad
ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)


class State:
    """One screen of the game: the title, the map, a lesson, a drill.

    The App keeps the screens on a stack. Only the top one gets events, updates and draws.
    """

    def __init__(self, app):
        self.app = app

    def handle(self, event: pygame.event.Event) -> None:
        """React to one event, such as a key press. Called before update()."""

    def update(self, dt: float) -> None:
        """Move things on. dt is the time since the last frame, in seconds."""

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the whole screen."""
```

**AFTER:** `../../pyquest/states/base.py` contains exactly the block above.

**Explanation:** `app` has no type hint. `app.py` does not import any screen, but a hint here would make
`base.py` import `app.py`, and the two modules would depend on each other for nothing.

**Verify:** Step 1.13: `test_only_the_top_state_is_active` uses a `State` subclass.
**Expected:** Passes.
**Actual:** Passed.

---

### IMPLEMENTATION STEP 1.8 — Create `../../pyquest/app.py`

**Operation:** CREATE
**File:** `../../pyquest/app.py`
**Where:** `pyquest` folder.
**Why:** The example's loop, split into setup, one frame and the endless loop, plus the stack.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** `pygame.init`, `display.set_caption`, `display.set_mode`, `time.Clock`,
`Clock.tick`, `event.get` and `display.flip`, all explained in section 1.

**Original method and explanation:** See section 1. `App`, `push`, `pop`, `quit`, `frame` and `run`
are our own.

**Writing walkthrough:**
1. **Imports.** `pygame` and `settings`.
2. **`__init__`.** The example's setup lines, in the same order: `pygame.init()`, the caption, the
   window, the clock.
   - The window surface is kept as `self.screen`, because every frame draws on it.
   - `self.states` starts empty.
   - `self.running` starts `False` and only becomes `True` in `run`, so tests that never call `run` can
     still set it.
3. **The stack.**
   - `push` appends.
   - `pop` removes the last element, and sets `running = False` when the list is now empty: no screen,
     no game.
   - `quit` ends the game from any screen.
4. **`frame(events, dt)`:**
   1. Cap `dt` first, so every later line sees the capped value.
   2. For each event: the close button (`QUIT`) ends the game. Any other event goes to the **current**
      top state.

      Note `self.states[-1]` is read again for every event. If Enter pushes a message, the next event
      in the same frame already goes to the message. The `elif self.states` guard covers the moment
      after the last screen was popped.
   3. Then, if there is still a screen, `update(dt)` and `draw(self.screen)` on the top one.
5. **`run(first_state)`:**
   - Push the first screen, set `running`, then loop. Each turn of the loop:
     - `tick` returns milliseconds, and `/ 1000` makes seconds
     - `frame` gets the real events
     - `flip` shows the picture
   - When the loop ends, `pygame.quit()` closes the window.

**CODE TO ADD (complete new file):**

```python
"""The window, the main loop and the stack of screens."""
import pygame

from pyquest import settings


class App:
    """Owns the window and runs the main loop. The top state on the stack is the active screen."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        self.screen = pygame.display.set_mode(settings.WINDOW_SIZE)
        self.clock = pygame.time.Clock()
        self.states = []
        self.running = False

    # --- the stack ---------------------------------------------------------
    def push(self, state) -> None:
        """Show a new screen on top. The one below waits until it is on top again."""
        self.states.append(state)

    def pop(self) -> None:
        """Close the top screen. Closing the last one ends the game."""
        self.states.pop()
        if not self.states:
            self.running = False

    def quit(self) -> None:
        self.running = False

    # --- the loop ----------------------------------------------------------
    def frame(self, events: list, dt: float) -> None:
        """One frame: events, update, draw. run() calls it; tests call it directly."""
        dt = min(dt, settings.MAX_FRAME_TIME)
        for event in events:
            if event.type == pygame.QUIT:
                self.quit()
            elif self.states:
                self.states[-1].handle(event)
        if self.states:
            self.states[-1].update(dt)
            self.states[-1].draw(self.screen)

    def run(self, first_state) -> None:
        """Show first_state and loop until the game ends, then close the window."""
        self.push(first_state)
        self.running = True
        while self.running:
            dt = self.clock.tick(settings.FPS) / 1000
            self.frame(pygame.event.get(), dt)
            pygame.display.flip()
        pygame.quit()
```

**AFTER:** `../../pyquest/app.py` contains exactly the block above.

**Explanation:**
- `set_caption` comes before `set_mode`, so the window opens with the right title instead of changing
  it a moment later.
- Only the top screen is drawn, because every screen fills the whole window. A pause overlay that shows
  the game underneath is added when a guide needs it (the Linux quiz's `overlay` flag does that).

**Verify:** Step 1.13: the four tests about the stack, `dt` and `QUIT`.
**Expected:** They pass.
**Actual:** Passed.
**Common failure:** `IndexError: list index out of range` in `frame`: the `elif self.states` guard is
missing, and an event arrived after the last screen was popped.

---

### IMPLEMENTATION STEP 1.9 — Create `../../pyquest/states/message.py`

**Operation:** CREATE
**File:** `../../pyquest/states/message.py`
**Where:** `pyquest/states` folder.
**Why:** A second screen to push. It shows a heading and one line, and it is reused later for notices
such as *chapter locked*.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** `Font`, `Surface.fill`, `get_width`, `get_height`, and `draw_text` from
Step 1.5.

**Original method and explanation:** `screen.get_width()` and `get_height()` return the surface size.
Positions are computed from them instead of being written as `480`, so the screen still fits when guide
02 changes the surface.

**Writing walkthrough:**
1. **`__init__`.** It takes the `app` plus the heading and text, calls `super().__init__(app)` to store
   `self.app`, keeps both strings, and creates the three fonts **once**.
2. **`handle`.** Only a key press counts. Enter (either key) or Esc calls `self.app.pop()`, and the
   screen below is active again.
3. **`draw`:**
   - Fill the background, because the previous frame must be erased.
   - Compute the horizontal centre once.
   - Draw the heading, the text, and the key hint, which uses `midbottom` so it hangs 20 pixels above
     the lower edge.

   There is no `update`: nothing moves, so the base class's empty one is used.

**CODE TO ADD (complete new file):**

```python
"""A screen with a heading and one line of text. Enter or Esc goes back."""
import pygame

from pyquest import settings
from pyquest.states.base import ENTER_KEYS, State
from pyquest.ui.text import draw_text


class MessageState(State):
    def __init__(self, app, heading: str, text: str):
        super().__init__(app)
        self.heading, self.text = heading, text
        self.heading_font = pygame.font.Font(None, 56)
        self.font = pygame.font.Font(None, 32)
        self.small = pygame.font.Font(None, 26)

    def handle(self, event):
        if event.type == pygame.KEYDOWN and (event.key in ENTER_KEYS or event.key == pygame.K_ESCAPE):
            self.app.pop()

    def draw(self, screen):
        screen.fill(settings.BACKGROUND)
        center_x = screen.get_width() // 2
        draw_text(screen, self.heading_font, self.heading, settings.ACCENT, center=(center_x, 200))
        draw_text(screen, self.font, self.text, settings.TEXT, center=(center_x, 270))
        draw_text(screen, self.small, "Enter or Esc: back", settings.DIM,
                  midbottom=(center_x, screen.get_height() - 20))
```

**AFTER:** `../../pyquest/states/message.py` contains exactly the block above.

**Explanation:** `event.type == pygame.KEYDOWN` is checked first, because only key events have a `key`
attribute. A mouse event would raise `AttributeError` at `event.key`.

**Verify:** Step 1.13: `test_start_opens_a_message_and_esc_comes_back`.
**Expected:** Passes.
**Actual:** Passed.

---

### IMPLEMENTATION STEP 1.10 — Create `../../pyquest/states/title.py`

**Operation:** CREATE
**File:** `../../pyquest/states/title.py`
**Where:** `pyquest/states` folder.
**Why:** The first screen: the name, a two-entry menu, and an animation driven by `dt`.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- The key constants `K_UP`, `K_DOWN`, `K_w`, `K_s`, `K_ESCAPE` and `ENTER_KEYS`.
- [`math.sin`](https://docs.python.org/3.14/library/math.html#math.sin) for the floating motion.
- `MessageState` from Step 1.9.

**Original method and explanation:**
- `math.sin(t)` swings smoothly between −1 and 1. Multiplied by 6, it gives an offset between −6 and +6
  pixels.
- `self.time * 2` makes one full swing take π seconds, about 3.1 s.
- Because `self.time` grows by `dt`, the animation has the same speed at 30 or 144 frames per second.

**Writing walkthrough:**
1. **Imports.** `math`, `pygame`, `settings`, `ENTER_KEYS` and `State`, `MessageState` (for *Start*) and
   `draw_text`.
2. **`ITEMS`.** A class attribute with the two menu entries. It is the same for every title screen, so
   it does not need to be per object.
3. **`__init__`.** Three fonts, `selected = 0` (the first entry, *Start*), and `time = 0.0`.
4. **`handle`.**
   - Ignore everything that is not a key press.
   - Up or W moves the selection up, Down or S moves it down. `% len(self.ITEMS)` wraps around:
     going up from *Start* lands on *Quit*.
   - Enter calls `choose` with the selected text.
   - Esc quits.
5. **`choose(item)`.** A separate method, so a mouse click (later) can call it too. *Start* pushes a
   `MessageState`; anything else quits.
6. **`update(dt)`.** Only adds `dt` to `self.time`.
7. **`draw`:**
   - Fill the background and compute the centre.
   - Compute `bob` from the time. Draw the title at `150 + bob`, and the subtitle below it.
   - Draw the entries in a loop, 50 pixels apart. The selected one gets `> <` around it and the bright
     colour.
   - Draw the key hint at the bottom.

**CODE TO ADD (complete new file):**

```python
"""The title screen: the game's name and a small menu."""
import math

import pygame

from pyquest import settings
from pyquest.states.base import ENTER_KEYS, State
from pyquest.states.message import MessageState
from pyquest.ui.text import draw_text


class TitleState(State):
    ITEMS = ("Start", "Quit")

    def __init__(self, app):
        super().__init__(app)
        self.title_font = pygame.font.Font(None, 96)
        self.font = pygame.font.Font(None, 40)
        self.small = pygame.font.Font(None, 26)
        self.selected = 0
        self.time = 0.0          # seconds since the screen opened; drives the animation

    def handle(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.selected = (self.selected - 1) % len(self.ITEMS)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected = (self.selected + 1) % len(self.ITEMS)
        elif event.key in ENTER_KEYS:
            self.choose(self.ITEMS[self.selected])
        elif event.key == pygame.K_ESCAPE:
            self.app.quit()

    def choose(self, item: str) -> None:
        if item == "Start":
            self.app.push(MessageState(self.app, "Start", "The town map arrives in guide 05."))
        else:
            self.app.quit()

    def update(self, dt):
        self.time += dt

    def draw(self, screen):
        screen.fill(settings.BACKGROUND)
        center_x = screen.get_width() // 2
        bob = math.sin(self.time * 2) * 6        # the title floats 6 pixels up and down
        draw_text(screen, self.title_font, settings.TITLE, settings.ACCENT, center=(center_x, 150 + bob))
        draw_text(screen, self.small, "Learn Python by playing", settings.DIM, center=(center_x, 215))
        for row, item in enumerate(self.ITEMS):
            chosen = row == self.selected
            label = f"> {item} <" if chosen else item
            draw_text(screen, self.font, label, settings.TEXT if chosen else settings.DIM,
                      center=(center_x, 320 + row * 50))
        draw_text(screen, self.small, "Up/Down: choose    Enter: confirm    Esc: quit", settings.DIM,
                  midbottom=(center_x, screen.get_height() - 20))
```

**AFTER:** `../../pyquest/states/title.py` contains exactly the block above.

**Explanation:**
- The visible texts are English on purpose for now. Guide 03 replaces each one with a lookup in the
  language tables, and *Start* then leads to the language choice instead of this message.
- Comparing the chosen text (`item == "Start"`) is fine while there are two entries; guide 03 switches
  to keys.

**Verify:** Step 1.13: the three title tests.
**Expected:** They pass.
**Actual:** Passed. The screenshot of the reference build shows:
- *PyQuest* in large yellow letters in the upper middle
- *Learn Python by playing* below it
- `> Start <` in white and *Quit* in grey
- the key hint at the bottom

**Common failure:** The title jumps instead of floating: `self.time += 1` instead of `+= dt`.

---

### IMPLEMENTATION STEP 1.11 — Create `../../main.py`

**Operation:** CREATE
**File:** `../../main.py`
**Where:** Project root.
**Why:** The one command that starts the game.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** `if __name__ == "__main__":` runs `main()` only when the file is started,
not when it is imported ([`__main__`](https://docs.python.org/3.14/library/__main__.html)).

**Original method and explanation:** `App()` opens the window. `TitleState(app)` needs the app, so it is
created after it. `run` blocks until the game ends.

**Writing walkthrough:** Two imports, then a `main` function with two lines, then the start guard.
Wrapping the start in `main()` keeps the module importable without side effects. Guide 12's exe build
calls the same function.

**CODE TO ADD (complete new file):**

```python
"""Start PyQuest from the project folder:  python main.py"""
from pyquest.app import App
from pyquest.states.title import TitleState


def main() -> None:
    app = App()
    app.run(TitleState(app))


if __name__ == "__main__":
    main()
```

**AFTER:** `../../main.py` contains exactly the block above.

**Explanation:** `../../main.py` sits in the project root, so the folder is on `sys.path` and
`import pyquest` works without any configuration.

**Verify:** `.\.venv\Scripts\python.exe main.py`
**Expected:**
- A 960 × 540 window titled *PyQuest*, showing the title screen.
- Down then Enter, or Esc, or the close button: the window closes and the command returns.
- Enter on *Start* shows *The town map arrives in guide 05.*; Esc goes back.

**Actual:** Run offscreen with a helper that pressed "close" after 40 frames: it ended normally, and
pygame was shut down afterwards. Not run as a visible window.
**Common failure:** `ModuleNotFoundError: No module named 'pyquest'`. You started it from another folder.
Run it from `C:\Users\DaSchuhbauer\PyQuest`.

---

### IMPLEMENTATION STEP 1.12 — Replace `../../tests/conftest.py`

**Operation:** REPLACE
**File:** `../../tests/conftest.py`
**Where:** The whole file.
**Source baseline:** Guide 00, Step 0.13.

**BEFORE / OLD (exact source block to replace):**

```python
"""Shared test setup. pytest reads this file before it imports any test module."""
import os

# Tests never open a real window: SDL's "dummy" video driver draws into memory only.
# SDL reads this when the display starts, so it has to be set before any test runs.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
```

**Sources and API choice:**
- [`@pytest.fixture`](https://docs.pytest.org/en/stable/reference/reference.html#pytest.fixture) marks a
  function as a fixture.
- A test that lists the fixture's name as a parameter gets the value it provides. Code after `yield`
  runs when the test is finished, even if it failed
  ([yield fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#yield-fixtures-recommended)).

**Original method and explanation:**

```text
@fixture(fixture_function: None = None, *, scope: Literal['session', 'package', 'module', 'class',
    'function'] | Callable[[str, Config], Literal[...]] = 'function', params: Iterable[object] | None = None,
    autouse: bool = False, ids: ... = None, name: str | None = None) → FixtureFunctionMarker
    Decorator to mark a fixture factory function.
```

This is an excerpt: the type hints of `scope` and `ids` are shortened to `...`; the full form is on the
linked page.
- It is used here without parentheses and without parameters, as the page allows ("with or without
  parameters").
- So the default `scope='function'` applies, and every test gets its own fresh `App`.

**Writing walkthrough:**
1. Add `import pytest` to the imports at the top. Importing pytest does not import pygame, so it may
   come before the two `setdefault` lines.
2. Add the fixture function `app` at the end:
   1. import `pygame` and `App` **inside** the function. At that point the environment variables are
      certainly set, and ruff accepts it, because module-level imports after other code would be
      reported as E402.
   2. Create the `App`.
   3. `yield` it to the test.
   4. Afterwards, `pygame.quit()` shuts everything down for the next test.

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
"""Shared test setup. pytest reads this file before it imports any test module."""
import os

import pytest

# Tests never open a real window: SDL's "dummy" video driver draws into memory only.
# SDL reads this when the display starts, so it has to be set before any test runs.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


@pytest.fixture
def app():
    """A game whose window exists only in memory. pygame is shut down after the test."""
    import pygame

    from pyquest.app import App

    game = App()
    yield game
    pygame.quit()
```

**AFTER (combined result with unchanged context):** `../../tests/conftest.py` contains exactly the block
above.

**Explanation:**
- The fixture does not call `app.run()`. Tests drive single frames with `app.frame(...)`, so they never
  wait for the clock.
- Each fixture costs about 0.5 s, almost all of it `pygame.init()`. (With SDL's dummy audio driver it
  was barely faster, 0.39 s, so the tests keep the defaults.)

**Verify:** Step 1.13.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 1.13 — Create `../../tests/test_app.py`

**Operation:** CREATE
**File:** `../../tests/test_app.py`
**Where:** `tests` folder.
**Why:** Eight tests that pin down the loop's rules and the menu, without a keyboard or a clock.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- `pygame.event.Event(pygame.KEYDOWN, key=...)` (section 1) creates key presses.
- `Surface.get_at` returns a `pygame.Color`
  ([get_at](https://pyga.me/docs/ref/surface.html#pygame.Surface.get_at); see guide 00, Step 0.14).
  `pygame.Color(settings.ACCENT)` makes a comparable colour from the tuple.

**Original method and explanation:** See section 1 and guide 00.

**Writing walkthrough:**
1. **A helper `key(code)`.** It creates a key-press event, so the tests read like
   `app.frame([key(pygame.K_RETURN)], 0.016)`.
2. **A test screen, `Recorder`.** A `State` that writes down every event, every `dt` and every `draw`
   call. It lets the tests see what the App did.
3. **The eight tests:**
   1. With two screens pushed, only the top one gets the event, the `dt` and the draw call.
   2. A `dt` of 2.5 s arrives as 0.1 s.
   3. Popping the last screen empties the stack and stops the game, and a later frame with an event
      does not fail.
   4. A `QUIT` event stops the game.
   5. Enter on the title pushes a `MessageState`; Esc on it brings back exactly the same title object.
   6. Down and number-pad Enter **in the same frame** quit.
   7. Thirty frames of 0.02 s make the title's clock 0.6 s.
   8. After one frame, more than 100 pixels in the title area have exactly the accent colour, so the
      title was really drawn. The scan checks every second pixel to stay fast.

**CODE TO ADD (complete new file):**

```python
"""Guide 01: the main loop, the state stack and the first two screens."""
import pygame

from pyquest import settings
from pyquest.states.base import State
from pyquest.states.message import MessageState
from pyquest.states.title import TitleState


def key(code: int) -> pygame.event.Event:
    """A key press, as pygame would deliver it."""
    return pygame.event.Event(pygame.KEYDOWN, key=code)


class Recorder(State):
    """A test screen that remembers what the App gave it."""

    def __init__(self, app):
        super().__init__(app)
        self.events, self.times, self.draws = [], [], 0

    def handle(self, event):
        self.events.append(event)

    def update(self, dt):
        self.times.append(dt)

    def draw(self, screen):
        self.draws += 1


def test_only_the_top_state_is_active(app):
    bottom, top = Recorder(app), Recorder(app)
    app.push(bottom)
    app.push(top)
    app.frame([key(pygame.K_a)], 0.016)
    assert len(top.events) == 1 and top.times == [0.016] and top.draws == 1
    assert bottom.events == [] and bottom.times == [] and bottom.draws == 0


def test_long_frames_are_capped(app):
    state = Recorder(app)
    app.push(state)
    app.frame([], 2.5)
    assert state.times == [settings.MAX_FRAME_TIME]


def test_popping_the_last_state_ends_the_game(app):
    app.running = True
    app.push(Recorder(app))
    app.pop()
    assert app.states == [] and not app.running
    app.frame([key(pygame.K_a)], 0.016)      # nothing left to call; must not fail


def test_the_close_button_ends_the_game(app):
    app.running = True
    app.push(Recorder(app))
    app.frame([pygame.event.Event(pygame.QUIT)], 0.016)
    assert not app.running


def test_start_opens_a_message_and_esc_comes_back(app):
    app.running = True
    title = TitleState(app)
    app.push(title)
    app.frame([key(pygame.K_RETURN)], 0.016)           # "Start" is selected at first
    assert isinstance(app.states[-1], MessageState)
    app.frame([key(pygame.K_ESCAPE)], 0.016)
    assert app.states == [title] and app.running


def test_quit_in_the_menu_ends_the_game(app):
    app.running = True
    app.push(TitleState(app))
    app.frame([key(pygame.K_DOWN), key(pygame.K_KP_ENTER)], 0.016)
    assert not app.running


def test_title_animation_follows_the_time(app):
    title = TitleState(app)
    app.push(title)
    for _ in range(30):
        app.frame([], 0.02)
    assert abs(title.time - 0.6) < 1e-9


def test_title_screen_draws_the_title(app):
    app.push(TitleState(app))
    app.frame([], 0.016)
    accent = pygame.Color(settings.ACCENT)
    width = settings.WINDOW_SIZE[0]
    hits = sum(app.screen.get_at((x, y)) == accent for x in range(0, width, 2) for y in range(110, 190, 2))
    assert hits > 100
```

**AFTER:** `../../tests/test_app.py` contains exactly the block above.

**Explanation:**
- `abs(title.time - 0.6) < 1e-9` instead of `== 0.6`: adding 0.02 thirty times gives a float that is
  extremely close to 0.6, but not necessarily equal. (Chapter 2 of the game itself teaches exactly
  this.)
- `sum(... == accent for ...)` counts `True` as 1.

**Verify:** `.\.venv\Scripts\python.exe -m pytest`
**Expected:** `12 passed`: the 4 from guide 00 and these 8. No window appears.
**Actual:** `12 passed` in the reference build, in about 4 seconds.
**Common failure:** `fixture 'app' not found`. Step 1.12 is missing or `conftest.py` is not in `tests`.

---

### IMPLEMENTATION STEP 1.14 — Insert a *Play* section into `../../README.md`

**Operation:** INSERT
**File:** `../../README.md`
**Where:** Between the *Set up* block and `## Check the code`.
**Source baseline:** Guide 00, Step 0.16.

**BEFORE (exact original neighboring lines copied from source):**

````markdown
.\.venv\Scripts\python.exe -m tools.check_setup
```

## Check the code
````

**Sources and API choice:** Markdown.

**Original method and explanation:** —

**Writing walkthrough:** After the closing fence of *Set up*, add an empty line, the heading `## Play`,
and a PowerShell block with the start command.

**CODE TO INSERT (entire code for this step):**

````markdown

## Play

```powershell
.\.venv\Scripts\python.exe main.py
```
````

**AFTER (the exact resulting surrounding code):**

````markdown
.\.venv\Scripts\python.exe -m tools.check_setup
```

## Play

```powershell
.\.venv\Scripts\python.exe main.py
```

## Check the code
````

**Explanation:** —

**Verify:** Open `../../README.md` in MyCodeEditor's Markdown preview.
**Expected:** Three sections: *Set up*, *Play*, *Check the code*.
**Actual:** The reference README contains the section.
**Do not change:** The other two sections.

---

### IMPLEMENTATION STEP 1.15 — Commit

**Operation:** — (git)
**File:** the repository
**Where:** Project root.
**Why:** Save the working loop.

**BEFORE (original source):** One commit (guide 00).

**Sources and API choice:** As in guide 00, Step 0.17.

**Original method and explanation:** —

**Writing walkthrough:** Run the tests and ruff, look at the list of changes, commit.

**CODE TO ADD (PowerShell):**

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
git add -A
git status --short
git commit -m "Added: Window, main loop and title screen (guide 01)"
```

**AFTER:** `git status --short` (before the commit) lists:

```text
M  README.md
A  main.py
A  playground/moving_box.py
M  pyquest/__init__.py
A  pyquest/app.py
M  pyquest/settings.py
A  pyquest/states/__init__.py
A  pyquest/states/base.py
A  pyquest/states/message.py
A  pyquest/states/title.py
A  pyquest/ui/__init__.py
A  pyquest/ui/text.py
M  tests/conftest.py
A  tests/test_app.py
```

**Explanation:** `M` = modified, `A` = added: four changed files, ten new ones.

**Verify:** `git log --oneline`
**Expected:** Two commits.
**Actual:** The reference build's change list had these 14 entries. No commit was made there.

---

### 6. Expected behavior and debugging

**Expected:**
- `python main.py` opens the title screen.
- Up/Down/W/S move the `> <` marker and wrap around.
- Enter on *Start* shows the message, and Enter or Esc returns.
- Enter on *Quit*, Esc on the title, or the close button ends the program.
- The title floats slowly.

**If something is wrong:**
1. **Nothing happens on key presses.** Is `handle` named exactly `handle`? A typo (`handel`) is not an
   error; the base class's empty method is simply used.
2. **The old frame stays visible under the new one.** `screen.fill(...)` is missing at the start of
   `draw`.
3. **The window does not close.** `App.frame` must check `pygame.QUIT`, and `run` must test
   `self.running` in its `while`.
4. **Movement speed changes with the computer.** Somewhere a value is added per frame instead of
   multiplied by `dt`.

### 7. Checkpoint

| | Status |
|---|---|
| **Taught** | The main loop (events, update, draw, flip); frame time with `Clock.tick`; capping `dt`; drawing text with render, get_rect and blit; keyword arguments passed through with `**`; the state stack; fake events and fixtures for tests |
| **Implemented** | Only in the scratch reference build, on top of the guide-00 reference |
| **Verified** | In the reference build: `12 passed`; ruff clean; `../../main.py` and `moving_box.py` ran offscreen and ended normally; screenshots of the title screen and the box matched the descriptions. Not run as visible windows |
| **Pending** | You typing it in and playing it in a real window |

**Next:** Guide 02 builds the pixel look:
- a 480 × 270 canvas, scaled by whole numbers, with fullscreen on F11
- the text layer at full resolution
- the first real fonts, with their licences entered in `../../assets/CREDITS.md`
