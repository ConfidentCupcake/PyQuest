# argv | Words after the program name | Wörter hinter dem Programmnamen
[en]
In `python tool.py notes.txt 10`, the words after the file name are **arguments**. `sys.argv` holds them as a list of texts; index 0 is the program itself.
[de]
In `python tool.py notes.txt 10` sind die Wörter hinter dem Dateinamen **Argumente**. `sys.argv` enthält sie als Liste von Texten; Index 0 ist das Programm selbst.
```py run
import sys

sys.argv = ["tool.py", "notes.txt", "10"]    # normally the terminal fills this in
print(sys.argv[1:], type(sys.argv[2]))
```

# argparse | Real options | Richtige Optionen
[en]
`argparse` does the boring work: it checks the arguments, converts them, and writes the `--help` page by itself. A name without dashes is required, a name with dashes is optional.
[de]
`argparse` erledigt die langweilige Arbeit: Es prüft die Argumente, wandelt sie um und schreibt die `--help`-Seite von selbst. Ein Name ohne Striche ist Pflicht, einer mit Strichen freiwillig.
```py run
import argparse

parser = argparse.ArgumentParser(prog="copy", description="Copies a page several times.")
parser.add_argument("page", help="the text of the page")
parser.add_argument("--times", type=int, default=1, help="how many copies")
parser.add_argument("--loud", action="store_true", help="in capital letters")

args = parser.parse_args(["hello", "--times", "3"])
print(args.page, args.times, args.loud)
parser.print_help()
```
[en]
Without a list, `parse_args()` reads `sys.argv`. Passing a list is handy for tests.
[de]
Ohne Liste liest `parse_args()` aus `sys.argv`. Eine Liste zu übergeben ist praktisch für Tests.

# exit | Exit codes and stderr | Exit-Codes und stderr
[en]
Other programs do not read your messages, they check the **exit code**. `sys.exit(1)` ends the program with code 1.

Error messages belong in `stderr`. Then they stay visible even when somebody saves the normal output in a file.
[de]
Andere Programme lesen deine Meldungen nicht, sie prüfen den **Exit-Code**. `sys.exit(1)` beendet das Programm mit Code 1.

Fehlermeldungen gehören nach `stderr`. Dann bleiben sie sichtbar, auch wenn jemand die normale Ausgabe in einer Datei speichert.
```py error
import sys

def main():
    print("page 1")
    print("the ink is empty", file=sys.stderr)
    return 1

sys.exit(main())
```

# logging | logging instead of print | logging statt print
[en]
`print` for debugging has to be deleted afterwards. `logging` can stay: each message has a **level**, and you decide in one place what is shown. By default, that is everything from `WARNING` upwards.
[de]
Ein `print` zur Fehlersuche muss man danach wieder löschen. `logging` darf bleiben: Jede Meldung hat eine **Stufe**, und du bestimmst an einer Stelle, was angezeigt wird. Normalerweise ist das alles ab `WARNING`.
```py run
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
log = logging.getLogger("townhall")

log.debug("a detail for the search for errors")
log.info("office opened")
log.warning("only %s forms left", 3)
```

# git | git: a history for your project | git: eine Geschichte für dein Projekt
[en]
**git** remembers every state of your project. A **commit** is a saved step with a message. You can look at old steps, compare them and go back.
[de]
**git** merkt sich jeden Stand deines Projekts. Ein **Commit** ist ein gespeicherter Schritt mit einer Nachricht. Du kannst alte Schritte ansehen, vergleichen und zurückgehen.
```py show
git init                         # start a repository in this folder
git status                       # what has changed?
git add wordcount.py             # choose changes for the next commit
git commit -m "Count words"      # save the step
git log --oneline                # all steps
git diff                         # changes since the last step
```
[en]
Small commits with a clear message help most: "Fix crash with empty file", not "changes".
[de]
Kleine Commits mit klarer Nachricht helfen am meisten: "Absturz bei leerer Datei behoben", nicht "Änderungen".
---
[en]
A **branch** is a side path: try something without touching the working version, and merge it when it is good.

On GitHub you `push` your branch and open a **pull request**: others read your changes, ask questions, and then they are merged.
[de]
Ein **Branch** ist ein Nebenweg: Probier etwas aus, ohne die funktionierende Version anzufassen, und füge es zusammen, wenn es gut ist.

Auf GitHub lädst du deinen Branch mit `push` hoch und öffnest einen **Pull Request**: Andere lesen deine Änderungen, stellen Fragen, und dann wird alles zusammengeführt.
```py show
git switch -c top-option         # create a branch and go there
git switch main                  # back to the main path
git merge top-option             # bring the changes over
```
---
[en]
The file `.gitignore` lists what git should not store: things that can be made again, and everything secret.
[de]
Die Datei `.gitignore` listet auf, was git nicht speichern soll: Dinge, die sich neu erzeugen lassen, und alles Geheime.
```py show
.venv/
__pycache__/
.env
```

# secrets | Settings and secrets | Einstellungen und Geheimnisse
[en]
What you once commit stays in the history, even if you delete it later. So passwords and keys come from the outside, from **environment variables**:
[de]
Was du einmal committest, bleibt in der Geschichte, auch wenn du es später löschst. Passwörter und Schlüssel kommen deshalb von außen, aus **Umgebungsvariablen**:
```py run
import os

key = os.environ.get("TOWNHALL_KEY")
if key is None:
    print("Please set TOWNHALL_KEY first.")
```
[en]
Did a key end up in a repository anyway? Then declare it invalid and get a new one. Deleting the line is not enough.
[de]
Ist doch ein Schlüssel in einem Repository gelandet? Dann erkläre ihn für ungültig und hol dir einen neuen. Die Zeile zu löschen reicht nicht.

# package | pyproject.toml | pyproject.toml
[en]
`pyproject.toml` describes your project: name, version, what it needs, and which command it installs.
[de]
`pyproject.toml` beschreibt dein Projekt: Name, Version, was es braucht und welchen Befehl es installiert.
```py show
[build-system]
requires = ["setuptools>=77"]
build-backend = "setuptools.build_meta"

[project]
name = "stamp"
version = "0.1.0"
description = "Stamps documents."
requires-python = ">=3.11"
dependencies = []

[project.scripts]
stamp = "stamp:main"
```
[en]
`stamp = "stamp:main"` means: the command `stamp` calls `main()` in `stamp.py`. After `python -m pip install .` it works in every folder of that environment.

A good project folder also has a `README.md` (what is it, how do I start it?), a `.gitignore`, and tests.
[de]
`stamp = "stamp:main"` bedeutet: Der Befehl `stamp` ruft `main()` in `stamp.py` auf. Nach `python -m pip install .` klappt er in jedem Ordner dieser Umgebung.

Zu einem guten Projektordner gehören auch eine `README.md` (was ist das, wie starte ich es?), eine `.gitignore` und Tests.
