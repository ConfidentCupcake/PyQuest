# CHAPTER 2: The pixel canvas and the text layer

Guide 01 draws everything straight into a 960 × 540 window. This guide gives PyQuest its look:

- **a pixel canvas** of 480 × 270, which all world graphics are drawn on
- **whole-number scaling**: the canvas is enlarged ×2 in the normal window and ×4 on a 1080p monitor,
  with black bars around it when the window does not fit exactly
- **a resizable window**, and **fullscreen on F11**
- **a sharp text layer** on top, with JetBrains Mono, so text stays readable at every size
- **the first asset files**, with their licence entered in `../../assets/CREDITS.md`

At the end the title screen has:
- a blocky pixel title
- a framed menu panel
- a ground strip
- crisp menu text, in every window size and in fullscreen

**Baseline:**
- The project as guide 01 leaves it (two commits, 12 tests).
- `../../assets` holds only `CREDITS.md`.

**The reference build:** every step was typed into a scratch copy of the guide-01 project and run on
2026-12-18 with Python 3.14.10 and pygame-ce 2.5.8. **Actual** lines report that run.
- Windows were opened with SDL's dummy driver, whose "monitor" is 1024 × 768.
- The font in the reference build was the JetBrains Mono Regular that ships with CLion. It is the same
  family, but a slightly different build from the file you download in Step 2.2.
- Real fullscreen on your monitor was **not** tried.

**A note on the docs:** the pyga.me pages now describe pygame-ce 2.5.9, while your project has 2.5.8.
Every function this guide uses was run on 2.5.8.

---

## LESSON 2: Two layers

**Behavior:**
- All world graphics are drawn on a 480 × 270 surface, in *canvas pixels*.
- Every frame, that surface is enlarged by the biggest whole number that fits the window, and placed
  in the middle. The rest of the window is black.
- Text is drawn **after** the enlarging, directly on the window, with a real font at the enlarged size.
  Its position and size are still given in canvas pixels, so it moves and grows together with the
  pixel graphics.
- Headings that should look like pixel art (the title) are drawn on the canvas instead, without
  smoothing.
- The window can be resized. F11 switches to fullscreen and back.

### 1. From the behavior to the API

Search terms that lead to the right pages:
- *pygame pixel art scale up sharp*
- *pygame transform scale nearest neighbor*
- *pygame fullscreen toggle*
- *pygame resizable window*
- *pygame font file ttf*

The scaling functions are on the `transform` page. The window flags (`RESIZABLE`, `FULLSCREEN`) are in
the description of `display.set_mode`. Fonts from files are on the `font` page.

| Needed behavior | Module / member | Arguments and effect | Source |
|---|---|---|---|
| A small drawing surface | `pygame.Surface((480, 270))` | A new picture of that size, black | [Surface](https://pyga.me/docs/ref/surface.html#pygame.Surface) |
| Enlarge with hard pixel edges | `pygame.transform.scale_by(surface, 2)` | A new surface, twice as wide and high; no blending | [scale_by](https://pyga.me/docs/ref/transform.html#pygame.transform.scale_by) |
| Enlarge smoothly (for comparison) | `pygame.transform.smoothscale_by(surface, 2)` | Blends neighbouring pixels | [smoothscale_by](https://pyga.me/docs/ref/transform.html#pygame.transform.smoothscale_by) |
| A resizable window, fullscreen | `set_mode(size, pygame.RESIZABLE)`, `set_mode((0, 0), pygame.FULLSCREEN)` | Flags change the kind of window | [set_mode](https://pyga.me/docs/ref/display.html#pygame.display.set_mode) |
| The window's current size | `screen.get_size()` | `(width, height)` | [Surface.get_size](https://pyga.me/docs/ref/surface.html#pygame.Surface.get_size) |
| Boxes, frames, lines, shapes | `pygame.draw.rect`, `line`, `polygon` | Draw onto a surface | [draw.rect](https://pyga.me/docs/ref/draw.html#pygame.draw.rect), [draw.line](https://pyga.me/docs/ref/draw.html#pygame.draw.line), [draw.polygon](https://pyga.me/docs/ref/draw.html#pygame.draw.polygon) |
| A font from a file | `pygame.font.Font(path, size)` | `path` may be a `pathlib.Path` | [font.Font](https://pyga.me/docs/ref/font.html#pygame.font.Font) |
| Does the font have ä, ö, ü? | `font.metrics("äöü")` | `None` for each missing character | [Font.metrics](https://pyga.me/docs/ref/font.html#pygame.font.Font.metrics) |
| Download a file in PowerShell | `Invoke-WebRequest -Uri URL -OutFile FILE` | Saves the response to a file | [Invoke-WebRequest](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/invoke-webrequest?view=powershell-5.1#-outfile) |

**Our own design, not from a library:**
- `View` computes the scale and the canvas position.
- `Fonts` loads each font once.
- `pixel_text`, `screen_text` and `draw_panel` are helpers.
- `State.draw_world` and `State.draw_screen` replace guide 01's single `draw`.

The design document planned one method, `draw(world, screen)`. But the canvas must be enlarged
*between* the two layers, so the App needs to call the state twice. Two methods make that order
visible.

**Original declaration: `pygame.transform.scale_by` and `smoothscale_by`**

```text
scale_by(surface, factor, dest_surface=None) -> Surface
    Same as scale(), but scales by some factor, rather than taking the new size explicitly.
scale(surface, size, dest_surface=None) -> Surface
    Resizes the Surface to a new size, given as (width, height). This is a fast scale operation that
    does not sample the results.
smoothscale_by(surface, factor, dest_surface=None) -> Surface
```

- **"Does not sample the results"** is the sentence that matters. `scale` copies each source pixel into
  a block of target pixels and invents no in-between colours. That is exactly what pixel art needs.
- **`smoothscale`** blends neighbours, which is right for photos and wrong for pixel art. The small
  example shows both: the sharp picture has 6 colours and the smooth one 892 (counted in the reference
  run).
- **`factor`:** the scale as an `int`, for example `2`. A float such as `2.5` would also work (it gives
  1200 × 675), but then some canvas pixels become 2 window pixels wide and others 3, and the pixel art
  looks uneven. That is why `View` only uses whole numbers.
- **`dest_surface`:** stays `None`, so a new surface is made each frame. In the reference run that took
  about 0.7 ms at ×2 and 2.7 ms at ×4, well inside one frame (16.7 ms). Passing a prepared surface would
  save the new allocation; it isn't needed yet.

**Original declaration: `pygame.display.set_mode` (flags) and `toggle_fullscreen`**

```text
set_mode(size=(0, 0), flags=0, depth=0, display=0, vsync=0) -> Surface
    If no size is passed or is set to (0, 0), the created Surface will have the same size as the
    current screen resolution.
    pygame.FULLSCREEN    create a fullscreen display
    pygame.RESIZABLE     display window should be sizeable
toggle_fullscreen() -> int
    Note toggle_fullscreen() doesn't work on Windows unless the window size is in
    pygame.display.list_modes() or the window is created with the flag pygame.SCALED.
```

- **`RESIZABLE`:** the user may drag the window's edges. The window surface then has a new size.
  PyQuest asks for the size every frame (`screen.get_size()`), so it needs no extra event handling.
- **`(0, 0)` with `FULLSCREEN`:** a fullscreen display in the monitor's own resolution.
- **Why not `toggle_fullscreen()`?** The note above rules it out on Windows. 960 × 540 is usually not
  one of the monitor's modes, and `SCALED` is excluded because it would enlarge the text as well.
  Reading such notes *before* choosing a function saves a debugging session.
- **The same surface object:** calling `set_mode` again returns the *same* `Surface` object with a new
  size. In the reference run, the window surface before and after F11 was the same object (`is` was
  `True`). PyQuest still stores the return value, because that is what the docs promise.

**Original declaration: `pygame.draw.rect`, `line` and `polygon`**

```text
rect(surface, color, rect, width=0, border_radius=-1, ...) -> Rect
    width (int) -- (optional) used for line thickness or to indicate that the rectangle is to be filled
    if width == 0, (default) fill the rectangle
    if width > 0, used for line thickness
line(surface, color, start_pos, end_pos, width=1) -> Rect
polygon(surface, color, points, width=0) -> Rect
```

- **`rect`** is called twice for a panel: once with `width=0` (filled), then with `width=1` (a frame one
  canvas pixel wide, which becomes 2 window pixels at ×2).
- **`rect` as a tuple:** `(x, y, width, height)` works as well as a `pygame.Rect`.
- **`line`:** ends at `end_pos` inclusive, so a line across the canvas ends at `x = 479`, not 480.
- **`polygon`:** fills the shape through a list of points. The example's roof is a triangle.
- The other `border_*` parameters stay at their defaults (square corners, which suit pixel art).

**Original declaration: `pygame.font.Font` from a file, and `metrics`**

```text
Font(filename=None, size=20) -> Font
Font(pathlib.Path, size) -> Font
metrics(text, /) -> list
    None is entered in the list for each unrecognized character.
```

- **`Font(settings.TEXT_FONT, 16)`:** loads JetBrains Mono from `assets/fonts` at 16 pixels.
- **`size`** is the height in window pixels. PyQuest asks for `size × scale`, so text keeps its size
  relative to the canvas.
- **`metrics`** is how the tests prove that `ä ö ü ß Ä Ö Ü { } [ ]` exist in the font. A missing glyph
  would show as a box.

**What happens to old fonts:** a `Font` belongs to pygame's font module. After `pygame.quit()`, the
reference run's attempt to use an old font failed with:

```text
pygame.error: Invalid font (font module quit since font created)
```

The tests call `pygame.quit()` after every test. So fonts must not live in a global variable, where
they would survive into the next test; the App owns them.

### 2. Writing the small example, from the first line

The small example draws a tiny scene on a 160 × 90 canvas and shows it four times larger in a 640 × 360
window. Space switches between `scale_by` and `smoothscale_by`.

1. **Setup.** `init`, a 640 × 360 window, a caption. Then the canvas,
   `pygame.Surface((160, 90))`: exactly a quarter of the window in each direction.
2. **Two fonts.** `pixel_font` (16 px) for text *on the canvas*, and `label_font` (28 px) for text on
   the window. Both are created once, before the loop.
3. **State.** `smooth = False` decides the scaling method, and `running` the loop.
4. **Events.** `QUIT` ends the loop. A key press with `K_SPACE` flips `smooth` with `not`.
5. **The scene, in canvas pixels.** Fill the sky, then draw:
   - grass along the bottom (y 70 to 90)
   - the house body
   - a triangle roof with `polygon`
   - a door
   - the word *HOME*, rendered with `antialias=False`, because smoothing would add in-between colours
     that look blurry once enlarged
6. **Enlarge.** Depending on `smooth`, call `smoothscale_by` or `scale_by` with factor 4, and blit the
   result at `(0, 0)`. It covers the whole window.
7. **Text on the window.** A label rendered *with* smoothing, directly onto `screen`, after the enlarged
   canvas, so it lies on top and stays sharp.
8. **Show.** `flip()`; after the loop, `pygame.quit()`.

### 3. Complete small runnable example

`playground/pixel_canvas.py` (Step 2.1):

```python
"""A tiny pixel scene, enlarged four times, with sharp text on top. Space switches the scaling method."""
import pygame

pygame.init()
screen = pygame.display.set_mode((640, 360))
pygame.display.set_caption("Pixel canvas")
canvas = pygame.Surface((160, 90))           # the small picture everything is drawn on
pixel_font = pygame.font.Font(None, 16)      # for text on the canvas
label_font = pygame.font.Font(None, 28)      # for text on the window itself
clock = pygame.time.Clock()

smooth = False
running = True
while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            smooth = not smooth

    # 1. The scene, in canvas pixels: sky, grass, a house with a roof and a door, a sign
    canvas.fill((92, 148, 252))
    pygame.draw.rect(canvas, (56, 140, 64), (0, 70, 160, 20))
    pygame.draw.rect(canvas, (196, 120, 72), (60, 44, 36, 26))
    pygame.draw.polygon(canvas, (160, 48, 48), [(56, 44), (78, 30), (100, 44)])
    pygame.draw.rect(canvas, (60, 40, 30), (74, 56, 8, 14))
    canvas.blit(pixel_font.render("HOME", False, (255, 255, 255)), (4, 4))

    # 2. Enlarge the canvas four times and put it on the window
    if smooth:
        big = pygame.transform.smoothscale_by(canvas, 4)
    else:
        big = pygame.transform.scale_by(canvas, 4)
    screen.blit(big, (0, 0))

    # 3. Text drawn directly on the window, at full resolution
    method = "smoothscale_by: blurry" if smooth else "scale_by: sharp pixels"
    screen.blit(label_font.render(f"{method}   (Space switches)", True, (255, 255, 255)), (12, 330))
    pygame.display.flip()
pygame.quit()
```

**Run:**

```powershell
.\.venv\Scripts\python.exe playground\pixel_canvas.py
```

**Expected:**
- A blue sky, green grass and a brown house with a red roof, all in big square pixels.
- *HOME* in blocky white letters at the top left.
- At the bottom, smooth white text: *scale_by: sharp pixels*.
- Space makes every edge soft and changes the label to *smoothscale_by: blurry*. Space again makes it
  sharp.

**Actual:**
- Run offscreen twice (once with Space pressed in frame 3); both runs ended normally.
- The screenshots matched the description.
- The sharp version had 6 distinct colours and the smooth version 892.

**What it proves:** whole-number nearest-neighbour scaling, and text on top of the enlarged picture. It
does not handle resizing, fullscreen, bars or positions for the text; the project part adds those.

### 4. Applying the example to the project

- **The canvas becomes `App.world`**, created once, 480 × 270 (`settings.WORLD_SIZE`).
- **The factor 4 becomes a computed scale.** A small class `View` takes the window size and computes:
  - `scale`: the biggest whole number for which the enlarged canvas still fits, in both directions,
    and never less than 1
  - `rect`: where the enlarged canvas goes, centred in the window
  - `to_screen(point)`: turns a canvas point into a window point

  Examples (they are the tests in Step 2.22):

  | Window | Scale | Canvas at |
  |---|---|---|
  | 960 × 540 | 2 | (0, 0): no bars |
  | 1920 × 1080 | 4 | (0, 0) |
  | 1000 × 600 | 2 | (20, 30): bars of 20 and 30 pixels |
  | 1919 × 1080 | 3 | (239, 135): one pixel too narrow for 4 |
  | 300 × 200 | 1 | (−90, −35): bigger than the window, edges cut off |
- **Drawing becomes three steps in `App.draw`:**
  1. the state draws the world (`draw_world(world)`)
  2. the App fills the window black, enlarges the canvas and blits it at `view.rect`
  3. the state draws sharp text on top (`draw_screen(screen)`)

  The view is computed again every frame, so a resized window just works.
- **Text sizes and positions stay in canvas pixels.** `screen_text(..., "Start", 10, colour,
  center=(240, 150))` means "10 canvas pixels high, centred at canvas point (240, 150)". The helper loads
  the font at `10 × scale` and converts the point with `view.to_screen`. A screen never has to think
  about window pixels.
- **Fonts are cached.** Rendering at 20 px every frame would otherwise mean loading the font file 60
  times a second. `Fonts.get(path, size)` keeps every font it has loaded in a dictionary keyed by
  `(path, size)`. After F11 the scale changes, and the new size is loaded once.
- **Pixel headings** use `pixel_text`: pygame's built-in font, `antialias=False`, drawn on the canvas.
  The design leaves the choice of a real pixel font open until the art pack is picked (guide 05);
  until then, the built-in font without smoothing gives the blocky look. It has umlauts as well
  (checked with `metrics`).
- **F11** is handled by the App itself, before the states see events, because it must work on every
  screen.
- **A missing font** should be reported clearly, so `../../tools/check_setup.py` gets one more check.

### 5. Exact project implementation

| Sequence | Operation | File | Symbol/location | Why | Existing/new |
|---|---|---|---|---|---|
| 2.1 | CREATE | `playground/pixel_canvas.py` | whole file | The small example | new |
| 2.2 | CREATE (download) | `assets/fonts/JetBrainsMono-Regular.ttf`, `assets/fonts/OFL.txt` | — | The text font and its licence | new |
| 2.3 | INSERT | `../../assets/CREDITS.md` | table, new row | Record the font's source and licence | guide 00 |
| 2.4 | INSERT | `../../pyquest/settings.py` | end of file | Canvas size, colours, font path | guides 00/01 |
| 2.5 | CREATE | `pyquest/ui/view.py` | `View` | Scale and position of the canvas | new |
| 2.6 | CREATE | `pyquest/ui/fonts.py` | `Fonts` | Load each font once | new |
| 2.7 | REPLACE | `../../pyquest/ui/text.py` | whole file | Text on both layers | guide 01 |
| 2.8 | CREATE | `pyquest/ui/panel.py` | `draw_panel` | Framed boxes | new |
| 2.9 | REPLACE | `../../pyquest/states/base.py` | `State.draw` | Two drawing methods | guide 01 |
| 2.10 | INSERT | `../../pyquest/app.py` | imports | `Fonts`, `View` | guide 01 |
| 2.11 | REPLACE | `../../pyquest/app.py` | `App.__init__` | Resizable window, canvas, view, fonts | guide 01 |
| 2.12 | INSERT | `../../pyquest/app.py` | `App.toggle_fullscreen` | F11 | new |
| 2.13 | REPLACE | `../../pyquest/app.py` | `App.frame`, new `App.draw` | F11 key, two layers | guide 01 |
| 2.14 | REPLACE | `../../pyquest/states/message.py` | whole file | Panel and both layers | guide 01 |
| 2.15 | REPLACE | `../../pyquest/states/title.py` | imports | New helpers, layout constants | guide 01 |
| 2.16 | REPLACE | `../../pyquest/states/title.py` | `TitleState.__init__` | Fonts move to the App | guide 01 |
| 2.17 | REPLACE | `../../pyquest/states/title.py` | `TitleState.draw` | Both layers | guide 01 |
| 2.18 | INSERT | `../../tools/check_setup.py` | imports | `settings` | guide 00 |
| 2.19 | INSERT | `../../tools/check_setup.py` | `check()` | Font check | guide 00 |
| 2.20 | REPLACE | `../../tests/test_app.py` | `Recorder.draw` | New method name | guide 01 |
| 2.21 | REPLACE | `../../tests/test_app.py` | `test_title_screen_draws_the_title` | Check both layers | guide 01 |
| 2.22 | CREATE | `tests/test_view.py` | 10 tests | View, fonts, text size, F11 | new |
| 2.23 | — | git | commit | Save the state | — |

**Source baseline:** the files exactly as printed in `00_Setup.md` and `01_Window_Loop_States.md`. Every
**BEFORE** block is copied from there. If you changed a file in your own style (quotes, comments), find
the same lines in your version.

**Between Steps 2.9 and 2.17 the game does not start:** the states and the App use the new drawing
methods only once all of them are changed. The tests pass again after Step 2.22.

---

### IMPLEMENTATION STEP 2.1 — Create `playground/pixel_canvas.py`

**Operation:** CREATE
**File:** `playground/pixel_canvas.py`
**Where:** `playground` folder.
**Why:** The small example of section 3.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** See section 1: `Surface`, `scale_by`, `smoothscale_by`, `draw.rect` and
`draw.polygon`.

**Original method and explanation:** See section 1.

**Writing walkthrough:** As in section 2.

**CODE TO ADD (complete new file):**

```python
"""A tiny pixel scene, enlarged four times, with sharp text on top. Space switches the scaling method."""
import pygame

pygame.init()
screen = pygame.display.set_mode((640, 360))
pygame.display.set_caption("Pixel canvas")
canvas = pygame.Surface((160, 90))           # the small picture everything is drawn on
pixel_font = pygame.font.Font(None, 16)      # for text on the canvas
label_font = pygame.font.Font(None, 28)      # for text on the window itself
clock = pygame.time.Clock()

smooth = False
running = True
while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            smooth = not smooth

    # 1. The scene, in canvas pixels: sky, grass, a house with a roof and a door, a sign
    canvas.fill((92, 148, 252))
    pygame.draw.rect(canvas, (56, 140, 64), (0, 70, 160, 20))
    pygame.draw.rect(canvas, (196, 120, 72), (60, 44, 36, 26))
    pygame.draw.polygon(canvas, (160, 48, 48), [(56, 44), (78, 30), (100, 44)])
    pygame.draw.rect(canvas, (60, 40, 30), (74, 56, 8, 14))
    canvas.blit(pixel_font.render("HOME", False, (255, 255, 255)), (4, 4))

    # 2. Enlarge the canvas four times and put it on the window
    if smooth:
        big = pygame.transform.smoothscale_by(canvas, 4)
    else:
        big = pygame.transform.scale_by(canvas, 4)
    screen.blit(big, (0, 0))

    # 3. Text drawn directly on the window, at full resolution
    method = "smoothscale_by: blurry" if smooth else "scale_by: sharp pixels"
    screen.blit(label_font.render(f"{method}   (Space switches)", True, (255, 255, 255)), (12, 330))
    pygame.display.flip()
pygame.quit()
```

**AFTER:** `playground/pixel_canvas.py` contains exactly the block above.

**Explanation:** See section 3.

**Verify:** `.\.venv\Scripts\python.exe playground\pixel_canvas.py`, then press Space twice.
**Expected:** Sharp → blurry → sharp, as in section 3.
**Actual:** Both modes ran offscreen; 6 and 892 distinct colours.
**Common failure:** `ValueError` from `smoothscale_by` when the surface has fewer than 24 bits per pixel.
`pygame.Surface((160, 90))` creates 32 bits (checked), so this does not happen here.

---

### IMPLEMENTATION STEP 2.2 — Download the font and its licence

**Operation:** CREATE (download)
**File:** `assets/fonts/JetBrainsMono-Regular.ttf` and `assets/fonts/OFL.txt`
**Where:** New folder `assets/fonts`.
**Why:** The text layer needs a clear font with umlauts that PyQuest may ship.

**BEFORE (original source):** The folder does not exist.

**Sources and API choice:**
- JetBrains Mono is developed in the open on GitHub:
  [github.com/JetBrains/JetBrainsMono](https://github.com/JetBrains/JetBrainsMono).
  - The repository lists its licence as **SIL Open Font License 1.1**.
  - The file `OFL.txt` in the repository holds the full licence text.
- The font file is in the repository's folder
  [`fonts/ttf`](https://github.com/JetBrains/JetBrainsMono/blob/master/fonts/ttf/JetBrainsMono-Regular.ttf).
  The file page has a download button. The *raw* address below delivers the file itself.
- The latest release (v2.304, from 2023) is also a ZIP of about 5.6 MB with all weights. PyQuest
  needs only *Regular*, so this guide downloads the single file.
- The OFL allows using and shipping the font with a program, as long as the licence text goes with it.
  That is why `OFL.txt` goes into the same folder.

**Original method and explanation:**

```text
Invoke-WebRequest [-Uri] <Uri> [-OutFile <String>] ...
-OutFile: Specifies the output file for which this cmdlet saves the response body.
```

- `-Uri` is the address.
- `-OutFile` is where the file goes, relative to the current folder.
- `-UseBasicParsing` makes Windows PowerShell 5.1 skip the old Internet Explorer engine, which is not
  needed to save a file.

**Writing walkthrough:**
1. Create the folder.
2. Run one `Invoke-WebRequest` per file, from the project folder.
3. List the folder to check both files arrived.

**CODE TO ADD (PowerShell, from `C:\Users\DaSchuhbauer\PyQuest`):**

```powershell
New-Item -ItemType Directory -Force assets\fonts
Invoke-WebRequest -UseBasicParsing -Uri https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/fonts/ttf/JetBrainsMono-Regular.ttf -OutFile assets\fonts\JetBrainsMono-Regular.ttf
Invoke-WebRequest -UseBasicParsing -Uri https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/OFL.txt -OutFile assets\fonts\OFL.txt
Get-ChildItem assets\fonts
```

You can also download both files in the browser, from the repository page, and move them into
`assets\fonts`.

**AFTER:** `assets/fonts` contains `JetBrainsMono-Regular.ttf` and `OFL.txt`.

**Explanation:** Both files are committed in Step 2.23, so a fresh clone of your repository runs without
downloading anything.

**Verify:** `Get-ChildItem assets\fonts`
**Expected:**
- `JetBrainsMono-Regular.ttf` with a length of 270224 bytes
- `OFL.txt` with 4399 bytes

These are the sizes the GitHub API reported on 2026-12-18. If the repository changes, they may differ
slightly.

**Actual:**
- Both addresses answered `200` with these lengths (checked with a header request only).
- The reference build took the same family from CLion and `OFL.txt` from the address above.
- The two download commands themselves were **not** run.

**Common failure:** A file of a few hundred bytes that contains HTML: the address was copied from the
*file page* (`github.com/.../blob/...`) instead of the *raw* address. Use the addresses above.

---

### IMPLEMENTATION STEP 2.3 — Insert the font into `../../assets/CREDITS.md`

**Operation:** INSERT
**File:** `../../assets/CREDITS.md`
**Where:** As the first row of the table, after the `|---|---|---|` line.
**Source baseline:** Guide 00, Step 0.15.

**BEFORE (exact original neighboring lines copied from source):**

```markdown
| File or folder | Source | Licence |
|---|---|---|
```

**Sources and API choice:** The licence name as the repository states it (Step 2.2).

**Original method and explanation:** A Markdown table row: one line, cells between `|`.

**Writing walkthrough:** Name both files, link the source, name the licence, and say where its text is.

**CODE TO INSERT (entire code for this step):**

```markdown
| `fonts/JetBrainsMono-Regular.ttf`, `fonts/OFL.txt` | [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) | SIL Open Font License 1.1 (`fonts/OFL.txt`) |
```

**AFTER (the exact resulting surrounding code):**

```markdown
| File or folder | Source | Licence |
|---|---|---|
| `fonts/JetBrainsMono-Regular.ttf`, `fonts/OFL.txt` | [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) | SIL Open Font License 1.1 (`fonts/OFL.txt`) |
```

**Explanation:** Paths in this file are relative to `../../assets`.

**Verify:** MyCodeEditor's Markdown preview.
**Expected:** A table with one row.
**Actual:** The reference file contains the row.

---

### IMPLEMENTATION STEP 2.4 — Insert canvas, colours and font path into `../../pyquest/settings.py`

**Operation:** INSERT
**File:** `../../pyquest/settings.py`
**Where:** At the end of the file, after `ACCENT = (255, 204, 92)`.
**Source baseline:** Guide 01, Step 1.3.

**BEFORE (exact original neighboring lines copied from source):**

```python
# Colours as (red, green, blue), each from 0 to 255
BACKGROUND = (24, 20, 37)
TEXT = (236, 236, 244)
DIM = (140, 136, 160)
ACCENT = (255, 204, 92)
```

**Sources and API choice:**
- 480 × 270 is the design's canvas (design, section 9.1): ×2 gives 960 × 540, the window size from
  guide 01, and ×4 gives 1920 × 1080.
- `ASSET_DIR` already exists since guide 00. The `/` operator of `pathlib.Path` builds the font path
  from it.

**Original method and explanation:** Constants, as before.

**Writing walkthrough:**
1. An empty line.
2. A comment that names the guide.
3. `WORLD_SIZE`, then `BARS` (black), then four colours:
   - `PANEL`: a box's inside, slightly lighter than the background
   - `PANEL_EDGE`: its frame
   - `GROUND`: the dark green ground
   - `GROUND_EDGE`: its lighter top edge
4. Another comment.
5. `FONT_DIR` from `ASSET_DIR`, and `TEXT_FONT` from `FONT_DIR`.

**CODE TO INSERT (entire code for this step):**

```python

# The pixel canvas (guide 02). The world is drawn at this size and enlarged by a whole number.
WORLD_SIZE = (480, 270)
BARS = (0, 0, 0)            # around the canvas when the window does not fit it exactly
PANEL = (40, 34, 62)
PANEL_EDGE = (98, 86, 140)
GROUND = (34, 52, 44)
GROUND_EDGE = (62, 96, 70)

# Fonts (guide 02). None means pygame's built-in font.
FONT_DIR = ASSET_DIR / "fonts"
TEXT_FONT = FONT_DIR / "JetBrainsMono-Regular.ttf"
```

**AFTER (the exact resulting surrounding code):**

```python
# Colours as (red, green, blue), each from 0 to 255
BACKGROUND = (24, 20, 37)
TEXT = (236, 236, 244)
DIM = (140, 136, 160)
ACCENT = (255, 204, 92)

# The pixel canvas (guide 02). The world is drawn at this size and enlarged by a whole number.
WORLD_SIZE = (480, 270)
BARS = (0, 0, 0)            # around the canvas when the window does not fit it exactly
PANEL = (40, 34, 62)
PANEL_EDGE = (98, 86, 140)
GROUND = (34, 52, 44)
GROUND_EDGE = (62, 96, 70)

# Fonts (guide 02). None means pygame's built-in font.
FONT_DIR = ASSET_DIR / "fonts"
TEXT_FONT = FONT_DIR / "JetBrainsMono-Regular.ttf"
```

**Explanation:** `WINDOW_SIZE` stays `(960, 540)`. It is now only the size of the window at start-up; the
user may change it.

**Verify:** `.\.venv\Scripts\python.exe -c "from pyquest import settings; print(settings.TEXT_FONT.exists())"`
**Expected:** `True`
**Actual:** `True` in the reference build (the check in Step 2.19 reports it).
**Do not change:** Everything above the insertion.

---

### IMPLEMENTATION STEP 2.5 — Create `pyquest/ui/view.py`

**Operation:** CREATE
**File:** `pyquest/ui/view.py`
**Where:** `../../pyquest/ui` folder.
**Why:** One place that knows how big the canvas is shown and where.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- `pygame.Rect` and its `center` attribute
  ([Rect](https://pyga.me/docs/ref/rect.html#pygame.Rect); guide 01, section 1).
- `//` is floor division: it divides and drops the remainder, so `1919 // 480` is `3`.
- [`round`](https://docs.python.org/3.14/library/functions.html#round) without a second argument
  returns an `int`.

**Original method and explanation:** Our own class.

**Writing walkthrough:**
1. **Imports.** `pygame` for `Rect`, and `settings` for the canvas size.
2. **`__init__(window_size)`:**
   1. Unpack both sizes into four names, so the formula reads clearly.
   2. **The scale.** `window_w // world_w` is how many times the canvas fits horizontally, and
      `window_h // world_h` vertically. The smaller of the two fits both ways. `max(1, ...)` keeps it
      at least 1 for tiny windows.
   3. **The rectangle.** Make a `Rect` of the enlarged size at `(0, 0)`, then assign its `center` to
      the window's centre. `Rect` moves itself so the centre lands there, which gives equal bars on
      both sides.
3. **`to_screen(point)`.** Unpack the canvas point, multiply each coordinate by the scale, and add the
   canvas's top-left corner. `round` turns the result into whole window pixels.

**CODE TO ADD (complete new file):**

```python
"""Where the pixel canvas sits in the window."""
import pygame

from pyquest import settings


class View:
    """The canvas, enlarged by the biggest whole number that fits the window, and centred.

    Whatever the canvas does not cover stays in the colour settings.BARS.
    """

    def __init__(self, window_size):
        world_w, world_h = settings.WORLD_SIZE
        window_w, window_h = window_size
        self.scale = max(1, min(window_w // world_w, window_h // world_h))
        self.rect = pygame.Rect(0, 0, world_w * self.scale, world_h * self.scale)
        self.rect.center = (window_w // 2, window_h // 2)

    def to_screen(self, point) -> tuple[int, int]:
        """The window position of a point given in canvas pixels."""
        x, y = point
        return self.rect.x + round(x * self.scale), self.rect.y + round(y * self.scale)
```

**AFTER:** `pyquest/ui/view.py` contains exactly the block above.

**Explanation:** `View` does not import `App` and does not touch the window. It only does arithmetic, so
it can be tested without a display (the first two tests in Step 2.22 have no `app` parameter).

**Verify:** Step 2.22, `test_view_uses_the_biggest_whole_scale` (five window sizes) and
`test_canvas_points_become_window_points`.
**Expected:** They pass.
**Actual:** They passed.

---

### IMPLEMENTATION STEP 2.6 — Create `pyquest/ui/fonts.py`

**Operation:** CREATE
**File:** `pyquest/ui/fonts.py`
**Where:** `../../pyquest/ui` folder.
**Why:** Load each font file at each size once, and keep it exactly as long as the App.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- `pygame.font.Font(path, size)` (section 1).
- A dictionary whose keys are tuples. A tuple of a path (or `None`) and an int can be a key, because
  both are hashable ([dictionaries](https://docs.python.org/3.14/tutorial/datastructures.html#dictionaries)).

**Original method and explanation:** See "What happens to old fonts" in section 1.

**Writing walkthrough:**
1. **Imports.** Import `pygame`.
2. **The class.** Its docstring says *why* it is not a global.
3. **`__init__`** creates the empty dictionary `loaded`. It is public, so a test can count what was
   loaded.
4. **`get(path, size)`:**
   - Build the key.
   - Only when it is missing, load the font and store it.
   - In both cases, return the stored font.

**CODE TO ADD (complete new file):**

```python
"""Loading each font once."""
import pygame


class Fonts:
    """Loads every font file at every size the first time it is asked for, then keeps it.

    The App owns one Fonts object. A Font stops working when pygame shuts down, so the
    fonts must live exactly as long as the App, not in a global variable.
    """

    def __init__(self):
        self.loaded = {}

    def get(self, path, size: int) -> pygame.font.Font:
        """The font from the file at path (None: pygame's built-in font), size pixels high."""
        key = (path, size)
        if key not in self.loaded:
            self.loaded[key] = pygame.font.Font(path, size)
        return self.loaded[key]
```

**AFTER:** `pyquest/ui/fonts.py` contains exactly the block above.

**Explanation:** This pattern is called a *cache*: compute once, remember, reuse.
`functools.lru_cache` could do the same, but it would keep the fonts in a global place, which is
exactly what must not happen here.

**Verify:** Step 2.22, `test_fonts_are_loaded_once_per_size`.
**Expected:** Passes.
**Actual:** Passed.

---

### IMPLEMENTATION STEP 2.7 — Replace `../../pyquest/ui/text.py`

**Operation:** REPLACE
**File:** `../../pyquest/ui/text.py`
**Where:** The whole file.
**Source baseline:** Guide 01, Step 1.5.

**BEFORE / OLD (exact source block to replace):**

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

**Sources and API choice:**
- `Font.render`'s second parameter is `antialias` (guide 01, section 1).
- A [dict comprehension](https://docs.python.org/3.14/tutorial/datastructures.html#dictionaries),
  `{key: value for ... in ...}`, builds a new dictionary from an old one.

**Original method and explanation:** See guide 01, Step 1.5, for `draw_text`.

**Writing walkthrough:**
1. **`draw_text` keeps its job**, with a new parameter `antialias: bool = True` before `**position`.
   The default keeps every old call working. The signature becomes too long for one line, so it is
   split after `color,`.
2. **Import `settings`**, for `TEXT_FONT`.
3. **`pixel_text(world, fonts, text, size, color, **position)`:**
   - takes the built-in font (`None`) at `size` from the cache
   - calls `draw_text` with `False` for `antialias`
4. **`screen_text(screen, view, fonts, text, size, color, **position)`:**
   1. Load JetBrains Mono at `size * view.scale`.
   2. Build a new `position` dictionary in which every point is converted with `view.to_screen`.
      `{name: view.to_screen(point) for name, point in position.items()}` keeps each name (`center`,
      `topleft`, …) and changes only its value.
   3. Call `draw_text` with the converted positions.

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
"""Drawing text on the pixel canvas and on the sharp text layer."""
import pygame

from pyquest import settings


def draw_text(surface: pygame.Surface, font: pygame.font.Font, text: str, color, antialias: bool = True,
              **position) -> pygame.Rect:
    """Draw one line of text and return the rectangle it covers.

    position goes to Surface.get_rect, for example center=(480, 100) or topleft=(20, 20).
    """
    image = font.render(text, antialias, color)
    rect = image.get_rect(**position)
    surface.blit(image, rect)
    return rect


def pixel_text(world: pygame.Surface, fonts, text: str, size: int, color, **position) -> pygame.Rect:
    """Text on the pixel canvas: no smoothing, so it is enlarged in hard blocks like the rest of the world."""
    return draw_text(world, fonts.get(None, size), text, color, False, **position)


def screen_text(screen: pygame.Surface, view, fonts, text: str, size: int, color, **position) -> pygame.Rect:
    """Sharp text on the window. size and position are given in canvas pixels, like everything else.

    Use point names for the position (center, topleft, midbottom, ...): each one is converted
    to window pixels here, and the font is loaded at the enlarged size.
    """
    font = fonts.get(settings.TEXT_FONT, size * view.scale)
    position = {name: view.to_screen(point) for name, point in position.items()}
    return draw_text(screen, font, text, color, **position)
```

**AFTER (combined result with unchanged context):** `../../pyquest/ui/text.py` contains exactly the block
above.

**Explanation:**
- **Only point names work in `screen_text`.** `to_screen` expects an `(x, y)` pair, so `centerx=240`
  would fail with `TypeError: cannot unpack non-iterable int object`. The docstring says so.
- **Why `fonts` and `view` are parameters**, not taken from a global App: the helpers stay usable in
  tests with any view (Step 2.22 draws the same text with two views).

**Verify:** Step 2.22, `test_text_grows_with_the_scale`.
**Expected:** Passes.
**Actual:** Passed.

---

### IMPLEMENTATION STEP 2.8 — Create `pyquest/ui/panel.py`

**Operation:** CREATE
**File:** `pyquest/ui/panel.py`
**Where:** `../../pyquest/ui` folder.
**Why:** The title menu and the message screen both draw a framed box. Later screens (lessons, drills)
use it too.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** `pygame.draw.rect` with `width=0` and `width=1` (section 1).

**Original method and explanation:** See section 1.

**Writing walkthrough:** One function: fill the rectangle with `PANEL`, then draw the frame with
`PANEL_EDGE` and width `1`. The order matters; the other way round, the fill would cover the frame.

**CODE TO ADD (complete new file):**

```python
"""Panels: the boxes that menus and messages sit in."""
import pygame

from pyquest import settings


def draw_panel(world: pygame.Surface, rect: pygame.Rect) -> None:
    """A filled box with a frame one canvas pixel wide."""
    pygame.draw.rect(world, settings.PANEL, rect)
    pygame.draw.rect(world, settings.PANEL_EDGE, rect, 1)
```

**AFTER:** `pyquest/ui/panel.py` contains exactly the block above.

**Explanation:** Guide 05 can replace the two rectangles with a frame from the pixel-art pack, without
touching any screen.

**Verify:** Steps 2.14 and 2.17 use it; the screenshots show the frames.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 2.9 — Replace `State.draw` in `../../pyquest/states/base.py`

**Operation:** REPLACE
**File:** `../../pyquest/states/base.py`
**Where:** Class `State`, the method `draw` at the end of the file.
**Source baseline:** Guide 01, Step 1.7.

**BEFORE / OLD (exact source block to replace):**

```python
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the whole screen."""
```

**Sources and API choice:** Our own interface (section 4).

**Original method and explanation:** Like the other methods, both new ones have only a docstring and do
nothing by default.

**Writing walkthrough:** Replace the one method with two. Each docstring says what to draw on which
surface. The window `screen` is still passed in, never stored, because fullscreen may change it.

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
    def draw_world(self, world: pygame.Surface) -> None:
        """Draw the pixel layer on the 480 x 270 canvas. The App enlarges it afterwards."""

    def draw_screen(self, screen: pygame.Surface) -> None:
        """Draw sharp text on top of the enlarged canvas, using self.app.view to place it."""
```

**AFTER (combined result with unchanged context):**

```python
    def update(self, dt: float) -> None:
        """Move things on. dt is the time since the last frame, in seconds."""

    def draw_world(self, world: pygame.Surface) -> None:
        """Draw the pixel layer on the 480 x 270 canvas. The App enlarges it afterwards."""

    def draw_screen(self, screen: pygame.Surface) -> None:
        """Draw sharp text on top of the enlarged canvas, using self.app.view to place it."""
```

**Explanation:** A screen without text (later, a pure animation) leaves `draw_screen` alone.

**Verify:** Step 2.22 (all tests).
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 2.10 — Insert imports into `../../pyquest/app.py`

**Operation:** INSERT
**File:** `../../pyquest/app.py`
**Where:** After `from pyquest import settings`.
**Source baseline:** Guide 01, Step 1.8.

**BEFORE (exact original neighboring lines copied from source):**

```python
import pygame

from pyquest import settings
```

**Sources and API choice:** Steps 2.5 and 2.6.

**Original method and explanation:** —

**Writing walkthrough:** Two imports, in alphabetical order of the module.

**CODE TO INSERT (entire code for this step):**

```python
from pyquest.ui.fonts import Fonts
from pyquest.ui.view import View
```

**AFTER (the exact resulting surrounding code):**

```python
import pygame

from pyquest import settings
from pyquest.ui.fonts import Fonts
from pyquest.ui.view import View
```

**Explanation:** —

**Verify:** Step 2.13.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 2.11 — Replace `App.__init__`

**Operation:** REPLACE
**File:** `../../pyquest/app.py`
**Where:** Class `App`, method `__init__`.
**Source baseline:** Guide 01, Step 1.8.

**BEFORE / OLD (exact source block to replace):**

```python
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        self.screen = pygame.display.set_mode(settings.WINDOW_SIZE)
        self.clock = pygame.time.Clock()
        self.states = []
        self.running = False
```

**Sources and API choice:** `RESIZABLE` and `Surface` (section 1).

**Original method and explanation:** See section 1.

**Writing walkthrough:**
1. Add `pygame.RESIZABLE` to `set_mode`.
2. Then create four new attributes:
   1. `self.world`: the canvas, created once and drawn over every frame.
   2. `self.view`: a first `View` for the window size. States may read it before the first frame.
   3. `self.fonts`: the cache.
   4. `self.fullscreen = False`: remembers which mode is active.
3. The clock, the stack and `running` stay.

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        self.screen = pygame.display.set_mode(settings.WINDOW_SIZE, pygame.RESIZABLE)
        self.world = pygame.Surface(settings.WORLD_SIZE)    # the pixel canvas
        self.view = View(self.screen.get_size())
        self.fonts = Fonts()
        self.fullscreen = False
        self.clock = pygame.time.Clock()
        self.states = []
        self.running = False
```

**AFTER (combined result with unchanged context):**

```python
class App:
    """Owns the window and runs the main loop. The top state on the stack is the active screen."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        self.screen = pygame.display.set_mode(settings.WINDOW_SIZE, pygame.RESIZABLE)
        self.world = pygame.Surface(settings.WORLD_SIZE)    # the pixel canvas
        self.view = View(self.screen.get_size())
        self.fonts = Fonts()
        self.fullscreen = False
        self.clock = pygame.time.Clock()
        self.states = []
        self.running = False

    # --- the stack ---------------------------------------------------------
```

**Explanation:** `pygame.Surface(...)` without flags creates a surface in the display's format (32 bits
in the reference run), which makes blitting fast.

**Verify:** Step 2.22.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 2.12 — Insert `App.toggle_fullscreen`

**Operation:** INSERT
**File:** `../../pyquest/app.py`
**Where:** Between `quit` and the comment `# --- the loop ---`.
**Source baseline:** Guide 01, Step 1.8.

**BEFORE (exact original neighboring lines copied from source):**

```python
    def quit(self) -> None:
        self.running = False

    # --- the loop ----------------------------------------------------------
```

**Sources and API choice:** `set_mode((0, 0), FULLSCREEN)`, and why not `toggle_fullscreen()`
(section 1).

**Original method and explanation:** See section 1.

**Writing walkthrough:**
1. A section comment `# --- the window ---`, in the style of the other two.
2. The method:
   1. Flip `self.fullscreen` with `not`.
   2. If it is now on, call `set_mode` with `(0, 0)` and `FULLSCREEN`.
   3. Otherwise go back to the start size with `RESIZABLE`, exactly as in `__init__`.

**CODE TO INSERT (entire code for this step):**

```python

    # --- the window --------------------------------------------------------
    def toggle_fullscreen(self) -> None:
        """Switch between the whole monitor and a normal window."""
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(settings.WINDOW_SIZE, pygame.RESIZABLE)
```

**AFTER (the exact resulting surrounding code):**

```python
    def quit(self) -> None:
        self.running = False

    # --- the window --------------------------------------------------------
    def toggle_fullscreen(self) -> None:
        """Switch between the whole monitor and a normal window."""
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(settings.WINDOW_SIZE, pygame.RESIZABLE)

    # --- the loop ----------------------------------------------------------
```

**Explanation:** Coming back from fullscreen restores 960 × 540, even if you had resized the window
before. Remembering the old size would be one more attribute; it is not needed now.

**Verify:** Step 2.22, `test_f11_switches_fullscreen_and_back`.
**Expected:** Passes.
**Actual:** Passed. Under the dummy driver, fullscreen was 1024 × 768 with the `FULLSCREEN` flag set.

---

### IMPLEMENTATION STEP 2.13 — Replace `App.frame` and add `App.draw`

**Operation:** REPLACE
**File:** `../../pyquest/app.py`
**Where:** Class `App`, method `frame`. The new `draw` method follows it, before `run`.
**Source baseline:** Guide 01, Step 1.8.

**BEFORE / OLD (exact source block to replace):**

```python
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
```

**Sources and API choice:** `scale_by`, `fill` and `blit` (section 1); `View` (Step 2.5).

**Original method and explanation:** See section 1 and section 4.

**Writing walkthrough:**
1. **`frame`.** In the event loop, a new `elif` comes **before** the one that passes events on: a key
   press with `K_F11` toggles fullscreen and does not reach the state.

   The last line now calls `self.draw(...)` with the top state, instead of drawing itself.
2. **`draw(state)`:**
   1. Compute the view for the current window size.
   2. Let the state draw the world.
   3. Fill the window with the bar colour.
   4. Blit the enlarged canvas at `view.rect`.
   5. Let the state draw its text.

   Steps 3 and 4 need nothing from the state, so the App does them.

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
    def frame(self, events: list, dt: float) -> None:
        """One frame: events, update, draw. run() calls it; tests call it directly."""
        dt = min(dt, settings.MAX_FRAME_TIME)
        for event in events:
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.toggle_fullscreen()
            elif self.states:
                self.states[-1].handle(event)
        if self.states:
            self.states[-1].update(dt)
            self.draw(self.states[-1])

    def draw(self, state) -> None:
        """Both layers: the canvas, enlarged and centred, then the sharp text on top."""
        self.view = View(self.screen.get_size())
        state.draw_world(self.world)
        self.screen.fill(settings.BARS)
        self.screen.blit(pygame.transform.scale_by(self.world, self.view.scale), self.view.rect)
        state.draw_screen(self.screen)
```

**AFTER (combined result with unchanged context):**

```python
    # --- the loop ----------------------------------------------------------
    def frame(self, events: list, dt: float) -> None:
        """One frame: events, update, draw. run() calls it; tests call it directly."""
        dt = min(dt, settings.MAX_FRAME_TIME)
        for event in events:
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.toggle_fullscreen()
            elif self.states:
                self.states[-1].handle(event)
        if self.states:
            self.states[-1].update(dt)
            self.draw(self.states[-1])

    def draw(self, state) -> None:
        """Both layers: the canvas, enlarged and centred, then the sharp text on top."""
        self.view = View(self.screen.get_size())
        state.draw_world(self.world)
        self.screen.fill(settings.BARS)
        self.screen.blit(pygame.transform.scale_by(self.world, self.view.scale), self.view.rect)
        state.draw_screen(self.screen)

    def run(self, first_state) -> None:
```

**Explanation:**
- **The bars come for free:** the whole window is filled black, and the canvas covers only
  `view.rect`.
- **The canvas is never cleared by the App.** Each state's `draw_world` starts with `world.fill(...)`,
  just as screens did in guide 01.

**Verify:** Step 2.22.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 2.14 — Replace `../../pyquest/states/message.py`

**Operation:** REPLACE
**File:** `../../pyquest/states/message.py`
**Where:** The whole file.
**Source baseline:** Guide 01, Step 1.9.

**BEFORE / OLD (exact source block to replace):**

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

**Sources and API choice:** `draw_panel`, `pixel_text` and `screen_text` (Steps 2.7 and 2.8).

**Original method and explanation:** —

**Writing walkthrough:**
1. **Imports.** `draw_panel`, `pixel_text` and `screen_text` replace `draw_text`.
2. **`CENTER_X`.** A module constant: the canvas's horizontal middle, 240. All positions are canvas
   positions now, so there is no need to ask a surface for its width.
3. **`__init__`** loses its three fonts; the App's cache provides them.
4. **`handle`** stays.
5. **`draw_world`:**
   - background
   - a panel 400 × 110 canvas pixels
   - the heading as pixel text, 32 high
6. **`draw_screen`:**
   - the message, 9 canvas pixels high
   - the hint, 7 high, near the bottom

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
"""A screen with a heading and one line of text. Enter or Esc goes back."""
import pygame

from pyquest import settings
from pyquest.states.base import ENTER_KEYS, State
from pyquest.ui.panel import draw_panel
from pyquest.ui.text import pixel_text, screen_text

CENTER_X = settings.WORLD_SIZE[0] // 2


class MessageState(State):
    def __init__(self, app, heading: str, text: str):
        super().__init__(app)
        self.heading, self.text = heading, text

    def handle(self, event):
        if event.type == pygame.KEYDOWN and (event.key in ENTER_KEYS or event.key == pygame.K_ESCAPE):
            self.app.pop()

    def draw_world(self, world):
        world.fill(settings.BACKGROUND)
        draw_panel(world, pygame.Rect(40, 70, 400, 110))
        pixel_text(world, self.app.fonts, self.heading, 32, settings.ACCENT, center=(CENTER_X, 102))

    def draw_screen(self, screen):
        view, fonts = self.app.view, self.app.fonts
        screen_text(screen, view, fonts, self.text, 9, settings.TEXT, center=(CENTER_X, 145))
        screen_text(screen, view, fonts, "Enter or Esc: back", 7, settings.DIM, midbottom=(CENTER_X, 262))
```

**AFTER (combined result with unchanged context):** `../../pyquest/states/message.py` contains exactly the
block above.

**Explanation:** `view, fonts = self.app.view, self.app.fonts` only shortens the calls below. The
values are read every frame, so after F11 the new view is used at once.

**Verify:** After Step 2.17: `python main.py`, then Enter on *Start*.
**Expected:**
- a framed box
- *Start* in blocky yellow letters
- the message in clear monospace text inside the box
- the hint at the bottom

**Actual:** Matches the reference screenshot.

---

### IMPLEMENTATION STEP 2.15 — Replace the imports of `../../pyquest/states/title.py`

**Operation:** REPLACE
**File:** `../../pyquest/states/title.py`
**Where:** The last two import lines.
**Source baseline:** Guide 01, Step 1.10.

**BEFORE / OLD (exact source block to replace):**

```python
from pyquest.states.message import MessageState
from pyquest.ui.text import draw_text
```

**Sources and API choice:** Steps 2.7 and 2.8.

**Original method and explanation:** —

**Writing walkthrough:**
1. Keep the `MessageState` import, and replace the text import with the panel and the two text
   helpers.
2. After an empty line, add four layout constants:
   - the canvas size, unpacked into two names
   - its middle
   - `MENU_TOP`, the y of the first menu entry
   - `MENU_STEP`, the distance between entries

   The world and the text layer both use them: the marker square and the menu text must line up.

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
from pyquest.states.message import MessageState
from pyquest.ui.panel import draw_panel
from pyquest.ui.text import pixel_text, screen_text

WORLD_W, WORLD_H = settings.WORLD_SIZE
CENTER_X = WORLD_W // 2
MENU_TOP = 150      # canvas y of the first menu entry
MENU_STEP = 22      # canvas pixels between two entries
```

**AFTER (combined result with unchanged context):**

```python
from pyquest import settings
from pyquest.states.base import ENTER_KEYS, State
from pyquest.states.message import MessageState
from pyquest.ui.panel import draw_panel
from pyquest.ui.text import pixel_text, screen_text

WORLD_W, WORLD_H = settings.WORLD_SIZE
CENTER_X = WORLD_W // 2
MENU_TOP = 150      # canvas y of the first menu entry
MENU_STEP = 22      # canvas pixels between two entries


class TitleState(State):
```

**Explanation:** —

**Verify:** Step 2.17.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 2.16 — Replace `TitleState.__init__`

**Operation:** REPLACE
**File:** `../../pyquest/states/title.py`
**Where:** Class `TitleState`, method `__init__`.
**Source baseline:** Guide 01, Step 1.10.

**BEFORE / OLD (exact source block to replace):**

```python
    def __init__(self, app):
        super().__init__(app)
        self.title_font = pygame.font.Font(None, 96)
        self.font = pygame.font.Font(None, 40)
        self.small = pygame.font.Font(None, 26)
        self.selected = 0
        self.time = 0.0          # seconds since the screen opened; drives the animation
```

**Sources and API choice:** `Fonts` (Step 2.6).

**Original method and explanation:** —

**Writing walkthrough:** Delete the three font lines; keep the rest.

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
    def __init__(self, app):
        super().__init__(app)
        self.selected = 0
        self.time = 0.0          # seconds since the screen opened; drives the animation
```

**AFTER (combined result with unchanged context):**

```python
class TitleState(State):
    ITEMS = ("Start", "Quit")

    def __init__(self, app):
        super().__init__(app)
        self.selected = 0
        self.time = 0.0          # seconds since the screen opened; drives the animation

    def handle(self, event):
```

**Explanation:** `handle`, `choose` and `update` do not change at all. Only drawing changes in this guide.

**Verify:** Step 2.17.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 2.17 — Replace `TitleState.draw`

**Operation:** REPLACE
**File:** `../../pyquest/states/title.py`
**Where:** Class `TitleState`, method `draw`, the end of the file.
**Source baseline:** Guide 01, Step 1.10.

**BEFORE / OLD (exact source block to replace):**

```python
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

**Sources and API choice:** `draw.rect`, `draw.line` (section 1); `pixel_text`, `screen_text` and
`draw_panel`.

**Original method and explanation:** See section 1.

**Writing walkthrough:**
1. **`draw_world(world)`** draws everything that belongs to the pixel picture:
   1. **Background.**
   2. **The ground.** A rectangle 20 canvas pixels high along the bottom. Then a `line` in the lighter
      colour on its top row, from x 0 to x 479, the last pixel column.
   3. **The title.** `bob` is now **rounded** to whole canvas pixels and only ±3 high. The title then
      moves in 1-pixel steps (2 window pixels at ×2), as pixel art does, instead of gliding smoothly.
   4. **The panel.** Make a `Rect` of 120 × 60, centre it under the title, around the two entries, and
      draw it.
   5. **The marker.** A 4 × 4 square at the selected entry's height, inside the panel's left edge. It
      replaces guide 01's `> <`.
2. **`draw_screen(screen)`** draws everything that must stay sharp:
   - the subtitle
   - the entries (the selected one bright, the other dim), at the same canvas y as the marker
   - the hint, which now mentions F11

   It sits above the ground (`WORLD_H - 26`).

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
    def draw_world(self, world):
        world.fill(settings.BACKGROUND)
        # The ground: a strip along the bottom with a lighter top edge
        pygame.draw.rect(world, settings.GROUND, (0, WORLD_H - 20, WORLD_W, 20))
        pygame.draw.line(world, settings.GROUND_EDGE, (0, WORLD_H - 20), (WORLD_W - 1, WORLD_H - 20))
        # The title floats 3 canvas pixels up and down, in whole-pixel steps
        bob = round(math.sin(self.time * 2) * 3)
        pixel_text(world, self.app.fonts, settings.TITLE, 48, settings.ACCENT, center=(CENTER_X, 62 + bob))
        # The menu panel, and a small square in front of the selected entry
        panel = pygame.Rect(0, 0, 120, 60)
        panel.center = (CENTER_X, MENU_TOP + MENU_STEP // 2)
        draw_panel(world, panel)
        marker_y = MENU_TOP + self.selected * MENU_STEP
        pygame.draw.rect(world, settings.ACCENT, (panel.x + 14, marker_y - 2, 4, 4))

    def draw_screen(self, screen):
        view, fonts = self.app.view, self.app.fonts
        screen_text(screen, view, fonts, "Learn Python by playing", 8, settings.DIM, center=(CENTER_X, 98))
        for row, item in enumerate(self.ITEMS):
            color = settings.TEXT if row == self.selected else settings.DIM
            screen_text(screen, view, fonts, item, 10, color, center=(CENTER_X, MENU_TOP + row * MENU_STEP))
        screen_text(screen, view, fonts, "Up/Down: choose   Enter: confirm   F11: fullscreen   Esc: quit",
                    7, settings.DIM, midbottom=(CENTER_X, WORLD_H - 26))
```

**AFTER (combined result with unchanged context):**

```python
    def update(self, dt):
        self.time += dt

    def draw_world(self, world):
        world.fill(settings.BACKGROUND)
        # The ground: a strip along the bottom with a lighter top edge
        pygame.draw.rect(world, settings.GROUND, (0, WORLD_H - 20, WORLD_W, 20))
        pygame.draw.line(world, settings.GROUND_EDGE, (0, WORLD_H - 20), (WORLD_W - 1, WORLD_H - 20))
        # The title floats 3 canvas pixels up and down, in whole-pixel steps
        bob = round(math.sin(self.time * 2) * 3)
        pixel_text(world, self.app.fonts, settings.TITLE, 48, settings.ACCENT, center=(CENTER_X, 62 + bob))
        # The menu panel, and a small square in front of the selected entry
        panel = pygame.Rect(0, 0, 120, 60)
        panel.center = (CENTER_X, MENU_TOP + MENU_STEP // 2)
        draw_panel(world, panel)
        marker_y = MENU_TOP + self.selected * MENU_STEP
        pygame.draw.rect(world, settings.ACCENT, (panel.x + 14, marker_y - 2, 4, 4))

    def draw_screen(self, screen):
        view, fonts = self.app.view, self.app.fonts
        screen_text(screen, view, fonts, "Learn Python by playing", 8, settings.DIM, center=(CENTER_X, 98))
        for row, item in enumerate(self.ITEMS):
            color = settings.TEXT if row == self.selected else settings.DIM
            screen_text(screen, view, fonts, item, 10, color, center=(CENTER_X, MENU_TOP + row * MENU_STEP))
        screen_text(screen, view, fonts, "Up/Down: choose   Enter: confirm   F11: fullscreen   Esc: quit",
                    7, settings.DIM, midbottom=(CENTER_X, WORLD_H - 26))
```

**Explanation:** The title is still `settings.TITLE`, not a hard-coded string. Guide 03 replaces the
other English texts with language lookups.

**Verify:** `.\.venv\Scripts\python.exe main.py`
**Expected:**
- **Window:** 960 × 540.
- **Title:** *PyQuest* in large, blocky yellow letters, stepping gently up and down.
- **Menu:** the subtitle in grey monospace, and a framed panel with *Start* (bright) and *Quit* (dim),
  with a small yellow square beside the selected entry.
- **Bottom:** the key hint, and a dark green ground strip.
- **Resize:** drag the window larger. At 1440 × 810 or more the whole picture jumps to ×3, and in
  between black bars appear.
- **F11:** fills the monitor (on a 1920 × 1080 monitor ×4, no bars), and F11 again returns to
  960 × 540.

**Actual:**
- Offscreen runs matched the description: 960 × 540; F11 under the dummy driver gave 1024 × 768 with
  bars of 32 pixels left and right and 114 above and below; the message screen.
- Resizing by hand and real fullscreen were **not** tried.

**Common failure:** The title screen shows only black. The method is still named `draw`, so nothing
calls it: the App calls `draw_world` and `draw_screen`, and gets the base class's empty ones. Rename
it as shown.

---

### IMPLEMENTATION STEP 2.18 — Insert the `settings` import into `../../tools/check_setup.py`

**Operation:** INSERT
**File:** `../../tools/check_setup.py`
**Where:** After `from importlib.metadata import ...`.
**Source baseline:** Guide 00, Step 0.12.

**BEFORE (exact original neighboring lines copied from source):**

```python
import os
import sys
from importlib.metadata import PackageNotFoundError, version

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # must happen before pygame is imported
```

**Sources and API choice:** `settings.TEXT_FONT` (Step 2.4).

**Original method and explanation:**
- `pyquest.settings` imports only `os` and `pathlib`.
- The check therefore still runs when pygame is broken, which is the point of the script.

**Writing walkthrough:** One empty line (it separates standard-library imports from project imports),
then the import.

**CODE TO INSERT (entire code for this step):**

```python

from pyquest import settings
```

**AFTER (the exact resulting surrounding code):**

```python
import os
import sys
from importlib.metadata import PackageNotFoundError, version

from pyquest import settings

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # must happen before pygame is imported
```

**Explanation:** —

**Verify:** Step 2.19.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 2.19 — Insert the font check into `check()`

**Operation:** INSERT
**File:** `../../tools/check_setup.py`
**Where:** Function `check`, before `return problems`.
**Source baseline:** Guide 00, Step 0.12.

**BEFORE (exact original neighboring lines copied from source):**

```python
    for tool in ("pytest", "ruff"):
        if installed(tool) is None:
            problems.append(f"{tool} is missing: pip install -r requirements-dev.txt")
    return problems
```

**Sources and API choice:** [`Path.exists`](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.exists).

**Original method and explanation:** `exists()` returns `True` when the file is there.

**Writing walkthrough:** If the file does not exist, add one sentence naming the file, the folder, and
where to get it. `.name` is the last part of the path, the file name.

**CODE TO INSERT (entire code for this step):**

```python
    if not settings.TEXT_FONT.exists():
        problems.append(f"The font {settings.TEXT_FONT.name} is missing in assets/fonts: see guide 02")
```

**AFTER (the exact resulting surrounding code):**

```python
    for tool in ("pytest", "ruff"):
        if installed(tool) is None:
            problems.append(f"{tool} is missing: pip install -r requirements-dev.txt")
    if not settings.TEXT_FONT.exists():
        problems.append(f"The font {settings.TEXT_FONT.name} is missing in assets/fonts: see guide 02")
    return problems
```

**Explanation:** `test_environment_has_no_problems` from guide 00 calls `check()`, so the tests now also
fail clearly when the font is missing.

**Verify:** `.\.venv\Scripts\python.exe -m tools.check_setup`
**Expected:** `Setup OK.`; with the font moved away:
`PROBLEM: The font JetBrainsMono-Regular.ttf is missing in assets/fonts: see guide 02`.
**Actual:** Both, in the reference build.

---

### IMPLEMENTATION STEP 2.20 — Replace `Recorder.draw` in `../../tests/test_app.py`

**Operation:** REPLACE
**File:** `../../tests/test_app.py`
**Where:** Class `Recorder`, method `draw`.
**Source baseline:** Guide 01, Step 1.13.

**BEFORE / OLD (exact source block to replace):**

```python
    def draw(self, screen):
        self.draws += 1
```

**Sources and API choice:** Step 2.9.

**Original method and explanation:** —

**Writing walkthrough:** Only the name and parameter change. Counting `draw_world` calls proves that
the App drew the top state and not the one below.

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
    def draw_world(self, world):
        self.draws += 1
```

**AFTER (combined result with unchanged context):**

```python
    def update(self, dt):
        self.times.append(dt)

    def draw_world(self, world):
        self.draws += 1
```

**Explanation:** —

**Verify:** Step 2.22.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 2.21 — Replace the title drawing test

**Operation:** REPLACE
**File:** `../../tests/test_app.py`
**Where:** The last function, `test_title_screen_draws_the_title`.
**Source baseline:** Guide 01, Step 1.13.

**BEFORE / OLD (exact source block to replace):**

```python
def test_title_screen_draws_the_title(app):
    app.push(TitleState(app))
    app.frame([], 0.016)
    accent = pygame.Color(settings.ACCENT)
    width = settings.WINDOW_SIZE[0]
    hits = sum(app.screen.get_at((x, y)) == accent for x in range(0, width, 2) for y in range(110, 190, 2))
    assert hits > 100
```

**Sources and API choice:** `get_at` (guide 00); `view.to_screen` (Step 2.5).

**Original method and explanation:** —

**Writing walkthrough:** The test now checks each layer where it lives.
1. **Pixel layer.** Count accent-coloured pixels on the **canvas** (`app.world`), in the title band
   (canvas y 40 to 90).
2. **Text layer.** Convert the menu area, canvas (200, 140) to (280, 160), to window coordinates with
   `app.view`. Then count pixels on the **window** that have exactly the text colour. Antialiased text
   has the exact colour in the middle of its strokes.

**CODE TO REPLACE WITH / NEW (complete replacement):**

```python
def test_title_screen_draws_both_layers(app):
    app.push(TitleState(app))
    app.frame([], 0.016)
    accent = pygame.Color(settings.ACCENT)
    title_pixels = sum(app.world.get_at((x, y)) == accent for x in range(480) for y in range(40, 90))
    assert title_pixels > 300                       # the pixel title on the canvas
    text = pygame.Color(settings.TEXT)
    left, top = app.view.to_screen((200, 140))
    right, bottom = app.view.to_screen((280, 160))
    menu_pixels = sum(app.screen.get_at((x, y)) == text
                      for x in range(left, right) for y in range(top, bottom))
    assert menu_pixels > 20                         # "Start" in sharp text on the window
```

**AFTER (combined result with unchanged context):**

```python
def test_title_animation_follows_the_time(app):
    title = TitleState(app)
    app.push(title)
    for _ in range(30):
        app.frame([], 0.02)
    assert abs(title.time - 0.6) < 1e-9


def test_title_screen_draws_both_layers(app):
    app.push(TitleState(app))
    app.frame([], 0.016)
    accent = pygame.Color(settings.ACCENT)
    title_pixels = sum(app.world.get_at((x, y)) == accent for x in range(480) for y in range(40, 90))
    assert title_pixels > 300                       # the pixel title on the canvas
    text = pygame.Color(settings.TEXT)
    left, top = app.view.to_screen((200, 140))
    right, bottom = app.view.to_screen((280, 160))
    menu_pixels = sum(app.screen.get_at((x, y)) == text
                      for x in range(left, right) for y in range(top, bottom))
    assert menu_pixels > 20                         # "Start" in sharp text on the window
```

**Explanation:** The generator inside `sum(...)` is split over two lines inside the brackets, which
Python allows without a backslash.

**Verify:** Step 2.22.
**Expected:** —
**Actual:** —

---

### IMPLEMENTATION STEP 2.22 — Create `tests/test_view.py`

**Operation:** CREATE
**File:** `tests/test_view.py`
**Where:** `tests` folder.
**Why:** Pin down the scale rule, the font cache, the text size, the umlauts and F11.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- [`@pytest.mark.parametrize`](https://docs.pytest.org/en/stable/how-to/parametrize.html#pytest-mark-parametrize)
  runs one test function once per row of values.
- `Font.metrics` and `Surface.get_flags`
  ([get_flags](https://pyga.me/docs/ref/surface.html#pygame.Surface.get_flags)).

**Original method and explanation:**

```text
The builtin pytest.mark.parametrize decorator enables parametrization of arguments for a test function.
```

- **The first argument** is a string of parameter names, separated by commas.
- **The second** is a list of tuples, one tuple per run.
- **pytest reports each run separately**, for example
  `test_view_uses_the_biggest_whole_scale[window3-3-topleft3]`, so you see exactly which window size
  failed.

**Writing walkthrough:**
1. **Imports.** `pygame`, `pytest`, `settings`, `Fonts`, `screen_text` and `View`.
2. **The scale test**, parametrized with the five rows of the table in section 4. It checks the scale,
   the corner and the size.

   The fourth row is the interesting one: 1919 pixels are one too few for ×4. And
   `(1919 // 2) - 720` is 239, because `//` rounds down.
3. **The point test.** The corner of the canvas and its middle, in a 1000 × 600 window.
4. **The cache test.** The same key gives the *same object* (`is`), a different size gives a different
   one, and exactly two fonts are loaded.

   It needs the `app` fixture, because fonts need pygame to be initialised.
5. **The text-size test.** Draw the same text with a ×2 and a ×4 view:
   - the positions are 20 and 40
   - both font sizes are in the cache
   - the ×4 text is clearly wider

   It is not *exactly* twice as wide: fonts round every size differently. The reference run measured
   50 and 95 pixels.
6. **The umlaut test.** `metrics` of the special characters contains no `None`.
7. **The F11 test.** Two F11 presses through `app.frame`. After the first, the window has the
   `FULLSCREEN` flag (`&` tests one bit of the flags). After the second, it is back at `WINDOW_SIZE`.

**CODE TO ADD (complete new file):**

```python
"""Guide 02: the pixel canvas, its scaling, the fonts and fullscreen."""
import pygame
import pytest

from pyquest import settings
from pyquest.ui.fonts import Fonts
from pyquest.ui.text import screen_text
from pyquest.ui.view import View


@pytest.mark.parametrize("window, scale, topleft", [
    ((960, 540), 2, (0, 0)),          # the normal window
    ((1920, 1080), 4, (0, 0)),        # full HD fullscreen
    ((1000, 600), 2, (20, 30)),       # a little bigger: bars around the canvas
    ((1919, 1080), 3, (239, 135)),    # one pixel too narrow for 4; // rounds down
    ((300, 200), 1, (-90, -35)),      # smaller than the canvas: never below 1
])
def test_view_uses_the_biggest_whole_scale(window, scale, topleft):
    view = View(window)
    assert view.scale == scale
    assert view.rect.topleft == topleft
    assert view.rect.size == (480 * scale, 270 * scale)


def test_canvas_points_become_window_points():
    view = View((1000, 600))
    assert view.to_screen((0, 0)) == (20, 30)
    assert view.to_screen((240, 135)) == (500, 300)


def test_fonts_are_loaded_once_per_size(app):
    fonts = Fonts()
    assert fonts.get(None, 20) is fonts.get(None, 20)
    assert fonts.get(None, 20) is not fonts.get(None, 21)
    assert len(fonts.loaded) == 2


def test_text_grows_with_the_scale(app):
    small = screen_text(app.screen, View((960, 540)), app.fonts, "Hello", 8, settings.TEXT, topleft=(10, 10))
    big = screen_text(app.screen, View((1920, 1080)), app.fonts, "Hello", 8, settings.TEXT, topleft=(10, 10))
    assert small.topleft == (20, 20) and big.topleft == (40, 40)
    assert (settings.TEXT_FONT, 16) in app.fonts.loaded and (settings.TEXT_FONT, 32) in app.fonts.loaded
    assert big.width > 1.8 * small.width          # not exactly twice: fonts round each size differently


def test_umlauts_are_in_the_text_font(app):
    font = app.fonts.get(settings.TEXT_FONT, 16)
    assert None not in font.metrics("äöüßÄÖÜ{}[]")


def test_f11_switches_fullscreen_and_back(app):
    app.frame([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F11)], 0.016)
    assert app.fullscreen and app.screen.get_flags() & pygame.FULLSCREEN
    app.frame([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F11)], 0.016)
    assert not app.fullscreen and app.screen.get_size() == settings.WINDOW_SIZE
```

**AFTER:** `tests/test_view.py` contains exactly the block above.

**Explanation:**
- **No window opens in the F11 test**, because the dummy driver also handles fullscreen in memory.
- **The ×4 text is drawn on the ×2 window.** That is fine: the test looks only at the returned
  rectangles.

**Verify:**

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```

**Expected:** `22 passed`, made up of:
- 4 from guide 00
- 8 from guide 01
- 10 here (the parametrized test counts five times)

Then `All checks passed!`

**Actual:** `22 passed` in about 10 seconds; ruff clean. Every test that needs `app` spends about half
a second starting pygame.
**Common failure:** If 7 tests fail with `FileNotFoundError` or a check-setup problem, the font is
missing. Repeat Step 2.2.

---

### IMPLEMENTATION STEP 2.23 — Commit

**Operation:** — (git)
**File:** the repository
**Where:** Project root.
**Why:** Save the new look.

**BEFORE (original source):** Two commits (guides 00 and 01).

**Sources and API choice:** As in guide 00, Step 0.17.

**Original method and explanation:** git stores the `.ttf` file as binary; nothing needs configuring.

**Writing walkthrough:** Tests, ruff, then look at the list before committing.

**CODE TO ADD (PowerShell):**

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
git add -A
git status --short
git commit -m "Added: Pixel canvas, scaling, fullscreen and text layer (guide 02)"
```

**AFTER:** `git status --short` (before the commit) lists:

```text
M  assets/CREDITS.md
A  assets/fonts/JetBrainsMono-Regular.ttf
A  assets/fonts/OFL.txt
A  playground/pixel_canvas.py
M  pyquest/app.py
M  pyquest/settings.py
M  pyquest/states/base.py
M  pyquest/states/message.py
M  pyquest/states/title.py
A  pyquest/ui/fonts.py
A  pyquest/ui/panel.py
M  pyquest/ui/text.py
A  pyquest/ui/view.py
M  tests/test_app.py
A  tests/test_view.py
M  tools/check_setup.py
```

**Explanation:** Nine changed files and seven new ones. Your list may have more entries if your project
holds other files that are not ignored.

**Verify:** `git log --oneline`
**Expected:** Three commits.
**Actual:** The reference build's list had these 16 entries.

---

### 6. Expected behavior and debugging

**Expected:**
- The title screen from Step 2.17, sharp at every size.
- Bars only when the window is not a multiple of 480 × 270.
- F11 in and out of fullscreen on every screen, including the message.
- All keys from guide 01 work as before.

**If something is wrong:**
1. **The pixels look soft.** `smoothscale_by` was used, or a float scale (check `View.scale` is built
   from `//`).
2. **Text is tiny in fullscreen.** `screen_text` loads the font at `size` instead of
   `size * view.scale`.
3. **Text and panel drift apart when you resize.** A position was given in window pixels instead of
   canvas pixels, or `draw_screen` uses a view computed before the resize. The App must compute the
   view in `draw`, every frame.
4. **`pygame.error: Invalid font (font module quit since font created)` in the tests.** A font was
   stored outside the App (a module-level variable), so it survived `pygame.quit()`.
5. **F11 does nothing.** The `elif` for F11 is below `elif self.states:`. The state then receives the
   key first, and the F11 branch is never reached.

### 7. Checkpoint

| | Status |
|---|---|
| **Taught** | Two layers; nearest-neighbour versus smooth scaling; whole-number scale and centring with `Rect.center`; window flags, and reading a doc note before choosing `toggle_fullscreen`; fonts from files, `metrics`, and why a cache must live in the App; dict comprehensions; parametrized tests |
| **Implemented** | Only in the scratch reference build, on top of the guide-01 reference |
| **Verified** | In the reference build: `22 passed`; ruff clean; `check_setup` reports a missing font; `../../main.py` (title, message, F11 at 1024 × 768) and `pixel_canvas.py` (both modes) ran offscreen and matched the screenshots described. Not verified: a visible window, resizing by hand, real fullscreen, the two download commands |
| **Pending** | You typing guides 01 and 02 in, and trying the window and F11 on your monitor |

**Next:** Guide 03 adds the language tables:
- `t("key")`, with English as the fallback
- a language choice on first start
- a settings screen, where the language and fullscreen can be changed
