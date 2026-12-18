# CHAPTER 0: Project setup

This is the first guide of PyQuest milestone M1 (design: [PyQuest_Design.md](PyQuest_Design.md), section 14).
At the end of this guide you have:

- a folder `C:\Users\DaSchuhbauer\PyQuest` with its own git repository
- its own Python environment with pygame-ce, pytest and ruff
- a settings module, a setup check, the first four tests and the first commit

There is no window yet. Guide 01 opens it.

**Baseline:**
- `C:\Users\DaSchuhbauer\PyQuest` does not exist.
- `py -0p` lists Python 3.14 (the default), 3.13 and 3.12.
- Git 2.45.1 is installed, and your global git name is set.

**The reference build:**
- Every step was typed into a scratch copy and run on 2026-12-18 with Python 3.14.10.
- It installed pygame-ce 2.5.8 (SDL 2.32.10), pytest 9.2.0 and ruff 0.17.8.
- The outputs shown under **Actual** come from that run. Nothing was run in your real folder.

---

## Before you start: three stray environments in `MyCodeEditor\CodeQuest` (optional)

`MyCodeEditor\CodeQuest` contains three folders named `ENV_DIR`, `[--clear]` and `[--upgrade-deps]`. Each
is a complete virtual environment of about 14 MB. They came from the Code Quest setup guide, which printed
the usage line of `venv`:

```text
python -m venv [--clear] [--upgrade-deps] ENV_DIR
```

Typed exactly like that, `venv` treats all three words as folder names, because it accepts several target
folders (section 1 shows how to read such lines). The folders are not tracked by git and nothing uses them.

**To remove them** (permanent; they do not go to the recycle bin):

1. Look at what you are about to delete.
2. Delete the three folders.

In PowerShell, `[` and `]` are wildcard characters, so `-Path` would not find these names.
[`-LiteralPath`](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/remove-item#-literalpath)
takes the name exactly as written (see [about_Wildcards](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_wildcards)).

```powershell
Get-ChildItem -LiteralPath "$HOME\MyCodeEditor\CodeQuest\[--clear]", "$HOME\MyCodeEditor\CodeQuest\[--upgrade-deps]", "$HOME\MyCodeEditor\CodeQuest\ENV_DIR"
```

```powershell
Remove-Item -LiteralPath "$HOME\MyCodeEditor\CodeQuest\[--clear]", "$HOME\MyCodeEditor\CodeQuest\[--upgrade-deps]", "$HOME\MyCodeEditor\CodeQuest\ENV_DIR" -Recurse -Force
```

The first command should list `Include`, `Lib`, `Scripts` and `pyvenv.cfg` in each folder. Skip this
section if you want to keep them; PyQuest does not depend on it.

---

## LESSON 0: A project with its own interpreter, tests and history

**Behavior:**
- `C:\Users\DaSchuhbauer\PyQuest` is a git repository that ignores generated files.
- `.\.venv\Scripts\python.exe` is a Python with exactly the packages listed in `../../requirements.txt` and
  `requirements-dev.txt`.
- `python -m tools.check_setup` reports whether that environment is complete.
- `python -m pytest` runs the tests without opening a window.

### 1. From the behavior to the API

Put each need into words a search engine and the docs understand:
- "an isolated set of packages per project" → *virtual environment*
- "install a list of packages" → *pip requirements file*
- "which version of a package is installed" → *importlib.metadata version*
- "pygame without a window" → *SDL_VIDEODRIVER dummy*
- "pytest cannot import my package" → *pytest pythonpath*

| Needed behavior | Tool / module / member | Arguments and effect | Source and reason |
|---|---|---|---|
| A Python just for this project | `py -3.14 -m venv .venv` | Creates `.venv\Scripts\python.exe` with its own, empty `site-packages` | [venv](https://docs.python.org/3.14/library/venv.html), [Windows launcher `py`](https://docs.python.org/3.14/using/windows.html#launcher) |
| Install a fixed list of packages | `python -m pip install -r requirements-dev.txt` | Reads one requirement per line; `-r` inside the file includes another file | [Requirements File Format](https://pip.pypa.io/en/stable/reference/requirements-file-format/) |
| Ask which version is installed | `importlib.metadata.version(name)` | Returns the version string, or raises `PackageNotFoundError` | [importlib.metadata.version](https://docs.python.org/3.14/library/importlib.metadata.html#importlib.metadata.version) |
| Tell pygame-ce from the original pygame | `pygame.IS_CE` | The attribute exists only in pygame-ce | [pygame.IS_CE](https://pyga.me/docs/ref/pygame.html#pygame.IS_CE) |
| The SDL library pygame uses | `pygame.get_sdl_version()` | A tuple such as `(2, 32, 10)` | [pygame.get_sdl_version](https://pyga.me/docs/ref/pygame.html#pygame.get_sdl_version) |
| No welcome line on import | `PYGAME_HIDE_SUPPORT_PROMPT=1` | Must be set before `import pygame` | [pygame environment variables](https://pyga.me/docs/ref/pygame.html#environment-variables) |
| A display in tests without a window | `SDL_VIDEODRIVER=dummy` | SDL picks its video backend from this variable when the display starts | [pygame.display](https://pyga.me/docs/ref/display.html) |
| pytest finds `pyquest` and `tools` | `pythonpath = ["."]`, `testpaths = ["tests"]` | Adds the project folder to `sys.path`; collects tests only in `../../tests` | [confval-pythonpath](https://docs.pytest.org/en/stable/reference/reference.html#confval-pythonpath), [confval-testpaths](https://docs.pytest.org/en/stable/reference/reference.html#confval-testpaths) |
| Setup code for every test | `../../tests/conftest.py` | pytest loads it before the test modules in that folder | [conftest.py: local per-directory plugins](https://docs.pytest.org/en/stable/how-to/writing_plugins.html#conftest-py-local-per-directory-plugins) |
| Style check | ruff, `line-length`, `lint.select` | Line length 110; error groups E, F, W, B | [line-length](https://docs.astral.sh/ruff/settings/#line-length), [lint.select](https://docs.astral.sh/ruff/settings/#lint_select) |
| History | `git init -b main`, `../../.gitignore` | A repository whose first branch is `main`; generated files never get added | [git init](https://git-scm.com/docs/git-init), [gitignore](https://git-scm.com/docs/gitignore) |

**How to read a usage line**

The [venv documentation](https://docs.python.org/3.14/library/venv.html) prints this usage line
(Python 3.14, copied from the page):

```text
usage: venv [-h] [--system-site-packages] [--symlinks | --copies] [--clear]
            [--upgrade] [--without-pip] [--prompt PROMPT] [--upgrade-deps]
            [--without-scm-ignore-files]
            ENV_DIR [ENV_DIR ...]
```

It is a compact grammar, not a command to copy:

| Written as | Means | Example |
|---|---|---|
| `[--clear]` | optional: type `--clear` or leave it out; never type the brackets | `python -m venv --clear .venv` |
| `[--symlinks \| --copies]` | at most one of the two | `--copies` |
| `ENV_DIR` (capitals) | a placeholder: put your own value there | `.venv` |
| `[--prompt PROMPT]` | an option that takes a value | `--prompt pyquest` |
| `ENV_DIR [ENV_DIR ...]` | one or more values | `.venv` |

So `python -m venv [--clear] [--upgrade-deps] ENV_DIR` asks for three folders named `[--clear]`,
`[--upgrade-deps]` and `ENV_DIR`, which is exactly what happened in `MyCodeEditor\CodeQuest`. The
command we need is `py -3.14 -m venv .venv`: no options and one folder. The same rules apply to pip, git
and almost every command line tool.

One option matters even though we do not type it. `--without-scm-ignore-files` is described as *"Skips
adding SCM ignore files to the environment directory (Git is supported by default)."* Since Python 3.13,
`venv` therefore writes a `../../.gitignore` containing `*` into `.venv`, so git ignores the environment even
without our own `.gitignore`. We still list `.venv/` ourselves, so the rule is visible in the project.

**Original declaration: `importlib.metadata.version`**

```text
importlib.metadata.version(distribution_name)
    Return the installed distribution package version for the named distribution package.
    Raises PackageNotFoundError if the named distribution package is not installed in the
    current Python environment.
```

- **Documentation:** [importlib.metadata.version](https://docs.python.org/3.14/library/importlib.metadata.html#importlib.metadata.version),
  [PackageNotFoundError](https://docs.python.org/3.14/library/importlib.metadata.html#importlib.metadata.PackageNotFoundError).
  Module `importlib.metadata`, standard library.
- **Use case:** ask "is pygame-ce installed, and which version?" without importing it.
- **Parameter:** `distribution_name` is the name you install with pip (`"pygame-ce"`), not the name you
  import (`pygame`). This difference is the whole point here: pygame-ce and the original pygame are two
  distributions, but both are imported as `pygame`. Only the distribution name tells them apart.
- **Return value:** a string such as `"2.5.8"`. If the package is missing it raises an exception instead
  of returning `None`.
- **Our call:** `installed(name)` in `../../tools/check_setup.py` (Step 0.12) wraps it and turns the exception
  into `None`.

**Why both pygames cannot live in one environment** (our own check, not from the pygame-ce docs):
`importlib.metadata.files("pygame-ce")` lists `pygame/__init__.py`, so pygame-ce installs the same folder
`site-packages\pygame` as the original package. Installing one overwrites the other's files, and
uninstalling one deletes files the other needs. That is why the setup check reports it as a problem. In
a fresh `.venv` it cannot happen.

**Original declarations: pygame-ce version information**

```text
pygame.IS_CE            exists if current pygame is pygame-ce
get_sdl_version(linked=True) -> major, minor, patch
    Returns the three version numbers of the SDL library.
```

- **Documentation:** [pygame.IS_CE](https://pyga.me/docs/ref/pygame.html#pygame.IS_CE),
  [pygame.get_sdl_version](https://pyga.me/docs/ref/pygame.html#pygame.get_sdl_version).
- **Use case:** `hasattr(pygame, "IS_CE")` proves that `import pygame` really loaded pygame-ce.
  `get_sdl_version()` shows the SDL library underneath: SDL does the actual window, keyboard and sound
  work.
- **Parameter:** `linked=True` (the default) means the SDL that is actually loaded, which is the one we
  want. We call it without arguments.

**Original documentation: `PYGAME_HIDE_SUPPORT_PROMPT`** (from the
[environment variables section](https://pyga.me/docs/ref/pygame.html#environment-variables)):

```text
PYGAME_HIDE_SUPPORT_PROMPT - Set to "1" to hide the prompt.
    This stops the welcome message popping up in the console that tells you which version of
    python, pygame & SDL you are using. Must be set before importing pygame.
```

"Before importing" is the important part. We set it with `os.environ.setdefault(...)` at the top of
`../../tools/check_setup.py` and `tests/conftest.py`, before anything imports pygame.
`setdefault` keeps a value you may have set yourself.

**`SDL_VIDEODRIVER`:** the [pygame.display page](https://pyga.me/docs/ref/display.html) says that it *"can
be set to control which backend is used"* before the display module is initialised. The value `dummy`
is SDL's backend that draws into memory and shows nothing. The display page's list does not mention it;
the test in Step 0.14 proves that it works with pygame-ce 2.5.8 (**Actual:** passed). Later guides test
whole game screens this way.

### 2. Writing the small example, from the first line

The first program answers one question: does this environment really contain pygame-ce?

1. Start with `import sys`, because the Python version lives in `sys.version`.
2. Then `from importlib.metadata import version`, to ask pip's records for the installed version of
   `"pygame-ce"`.
3. Then `import pygame`. This line alone already proves that the import works.
4. Print three lines:
   - The Python version. `sys.version` is a long string such as `3.14.10 (tags/...) [MSC v.1944 64 bit]`,
     and `.split()[0]` keeps the part before the first space.
   - The pygame-ce version from the metadata, and the SDL version.
     `pygame.get_sdl_version()` returns a tuple of three numbers. `map(str, ...)` turns each into text,
     and `".".join(...)` glues them with dots.
   - Whether `pygame.IS_CE` exists.

The example deliberately does **not** set `PYGAME_HIDE_SUPPORT_PROMPT`, so you see pygame's welcome line
once and know what the project version hides.

### 3. Complete small runnable example

`../../playground/versions.py` (it is Step 0.7 of the project, so you type it only once):

```python
import sys
from importlib.metadata import version

import pygame

print("Python", sys.version.split()[0])
print("pygame-ce", version("pygame-ce"), "| SDL", ".".join(map(str, pygame.get_sdl_version())))
print("This is pygame-ce:", hasattr(pygame, "IS_CE"))
```

**Run** from `C:\Users\DaSchuhbauer\PyQuest`, after Step 0.6:

```powershell
.\.venv\Scripts\python.exe playground\versions.py
```

**Expected:**

```text
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.14.10)
Python 3.14.10
pygame-ce 2.5.8 | SDL 2.32.10
This is pygame-ce: True
```

The first line is pygame's welcome message, printed by `import pygame`. Newer patch versions are fine.

- **Actual:** exactly these four lines in the reference build.
- **What it proves:** pygame-ce imports and SDL loads. It does not prove that a window opens; guide 01
  does that.

### 4. Applying the example to the project

The example prints, but nobody checks what it prints. The project needs more:

- **`../../tools/check_setup.py`** turns the example into a checker. `check()` returns a list of problems in
  plain sentences, and `main()` prints a report and exits with 1 when the list is not empty. The same
  `check()` is used by a test, so `pytest` fails on a broken environment. It also checks for the
  original `pygame`, which the example cannot notice: with both installed, `import pygame` may load
  either one.
- **`../../requirements.txt`, `requirements-dev.txt`, `pyproject.toml`:**
  - the requirements files record what to install
  - `../../pyproject.toml` tells pytest and ruff how to behave

  PyQuest is a program, not a library you publish, so `../../pyproject.toml` has no `[project]` table.
- **`../../pyquest/settings.py`** holds the values every later module agrees on: the name, the folders and the
  languages. It creates nothing on import. A module that writes to your disk just because it was
  imported would also do that in every test.
- **`../../tests/conftest.py`** sets the two environment variables for all tests, before any test imports
  pygame.
- **`../../.gitignore`** comes **before** the environment, so that `git status` never shows thousands of venv
  files, not even once.

### 5. Exact project implementation

| Sequence | Operation | File | Symbol/location | Why | Existing/new |
|---|---|---|---|---|---|
| 0.1 | CREATE | `PyQuest\` and subfolders | folders | Everything lives here | Confirmed absent |
| 0.2 | CREATE | `.git\` | repository | History from the first file on | new |
| 0.3 | CREATE | `../../.gitignore` | whole file | Keep generated files out of git | new |
| 0.4 | CREATE | `../../requirements.txt` | whole file | What the game needs | new |
| 0.5 | CREATE | `../../requirements-dev.txt` | whole file | What development needs | new |
| 0.6 | CREATE | `.venv\` | environment | Isolated packages | new |
| 0.7 | CREATE | `../../playground/versions.py` | whole file | The small example | new |
| 0.8 | CREATE | `../../pyproject.toml` | whole file | pytest and ruff settings | new |
| 0.9 | CREATE | `../../pyquest/__init__.py` | whole file | The game's package | new |
| 0.10 | CREATE | `../../pyquest/settings.py` | whole file | Name, folders, languages | new |
| 0.11 | CREATE | `../../tools/__init__.py` | empty file | `python -m tools.…` | new |
| 0.12 | CREATE | `../../tools/check_setup.py` | whole file | Setup check | new |
| 0.13 | CREATE | `../../tests/conftest.py` | whole file | Test environment | new |
| 0.14 | CREATE | `../../tests/test_setup.py` | whole file | First tests | new |
| 0.15 | CREATE | `../../assets/CREDITS.md` | whole file | Licence list for assets | new |
| 0.16 | CREATE | `../../README.md` | whole file | How to set up and test | new |
| 0.17 | — | git | first commit | Save the state | new |

**Source baseline:** no existing source; every file is new.

Write the files in MyCodeEditor (*Open Folder* → `C:\Users\DaSchuhbauer\PyQuest`) or any editor that
saves UTF-8. Run every command in PowerShell from the project folder.

---

### IMPLEMENTATION STEP 0.1 — Create the project folders

**Operation:** CREATE
**File:** `C:\Users\DaSchuhbauer\PyQuest\` with the subfolders `pyquest`, `tests`, `tools`, `playground` and `assets`
**Where:** Your user folder, next to `MyCodeEditor` and `Pygame_Linux_Test`.
**Why:** PyQuest is a project of its own with its own repository (design, section 2).

**BEFORE (original source):** The folder does not exist.

**Sources and API choice:** `New-Item -ItemType Directory -Force` creates every folder in the list, and
any missing parent folder on the way. It does nothing if a folder already exists.

**Original method and explanation:** Not a Python API. One command creates all folders at once, so none
is forgotten.

**Writing walkthrough:**
- `cd $HOME` goes to `C:\Users\DaSchuhbauer`.
- One `New-Item` creates the five subfolders; `-Force` also creates `PyQuest` itself.
- `cd PyQuest` enters the project. Every later command runs from here.

The other folders of the design (`content`, `pyquest\states`, `pyquest\ui`, …) are created by the guides
that first put a file into them. Git only tracks files, so empty folders would not be saved anyway.

**CODE TO ADD (PowerShell):**

```powershell
cd $HOME
New-Item -ItemType Directory -Force PyQuest\pyquest, PyQuest\tests, PyQuest\tools, PyQuest\playground, PyQuest\assets
cd PyQuest
```

**AFTER:**

```text
PyQuest/
├── assets/
├── playground/
├── pyquest/
├── tests/
└── tools/
```

**Explanation:**
- `pyquest` is the game's package. It is named like the project but in lower case, as Python packages
  usually are.
- `playground` holds the small examples of every guide.

**Verify:** `Get-ChildItem -Directory -Name`
**Expected:** `assets`, `playground`, `pyquest`, `tests`, `tools`
**Actual:** The reference build has the same five folders.
**Common failure:** Running `New-Item` from another folder creates `PyQuest` there. `Get-Location` shows
where you are.

---

### IMPLEMENTATION STEP 0.2 — Create the git repository

**Operation:** CREATE
**File:** `.git\` (generated, never edited by hand)
**Where:** Project root.
**Why:** Every guide ends with a commit, so you can always go back to the last working state.

**BEFORE (original source):** No repository.

**Sources and API choice:** [`git init`](https://git-scm.com/docs/git-init) creates the repository.
`-b main` is the short form of `--initial-branch=main`; it names the first branch `main`, like
MyCodeEditor's.

**Original method and explanation:** In the git-init usage line, `[-b <branch-name> | --initial-branch=<branch-name>]`
follows the same rules as in section 1. Square brackets mean optional, `|` means "one of them", and
`<branch-name>` is a placeholder for your own value.

**Writing walkthrough:** Run `git init -b main` in the project folder. Your name and e-mail for commits
come from your global git settings, which are already set.

**CODE TO ADD (PowerShell):**

```powershell
git init -b main
```

**AFTER:** `git status` prints `On branch main`, `No commits yet`, and lists nothing, because the folders
are still empty.

**Explanation:** The repository lives in the hidden `.git` folder. Deleting that folder deletes the
history, but not your files.

**Verify:** `git status`
**Expected:** `On branch main` and `No commits yet`
**Actual:** Same in the reference build.
**Common failure:** `git: The term 'git' is not recognized`. Git is not on `PATH` in this terminal. Open
a new terminal after installing Git.

---

### IMPLEMENTATION STEP 0.3 — Create `../../.gitignore`

**Operation:** CREATE
**File:** `../../.gitignore`
**Where:** Project root.
**Why:** Before anything is generated, tell git which files must never be added.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** [gitignore](https://git-scm.com/docs/gitignore). Each line is a pattern. A
trailing `/` matches only folders, and `*` matches any characters. Lines starting with `#` are
comments.

**Original method and explanation:** Not an API; a plain text file that git reads on every `git status`
and `git add`.

**Writing walkthrough:** Group the patterns by where the files come from:
- Python writes `__pycache__` folders and `.pyc` files when it imports a module.
- The environment `.venv` and the caches of pytest and ruff are created by tools.
- `build` and `dist` are created by PyInstaller in milestone M7. Listing them now costs nothing.

**CODE TO ADD (complete new file):**

```gitignore
# Python's compiled files
__pycache__/
*.pyc

# The virtual environment and tool caches
.venv/
.pytest_cache/
.ruff_cache/

# Built programs (made by PyInstaller in a later milestone)
build/
dist/
```

**AFTER:** `../../.gitignore` contains exactly the block above.

**Explanation:** Without this file, the first `git add -A` after Step 0.6 would try to add the whole
environment.

**Verify:** `git status --short`
**Expected:** `?? .gitignore`
**Actual:** Same in the reference build.
**Common failure:** An editor saving the file as `.gitignore.txt`. `Get-ChildItem -Force` shows the real
name.

---

### IMPLEMENTATION STEP 0.4 — Create `../../requirements.txt`

**Operation:** CREATE
**File:** `../../requirements.txt`
**Where:** Project root.
**Why:** The one package the game needs to run. Milestone M7's exe build installs from this file.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** [Requirements File Format](https://pip.pypa.io/en/stable/reference/requirements-file-format/):
one requirement per line, `#` for comments. A requirement is a name plus an optional version range.

**Original method and explanation:** `pygame-ce>=2.5.8,<3` means "2.5.8 or newer, but not 3.0 or newer".
A major version may change APIs, so it should only arrive when you decide to update.

**Writing walkthrough:** Write a comment that says what the file is for, then the single line for
pygame-ce. Use the distribution name `pygame-ce`, not `pygame`, which would install the original
package.

**CODE TO ADD (complete new file):**

```text
# What PyQuest needs to run
pygame-ce>=2.5.8,<3
```

**AFTER:** `../../requirements.txt` contains exactly these two lines.

**Explanation:** pandas (design, chapter 12) is not listed. The game itself never imports it; only your
own programs in chapter 12 use it, and that chapter installs it.

**Verify:** Step 0.6 installs from this file.
**Expected:** See Step 0.6.
**Actual:** Installed pygame-ce 2.5.8 in the reference build.
**Common failure:** Writing `pygame` instead of `pygame-ce`.

---

### IMPLEMENTATION STEP 0.5 — Create `../../requirements-dev.txt`

**Operation:** CREATE
**File:** `../../requirements-dev.txt`
**Where:** Project root.
**Why:** The tools for developing: pytest runs the tests, ruff checks the style.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** The same [file format](https://pip.pypa.io/en/stable/reference/requirements-file-format/).
A line `-r requirements.txt` includes the other file, so one install command gets everything.

**Original method and explanation:** `-r` is the same option as on the command line
(`pip install -r file`). Inside a requirements file, its path is relative to the file that contains it.

**Writing walkthrough:** First the comment, then `-r requirements.txt` so the game's own package comes
along. Then pytest and ruff with the versions that were current when this guide was written as the
minimum.

**CODE TO ADD (complete new file):**

```text
# What you need to develop and test PyQuest
-r requirements.txt
pytest>=9
ruff>=0.17
```

**AFTER:** `../../requirements-dev.txt` contains exactly these four lines.

**Explanation:** Splitting "run" from "develop" keeps the exe build of M7 small: it installs only
`../../requirements.txt`.

**Verify:** Step 0.6.
**Expected:** See Step 0.6.
**Actual:** Installed pytest 9.2.0 and ruff 0.17.8 in the reference build.
**Common failure:** A typo in the `-r` path gives `Could not open requirements file`.

---

### IMPLEMENTATION STEP 0.6 — Create the environment and install the packages

**Operation:** CREATE
**File:** `.venv\` (generated, never edited by hand)
**Where:** Project root.
**Why:** Every later command uses `.\.venv\Scripts\python.exe`, so the game always runs with exactly the
packages from the two requirement files.

**BEFORE (original source):** No `.venv` folder.

**Sources and API choice:**
- `py -3.14` is the [Windows Python launcher](https://docs.python.org/3.14/using/windows.html#launcher);
  it starts the 3.14 interpreter that `py -0p` lists.
- `-m venv .venv` follows the usage line from section 1: no options, one `ENV_DIR`.
- `-m pip` runs the pip that belongs to exactly that interpreter.

**Original method and explanation:** See "How to read a usage line" in section 1. `.venv` is the only
argument.

**Writing walkthrough:**
1. Create the environment with the launcher. This gives you 3.14 even when another Python comes first
   on `PATH`.
2. Call the new environment's interpreter by its full relative path and upgrade pip, because an older
   pip may not know the newest wheels.
3. Install everything from `../../requirements-dev.txt`, which pulls in `requirements.txt` through `-r`.

You do not need `Activate.ps1`. Calling `.\.venv\Scripts\python.exe` directly always uses the right
interpreter and does not depend on PowerShell's script policy.

**CODE TO ADD (PowerShell):**

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

**AFTER:**
- `.venv\Scripts\python.exe` exists.
- `.\.venv\Scripts\python.exe -m pip list` shows pygame-ce, pytest and ruff, plus their helpers:
  colorama, iniconfig, packaging, pluggy, Pygments.

**Explanation:**
- pip installs the newest versions that match the ranges.
- `.venv\.gitignore` (written by `venv` itself, see section 1) contains `*`, so even without Step 0.3
  git would ignore the environment.

**Verify:** `git status --short`
**Expected:** Still only the three files of Steps 0.3–0.5 (`?? .gitignore`, `?? requirements-dev.txt`,
`?? requirements.txt`), and no `.venv`.
**Actual:** The reference build needed 51 seconds for the three commands, and `git status` showed no
`.venv` entry.
**Common failure:** `No matching distribution found for pygame-ce`. The interpreter is not 3.14 or not
64-bit. `.\.venv\Scripts\python.exe -c "import sys; print(sys.version)"` shows which one it is.

---

### IMPLEMENTATION STEP 0.7 — Create `../../playground/versions.py` and run it

**Operation:** CREATE
**File:** `../../playground/versions.py`
**Where:** `playground` folder.
**Why:** The small example of section 3: the first proof that pygame-ce works here.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** As explained in section 1: `importlib.metadata.version`,
`pygame.get_sdl_version`, `pygame.IS_CE`.

**Original method and explanation:** See section 1.

**Writing walkthrough:** As in section 2: `sys` for the Python version, `version` for the installed
pygame-ce, then `import pygame`, then the three print lines.

**CODE TO ADD (complete new file):**

```python
import sys
from importlib.metadata import version

import pygame

print("Python", sys.version.split()[0])
print("pygame-ce", version("pygame-ce"), "| SDL", ".".join(map(str, pygame.get_sdl_version())))
print("This is pygame-ce:", hasattr(pygame, "IS_CE"))
```

**AFTER:** `../../playground/versions.py` contains exactly the block above.

**Explanation:** See section 3.

**Verify:** `.\.venv\Scripts\python.exe playground\versions.py`
**Expected:** The four lines from section 3, the first one being pygame's welcome line.
**Actual:** Exactly those four lines in the reference build.
**Common failure:** `ModuleNotFoundError: No module named 'pygame'`. You ran it with `python` instead of
`.\.venv\Scripts\python.exe`, so it used a Python without pygame-ce.

---

### IMPLEMENTATION STEP 0.8 — Create `../../pyproject.toml`

**Operation:** CREATE
**File:** `../../pyproject.toml`
**Where:** Project root.
**Why:** pytest and ruff read their settings from here, so every run behaves the same.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- **pytest:**
  - [`testpaths`](https://docs.pytest.org/en/stable/reference/reference.html#confval-testpaths):
    search for tests only in `../../tests`, never in `.venv`.
  - [`pythonpath`](https://docs.pytest.org/en/stable/reference/reference.html#confval-pythonpath): add
    the project folder to `sys.path`, so `from pyquest import settings` works in a test.
- **ruff:**
  - [`line-length`](https://docs.astral.sh/ruff/settings/#line-length)
  - [`lint.select`](https://docs.astral.sh/ruff/settings/#lint_select), the rule groups:
    - E and W: pycodestyle errors and warnings
    - F: Pyflakes, which finds unused imports and undefined names
    - B: flake8-bugbear, typical bug patterns

**Original method and explanation:**
- pytest reads the table `[tool.pytest.ini_options]`.
- ruff reads `[tool.ruff]`, with its lint settings in `[tool.ruff.lint]`.
- The values are TOML arrays and numbers.

**Writing walkthrough:** Start with a comment that sends readers to `../../requirements.txt` for the packages.
Then the pytest table with its two keys, then ruff's two tables.

**CODE TO ADD (complete new file):**

```toml
# Settings for the tools. The packages themselves are listed in requirements.txt.

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]

[tool.ruff]
line-length = 110

[tool.ruff.lint]
select = ["E", "F", "W", "B"]
```

**AFTER:** `../../pyproject.toml` contains exactly the block above.

**Explanation:** Without `pythonpath = ["."]`, `import pyquest` inside `tests\test_setup.py` can fail
with `ModuleNotFoundError`, depending on how pytest is started.

**Verify:** `.\.venv\Scripts\python.exe -m pytest`
**Expected:** `no tests ran`. There are no tests yet, but no configuration error either.
**Actual:** `no tests ran` with an empty `tests` folder in the reference check. After Step 0.14 the same
command reports `4 passed`.
**Common failure:** A table name with a typo (`[tool.pytest.ini-options]`) is silently ignored by pytest.

---

### IMPLEMENTATION STEP 0.9 — Create `../../pyquest/__init__.py`

**Operation:** CREATE
**File:** `../../pyquest/__init__.py`
**Where:** `pyquest` folder.
**Why:** It makes `pyquest` a regular package, so `from pyquest import settings` works.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** A folder with `__init__.py` is a [regular package](https://docs.python.org/3.14/reference/import.html#regular-packages).

**Original method and explanation:** Python runs this file the first time the package is imported. A
docstring is all it needs.

**Writing walkthrough:** One line: a docstring that says what the package is.

**CODE TO ADD (complete new file):**

```python
"""PyQuest: a pixel-art game that teaches Python."""
```

**AFTER:** `../../pyquest/__init__.py` contains exactly this line.

**Explanation:** All game code goes into this package. The project root keeps only `../../main.py` (guide 01)
and configuration.

**Verify:** `.\.venv\Scripts\python.exe -c "import pyquest; print(pyquest.__doc__)"`
**Expected:** `PyQuest: a pixel-art game that teaches Python.`
**Actual:** The import is used by the tests of Step 0.14, which pass.
**Common failure:** The file is named `__init__.py.txt`, or `_init_.py` with single underscores.

---

### IMPLEMENTATION STEP 0.10 — Create `../../pyquest/settings.py`

**Operation:** CREATE
**File:** `../../pyquest/settings.py`
**Where:** `pyquest` folder.
**Why:** The values that several modules must agree on: the name, the folders and the languages.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- [`Path(__file__).resolve().parent`](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.resolve):
  the folder of this file, as an absolute path.
- [`os.environ.get("APPDATA")`](https://docs.python.org/3.14/library/os.html#os.environ):
  `C:\Users\DaSchuhbauer\AppData\Roaming` on Windows, `None` elsewhere.
- [`Path.home()`](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.home): the fallback for
  other systems.

**Original method and explanation:**

```text
Path.resolve(strict=False)   Make the path absolute, resolving any symlinks.
classmethod Path.home()      Return a new path object representing the user's home directory
                             (as returned by os.path.expanduser() with ~ construct).
os.environ                   A mapping object where keys and values are strings that represent
                             the process environment.
```

- `__file__` is the path of `settings.py` itself.
- `.resolve()` makes it absolute. `.parent` is `pyquest`, and `.parent.parent` is the project folder,
  whatever folder Python was started from.
- `os.environ` is a dictionary, so `.get("APPDATA")` returns `None` instead of raising when the variable
  is missing. `or` then chooses the fallback.

**Writing walkthrough:**
1. Start with a docstring that says what belongs in this file and that later guides add to it.
2. Import `os` for the environment and `Path` for paths.
3. `TITLE` comes first, because `USER_DIR` uses it: renaming the game is this one line.
4. Then `BASE_DIR` and the two project folders built from it with `/`.
5. Then the per-user folder:
   - `os.environ.get("APPDATA")`, or `~/.local/share` when that is missing
   - then `/ TITLE`
   - then the save file and the projects folder inside it
6. Finally the two languages and the default one.

Nothing in this file creates a folder or file. The save code of guide 12 creates `USER_DIR` the first
time it writes.

**CODE TO ADD (complete new file):**

```python
"""Values that several modules must agree on: the name, the folders and the languages.

Later guides add sizes, colours and timings here.
"""
import os
from pathlib import Path

TITLE = "PyQuest"

# The project folder is the parent of the pyquest package, whatever folder Python was started from.
BASE_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = BASE_DIR / "content"
ASSET_DIR = BASE_DIR / "assets"

# Per-user data: the save file and your project files. On Windows APPDATA is
# C:\Users\<you>\AppData\Roaming; other systems use ~/.local/share.
# Nothing is created here. The save code creates the folder when it writes the first time.
USER_DIR = Path(os.environ.get("APPDATA") or Path.home() / ".local" / "share") / TITLE
SAVE_FILE = USER_DIR / "save.json"
PROJECTS_DIR = USER_DIR / "projects"

LANGUAGES = ("en", "de")
DEFAULT_LANGUAGE = "en"
```

**AFTER:** `../../pyquest/settings.py` contains exactly the block above.

**Explanation:**
- `CONTENT_DIR` and `ASSET_DIR` do not exist yet. Guides 02 and 04 create them.
- `LANGUAGES` lists the language codes used for content file names (`en.md`, `de.md`) in guide 03.

**Verify:** `.\.venv\Scripts\python.exe -c "from pyquest import settings; print(settings.BASE_DIR); print(settings.USER_DIR)"`
**Expected:** `C:\Users\DaSchuhbauer\PyQuest` and `C:\Users\DaSchuhbauer\AppData\Roaming\PyQuest`
**Actual:** In the reference build, `BASE_DIR` was the scratch project folder and the path test of
Step 0.14 passed.
**Common failure:** `BASE_DIR` pointing at `pyquest` instead of the project. One `.parent` is missing.

---

### IMPLEMENTATION STEP 0.11 — Create `../../tools/__init__.py`

**Operation:** CREATE
**File:** `../../tools/__init__.py`
**Where:** `tools` folder.
**Why:** `tools` holds commands you run with `python -m tools.<name>`, and the tests import from it.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** Same as Step 0.9: a [regular package](https://docs.python.org/3.14/reference/import.html#regular-packages).

**Original method and explanation:** An empty file is enough.

**Writing walkthrough:** Create the empty file with PowerShell, or with your editor.

**CODE TO ADD (PowerShell):**

```powershell
New-Item tools\__init__.py
```

**AFTER:** `tools\__init__.py` exists and is empty.

**Explanation:** `python -m tools.check_setup` (Step 0.12) runs the module with the project folder on
`sys.path`, so it can import `pyquest` too.

**Verify:** `Get-Item tools\__init__.py`
**Expected:** A file with `Length` 0.
**Actual:** Same in the reference build.
**Common failure:** Running the command from inside `tools` creates `tools\tools\__init__.py`.

---

### IMPLEMENTATION STEP 0.12 — Create `../../tools/check_setup.py`

**Operation:** CREATE
**File:** `../../tools/check_setup.py`
**Where:** `tools` folder.
**Why:** The small example turned into a real check, used by you after any reinstall and by the test of
Step 0.14.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- `importlib.metadata.version` and `PackageNotFoundError` (section 1)
- `PYGAME_HIDE_SUPPORT_PROMPT` (section 1)
- [`sys.version_info`](https://docs.python.org/3.14/library/sys.html#sys.version_info), a tuple you can
  compare: `sys.version_info < (3, 12)`
- [`sys.executable`](https://docs.python.org/3.14/library/sys.html#sys.executable), the interpreter
  running the script; it shows you at once whether the `.venv` Python is used

**Original method and explanation:**

```text
sys.version_info   A tuple containing the five components of the version number:
                   major, minor, micro, releaselevel, and serial.
sys.executable     A string giving the absolute path of the executable binary for the
                   Python interpreter.
```

- Tuples compare element by element, so `(3, 14, 10, "final", 0) < (3, 12)` is `False`.
- The PyQuest code uses `str | None` in a type hint, which needs Python 3.10 or newer. Pinning 3.12
  leaves room for later guides.

**Writing walkthrough:**
1. **The environment variable first.** Before any import of pygame can happen, call
   `os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")`. That is why it sits directly below the
   imports, and why `import pygame` comes later, inside `main()`.
2. **Two constants.** `MIN_PYTHON` and `PACKAGES` (the four names the report prints).
3. **`installed(distribution)`.** The one place that knows about `PackageNotFoundError`. It calls
   `version(distribution)` and returns `None` when the exception comes. Everything else can then just
   test for `None`.
4. **`check()`.** It builds a list of problems. Each problem is a sentence that already says how to fix
   it:
   - Python too old
   - pygame-ce missing
   - the original pygame present (see section 1 for why that breaks things)
   - pytest or ruff missing

   It prints nothing, so a test can call it.
5. **`main()`.**
   - Prints the Python version and the interpreter path, then one line per package (`-` when missing).
   - Only then tries `import pygame`. The import sits in `try`/`except ImportError`, so a broken
     environment still gets a full report instead of a traceback; on success it prints the SDL version.
   - Prints the problems and one summary line.
   - Returns 1 when there were problems and 0 otherwise.
6. **The last two lines.** `sys.exit(main())` turns that number into the program's exit code, which
   PowerShell shows in `$LASTEXITCODE`.

**CODE TO ADD (complete new file):**

```python
"""Check that this environment can run and test PyQuest.

Run it from the project folder:  python -m tools.check_setup
It prints what it found and exits with 1 when something is missing.
"""
import os
import sys
from importlib.metadata import PackageNotFoundError, version

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # must happen before pygame is imported

MIN_PYTHON = (3, 12)
PACKAGES = ("pygame-ce", "pygame", "pytest", "ruff")


def installed(distribution: str) -> str | None:
    """The installed version of a package from PyPI, or None when it is not installed."""
    try:
        return version(distribution)
    except PackageNotFoundError:
        return None


def check() -> list[str]:
    """Everything that is wrong, as sentences. An empty list means the setup is fine."""
    problems = []
    if sys.version_info < MIN_PYTHON:
        problems.append(f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer is needed.")
    if installed("pygame-ce") is None:
        problems.append("pygame-ce is missing: pip install -r requirements.txt")
    if installed("pygame") is not None:
        problems.append("The original pygame is installed as well. Both packages contain 'pygame', so they "
                        "overwrite each other: pip uninstall pygame pygame-ce, then pip install pygame-ce")
    for tool in ("pytest", "ruff"):
        if installed(tool) is None:
            problems.append(f"{tool} is missing: pip install -r requirements-dev.txt")
    return problems


def main() -> int:
    print(f"{'Python':<10} {sys.version.split()[0]}  ({sys.executable})")
    for name in PACKAGES:
        print(f"{name:<10} {installed(name) or '-'}")
    try:
        import pygame
    except ImportError as error:
        print(f"{'SDL':<10} -  (import pygame failed: {error})")
    else:
        print(f"{'SDL':<10} {'.'.join(map(str, pygame.get_sdl_version()))}")
    problems = check()
    for problem in problems:
        print("PROBLEM:", problem)
    print("Setup OK." if not problems else f"{len(problems)} problem(s) found.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
```

**AFTER:** `../../tools/check_setup.py` contains exactly the block above.

**Explanation:**
- `f"{'Python':<10}"` pads the label to 10 characters, so the versions line up in a column.
- The fix for a double install uninstalls **both** pygames before reinstalling pygame-ce. Uninstalling
  only the original would delete files that pygame-ce shares with it.

**Verify:** `.\.venv\Scripts\python.exe -m tools.check_setup; $LASTEXITCODE`
**Expected:**

```text
Python     3.14.10  (C:\Users\DaSchuhbauer\PyQuest\.venv\Scripts\python.exe)
pygame-ce  2.5.8
pygame     -
pytest     9.2.0
ruff       0.17.8
SDL        2.32.10
Setup OK.
0
```

**Actual:**
- The reference build printed exactly this, with its scratch path in the first line.
- With ruff uninstalled on purpose, the output ended with
  `PROBLEM: ruff is missing: pip install -r requirements-dev.txt` and `1 problem(s) found.`

**Common failure:** `ModuleNotFoundError: No module named 'tools'`. You ran `python tools\check_setup.py`
from inside `tools`, or forgot Step 0.11. Use `-m tools.check_setup` from the project folder.

---

### IMPLEMENTATION STEP 0.13 — Create `../../tests/conftest.py`

**Operation:** CREATE
**File:** `../../tests/conftest.py`
**Where:** `tests` folder.
**Why:** Every test of every later guide must run without opening a window and without pygame's welcome
line.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- pytest loads [`conftest.py`](https://docs.pytest.org/en/stable/how-to/writing_plugins.html#conftest-py-local-per-directory-plugins)
  before the test modules of its folder. That makes it the earliest point where we can set environment
  variables.
- `SDL_VIDEODRIVER` and `PYGAME_HIDE_SUPPORT_PROMPT` are explained in section 1.

**Original method and explanation:** No functions; two module-level `os.environ.setdefault(...)` calls.
`setdefault` keeps a value that is already set. For example, you can run
`$env:SDL_VIDEODRIVER = "windows"` before pytest to watch a test draw on screen.

**Writing walkthrough:** A docstring that says when pytest reads the file, `import os`, and a comment
explaining *why* the variables must be set this early. Then the two calls.

**CODE TO ADD (complete new file):**

```python
"""Shared test setup. pytest reads this file before it imports any test module."""
import os

# Tests never open a real window: SDL's "dummy" video driver draws into memory only.
# SDL reads this when the display starts, so it has to be set before any test runs.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
```

**AFTER:** `../../tests/conftest.py` contains exactly the block above.

**Explanation:** Later guides add shared fixtures here, for example a game with a temporary save folder.

**Verify:** Step 0.14.
**Expected:** See Step 0.14.
**Actual:** The display test of Step 0.14 passed without any window appearing.
**Common failure:** Naming it `conftest.py.py` or `confttest.py`. pytest then ignores it, and the
display test opens and closes a real window.

---

### IMPLEMENTATION STEP 0.14 — Create `../../tests/test_setup.py`

**Operation:** CREATE
**File:** `../../tests/test_setup.py`
**Where:** `tests` folder.
**Why:** Four tests that fail early and clearly when the setup is wrong, instead of later and confusingly.

**BEFORE (original source):** File does not exist.

**Sources and API choice:**
- `check()` from Step 0.12.
- `pygame.IS_CE` and `importlib.metadata.version` from section 1.
- For the display test:
  - [`pygame.display.init`](https://pyga.me/docs/ref/display.html#pygame.display.init) and
    [`pygame.display.quit`](https://pyga.me/docs/ref/display.html#pygame.display.quit)
  - [`set_mode`](https://pyga.me/docs/ref/display.html#pygame.display.set_mode), which creates the
    display surface (in memory here, thanks to the dummy driver)
  - [`Surface.fill`](https://pyga.me/docs/ref/surface.html#pygame.Surface.fill) and
    [`Surface.get_at`](https://pyga.me/docs/ref/surface.html#pygame.Surface.get_at)

**Original method and explanation:**

```text
pygame.display.set_mode(size=(0, 0), flags=0, depth=0, display=0, vsync=0) -> Surface
Surface.fill(color, rect=None, special_flags=0) -> Rect
Surface.get_at(x_y, /) -> Color
```

- `set_mode((64, 36))` asks for a 64 × 36 surface. Guide 01 calls the same function with the real window
  size.
- `fill((255, 0, 0))` paints every pixel red.
- `get_at((10, 10))` reads one pixel back as a `pygame.Color`, which compares equal to
  `pygame.Color(255, 0, 0)`. `x_y` is one argument, a pair, hence the double parentheses; the `/` in the
  declaration means it cannot be passed by name.

**Writing walkthrough:**
1. **Imports.** `version`, `pygame`, `settings` and `check`.
2. **Test 1.** `assert check() == []`. If it fails, pytest prints the list, so you see the sentence that
   explains the fix.
3. **Test 2.** Checks that the loaded `pygame` is the community edition and that its major version is
   at least 2.
4. **Test 3.** Checks the paths of `settings`:
   - `BASE_DIR` really contains `pyquest\settings.py`
   - `CONTENT_DIR` sits directly inside the project
   - the user folder is named after `TITLE`
   - the save file lies in it
5. **Test 4.** Starts the display, sets a mode, paints it red and reads back one pixel.
   `pygame.display.quit()` stands in a `finally:` block, so the display is shut down even when the
   assertion fails. Otherwise the next test would find it still running.

**CODE TO ADD (complete new file):**

```python
"""Guide 00: the environment and the settings module."""
from importlib.metadata import version

import pygame

from pyquest import settings
from tools.check_setup import check


def test_environment_has_no_problems():
    assert check() == []


def test_pygame_is_the_community_edition():
    assert hasattr(pygame, "IS_CE")
    assert int(version("pygame-ce").split(".")[0]) >= 2


def test_project_paths_point_into_the_project():
    assert (settings.BASE_DIR / "pyquest" / "settings.py").is_file()
    assert settings.CONTENT_DIR.parent == settings.BASE_DIR
    assert settings.USER_DIR.name == settings.TITLE
    assert settings.SAVE_FILE.parent == settings.USER_DIR


def test_a_display_works_without_a_window():
    pygame.display.init()
    try:
        screen = pygame.display.set_mode((64, 36))
        screen.fill((255, 0, 0))
        assert screen.get_at((10, 10)) == pygame.Color(255, 0, 0)
    finally:
        pygame.display.quit()
```

**AFTER:** `../../tests/test_setup.py` contains exactly the block above.

**Explanation:** `import pygame` at the top of the module is safe: by the time pytest imports this file,
`conftest.py` has already set both variables.

**Verify:** `.\.venv\Scripts\python.exe -m pytest`
**Expected:** `tests\test_setup.py ....` and `4 passed`, with no window appearing.
**Actual:** `4 passed in 0.25s` in the reference build. With ruff uninstalled on purpose, test 1 failed
with `assert ['ruff is mis...ents-dev.txt'] == []`.
**Common failure:** `ModuleNotFoundError: No module named 'pyquest'`. `../../pyproject.toml` is missing or
lacks `pythonpath = ["."]` (Step 0.8).

---

### IMPLEMENTATION STEP 0.15 — Create `../../assets/CREDITS.md`

**Operation:** CREATE
**File:** `../../assets/CREDITS.md`
**Where:** `assets` folder.
**Why:** Design section 9.2: every asset you did not make yourself is listed with its source and
licence. The list exists before the first asset, so no asset arrives without a row.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** Not code; a Markdown table that guides 02 and 05 fill in.

**Original method and explanation:** —

**Writing walkthrough:** A heading, one sentence with the rule, and the table header.

**CODE TO ADD (complete new file):**

```markdown
# Credits

Every file in `assets/` that you did not make yourself is listed here, with its source and licence.

| File or folder | Source | Licence |
|---|---|---|
```

**AFTER:** `../../assets/CREDITS.md` contains exactly the block above.

**Explanation:** It also gives git a file in `../../assets`, so the folder is part of the first commit.

**Verify:** `git status --short assets`
**Expected:** `?? assets/`
**Actual:** Same in the reference build.
**Common failure:** —

---

### IMPLEMENTATION STEP 0.16 — Create `../../README.md`

**Operation:** CREATE
**File:** `../../README.md`
**Where:** Project root.
**Why:** The commands from this guide in one place. GitHub shows this file on the repository page.

**BEFORE (original source):** File does not exist.

**Sources and API choice:** Markdown; the commands are the ones from Steps 0.6, 0.12 and 0.14, plus ruff.

**Original method and explanation:** —

**Writing walkthrough:** A title, one sentence about the game with a link to pygame-ce, then two short
sections, *Set up* and *Check the code*, each with a PowerShell block.

**CODE TO ADD (complete new file):**

````markdown
# PyQuest

A pixel-art game that teaches Python, from the first variable to your own lexer and parser.
Built with [pygame-ce](https://pyga.me/).

## Set up

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m tools.check_setup
```

## Check the code

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```
````

**AFTER:** `../../README.md` contains exactly the block above (without the outer four-backtick fence).

**Explanation:** Guide 01 adds *Play* with `python main.py`.

**Verify:** `.\.venv\Scripts\python.exe -m ruff check .`
**Expected:** `All checks passed!`
**Actual:** `All checks passed!` in the reference build (ruff checks the Python files, not the README).
**Common failure:** —

---

### IMPLEMENTATION STEP 0.17 — The first commit

**Operation:** — (git)
**File:** the repository
**Where:** Project root.
**Why:** The working setup becomes the first point you can always return to.

**BEFORE (original source):** No commits.

**Sources and API choice:** `git add -A` stages every new, changed and deleted file that `../../.gitignore`
does not exclude. `git commit -m` saves them with a message. The message follows your MyCodeEditor style
(`Added: ...`).

**Original method and explanation:** Check `git status --short` before committing. It must list exactly
the 13 files of this guide and nothing from `.venv`.

**Writing walkthrough:**
1. Run the three checks one last time.
2. Stage everything.
3. Look at the list.
4. Commit.

**CODE TO ADD (PowerShell):**

```powershell
.\.venv\Scripts\python.exe -m tools.check_setup
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
git add -A
git status --short
git commit -m "Added: Project setup (guide 00)"
```

**AFTER:** `git status --short` (before the commit) lists:

```text
A  .gitignore
A  README.md
A  assets/CREDITS.md
A  playground/versions.py
A  pyproject.toml
A  pyquest/__init__.py
A  pyquest/settings.py
A  requirements-dev.txt
A  requirements.txt
A  tests/conftest.py
A  tests/test_setup.py
A  tools/__init__.py
A  tools/check_setup.py
```

After the commit, `git log --oneline` shows one line ending in `Added: Project setup (guide 00)`.

**Explanation:** Git for Windows may print `warning: in the working copy of '...', LF will be replaced by
CRLF the next time Git touches it` for each file. This comes from its line-ending setting
(`core.autocrlf`) and is harmless; the reference build showed it for every file.

**Verify:** `git log --oneline`
**Expected:** One commit.
**Actual:** In the reference build, `git status --short` listed exactly these 13 files. The commit itself
was not made there.
**Common failure:** `.venv/...` appearing in the list. `../../.gitignore` is missing or misspelled. Run
`git reset` to unstage, fix the file, and stage again.

**Optional: put it on GitHub.**
1. Create an empty repository named `PyQuest` on github.com, without a README, licence or `../../.gitignore`,
   because those would clash with your first commit.
2. GitHub then shows the repository's URL. Use it instead of `<url>`:

```powershell
git remote add origin <url>
git push -u origin main
```

---

### 6. Expected behavior and debugging

**Expected:**
- `tools.check_setup` prints `Setup OK.` and exits with 0.
- pytest reports `4 passed` without opening a window.
- ruff reports `All checks passed!`.
- The repository has one commit with 13 files.

**If something fails, check in this order:**
1. **Which Python runs?** The first line of `tools.check_setup` shows the interpreter path. It must end in
   `PyQuest\.venv\Scripts\python.exe`.
2. **Is the package complete?** `.\.venv\Scripts\python.exe -m pip list` must show pygame-ce, pytest and
   ruff, and must **not** show `pygame`.
3. **Does pytest find the code?** `.\.venv\Scripts\python.exe -m pytest --collect-only -q` lists the four
   test names. If it reports `ModuleNotFoundError`, check `pythonpath` in `../../pyproject.toml`.
4. **Does a window appear during the tests?** Then `tests\conftest.py` is not read. Check its name and
   folder.

### 7. Checkpoint

| | Status |
|---|---|
| **Taught** | Virtual environments and reading usage lines; requirement files; checking installed versions with `importlib.metadata`; pygame-ce's version information and environment variables; testing pygame without a window; pytest and ruff configuration; the first git commit |
| **Implemented** | Only in the scratch reference build. Nothing was created in `C:\Users\DaSchuhbauer\PyQuest` |
| **Verified** | In the reference build (2026-12-18, Python 3.14.10): install in 51 s; the small example printed the expected four lines; `tools.check_setup` printed `Setup OK.` (and the missing-ruff problem when ruff was removed); `4 passed`; ruff clean; `git status` listed the 13 files and no `.venv` |
| **Pending** | You typing it in; the optional removal of the three stray environments; the optional GitHub push |

**Next:** Guide 01 opens the window. It covers `../../main.py`, the main loop with frame time (`dt`), the
state stack that later holds the map, lessons and drills, and a first title screen.
