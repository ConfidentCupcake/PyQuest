# files | Reading and writing files | Dateien lesen und schreiben | 1
[en]
`open()` opens a file. The second argument says what for: `"w"` writes (and **empties** the file first), `"a"` adds at the end, `"r"` reads.

`with` closes the file when the block ends, even if an error happens.
[de]
`open()` öffnet eine Datei. Das zweite Argument sagt, wofür: `"w"` schreibt (und **leert** die Datei vorher), `"a"` hängt hinten an, `"r"` liest.

`with` schließt die Datei am Ende des Blocks, auch wenn ein Fehler passiert.
```py run
with open("notes.txt", "w", encoding="utf-8") as file:
    file.write("Shelf 1: maps\n")
    file.write("Shelf 2: Bücher\n")

with open("notes.txt", encoding="utf-8") as file:
    print(file.read())
```
[en]
Always give `encoding="utf-8"`. Otherwise umlauts can break on another computer.
[de]
Gib immer `encoding="utf-8"` an. Sonst gehen Umlaute auf einem anderen Computer kaputt.
---
[en]
A loop reads line by line. That works for huge files too. Each line still has its `\n` at the end, so remove it with `strip()`.
[de]
Eine Schleife liest Zeile für Zeile. Das klappt auch bei riesigen Dateien. Jede Zeile hat am Ende noch ihr `\n`, das entfernt `strip()`.
```py predict
with open("list.txt", "w", encoding="utf-8") as file:
    file.write("tea\nmilk\n")

with open("list.txt", encoding="utf-8") as file:
    for line in file:
        print(len(line), len(line.strip()))
```

# paths | Folders and paths | Ordner und Pfade | 1
[en]
`pathlib.Path` handles paths on every system. `/` joins the parts, and a path knows a lot about itself.
[de]
`pathlib.Path` kommt mit Pfaden auf jedem System zurecht. `/` verbindet die Teile, und ein Pfad weiß viel über sich.
```py run
from pathlib import Path

folder = Path("archive")
folder.mkdir(exist_ok=True)
file = folder / "maps.txt"
file.write_text("Ulm, Bonn", encoding="utf-8")

print(file.name, file.suffix, file.exists())
print(file.read_text(encoding="utf-8"))
for path in folder.glob("*.txt"):
    print("found:", path.name)
```

# errors | Errors in depth | Fehler im Detail | 1
[en]
Different errors can have their own `except`. `else` runs if nothing went wrong, `finally` runs in **every** case.
[de]
Verschiedene Fehler können ihr eigenes `except` haben. `else` läuft, wenn nichts schiefging, `finally` läuft in **jedem** Fall.
```py run
def read_number(path):
    try:
        with open(path, encoding="utf-8") as file:
            number = int(file.read())
    except FileNotFoundError:
        print("no such file")
    except ValueError as error:
        print("not a number:", error)
    else:
        print("number:", number)
    finally:
        print("done")

read_number("missing.txt")
```
---
[en]
Never write a bare `except:`. It also catches your typing mistakes, and even Ctrl+C. Here it hides that `pint` does not exist:
[de]
Schreib nie ein nacktes `except:`. Es fängt auch deine Tippfehler ab und sogar Strg+C. Hier versteckt es, dass es `pint` nicht gibt:
```py predict
try:
    pint("hello")
except:
    print("The file is broken!")
```
[en]
Keep the `try` block short, and name the error you expect.
[de]
Halte den `try`-Block kurz und nenne den Fehler, den du erwartest.

# json | JSON | JSON | 1
[en]
**JSON** is text that looks almost like Python lists and dictionaries. Nearly every language and website can read it. `dumps` makes text, `loads` reads it.
[de]
**JSON** ist Text, der fast wie Python-Listen und Dictionaries aussieht. Fast jede Sprache und Website kann ihn lesen. `dumps` macht Text daraus, `loads` liest ihn.
```py run
import json

player = {"name": "Mia", "level": 3, "items": ["key", "map"], "boss": None}
text = json.dumps(player, indent=2)
print(text)
print(json.loads(text) == player)
```
---
[en]
For files, use `json.dump(data, file)` and `json.load(file)`. Two things change on the way: tuples become lists, and number keys become texts.
[de]
Für Dateien gibt es `json.dump(data, file)` und `json.load(file)`. Zwei Dinge ändern sich dabei: Aus Tupeln werden Listen und aus Zahlen als Schlüssel werden Texte.
```py predict
import json

data = json.loads(json.dumps({1: (2, 3)}))
print(data)
```

# csv | CSV tables | CSV-Tabellen | 1
[en]
**CSV** is a table as text: one line per row, commas between the columns. `csv.DictReader` gives you a dictionary per row. All values are texts!
[de]
**CSV** ist eine Tabelle als Text: eine Zeile pro Reihe, Kommas zwischen den Spalten. `csv.DictReader` gibt dir pro Reihe ein Dictionary. Alle Werte sind Texte!
```py run
import csv

with open("books.csv", "w", encoding="utf-8", newline="") as file:
    file.write("title,pages\nPython,320\nStars,90\n")

total = 0
with open("books.csv", encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        print(row)
        total += int(row["pages"])
print(total)
```
[en]
Why not just `split(",")`? Because a value may contain a comma itself, in quotes. The module knows that. `newline=""` belongs to the `csv` module, on every system.
[de]
Warum nicht einfach `split(",")`? Weil ein Wert selbst ein Komma enthalten darf, in Anführungszeichen. Das Modul weiß das. `newline=""` gehört beim Modul `csv` immer dazu.

# dates | Dates | Datum und Zeit | 1
[en]
A date as text is hard to calculate with. `datetime.date` knows months and leap years. `fromisoformat` reads the form year-month-day.
[de]
Mit einem Datum als Text rechnet es sich schlecht. `datetime.date` kennt Monate und Schaltjahre. `fromisoformat` liest die Form Jahr-Monat-Tag.
```py predict
from datetime import date

start = date.fromisoformat("2026-02-27")
end = date(2026, 3, 2)
print(start.month, (end - start).days)
```
---
[en]
A `timedelta` is a length of time. `strftime` writes a date in any form you like, `strptime` reads one.
[de]
Ein `timedelta` ist eine Zeitspanne. `strftime` schreibt ein Datum in jeder gewünschten Form, `strptime` liest eines ein.
```py run
from datetime import date, datetime, timedelta

day = date(2026, 12, 24) + timedelta(days=10)
print(day)
print(day.strftime("%d.%m.%Y"))
print(datetime.strptime("24.12.2026 18:30", "%d.%m.%Y %H:%M"))
```
[en]
An impossible date is a `ValueError`. That is a good way to find broken data.
[de]
Ein unmögliches Datum ist ein `ValueError`. So findest du kaputte Daten.
```py error
from datetime import date
date.fromisoformat("2026-02-30")
```

# packages | Installing packages | Pakete installieren | 2
[en]
Besides the standard library there are hundreds of thousands of packages on **PyPI**. `pip` installs them.

Give every project its own **virtual environment** (venv), a folder with its own packages. Then projects cannot disturb each other. In the terminal on Windows:
[de]
Neben der Standardbibliothek gibt es Hunderttausende Pakete auf **PyPI**. `pip` installiert sie.

Gib jedem Projekt seine eigene **virtuelle Umgebung** (venv), einen Ordner mit eigenen Paketen. Dann stören sich Projekte nicht. Im Terminal unter Windows:
```py show
python -m venv .venv
.venv\Scripts\activate
python -m pip install pandas matplotlib
```
---
[en]
Write down what a project needs in `requirements.txt`, one package per line:
[de]
Schreib in `requirements.txt` auf, was ein Projekt braucht, ein Paket pro Zeile:
```py show
pandas>=2.2
matplotlib
```
[en]
`python -m pip install -r requirements.txt` installs everything on another computer.

Check the **spelling** of a package before you install it: anybody can publish on PyPI, and some fake packages only wait for typing mistakes.
[de]
`python -m pip install -r requirements.txt` installiert alles auf einem anderen Computer.

Prüfe die **Schreibweise**, bevor du ein Paket installierst: Auf PyPI kann jeder veröffentlichen, und manche falschen Pakete warten nur auf Tippfehler.

# pandas | Tables with pandas | Tabellen mit pandas | 2
[en]
**pandas** is the most used package for tables. A table is a `DataFrame`. You work with whole columns, without a loop:
[de]
**pandas** ist das meistbenutzte Paket für Tabellen. Eine Tabelle heißt `DataFrame`. Du arbeitest mit ganzen Spalten, ohne Schleife:
```py show
import pandas as pd

table = pd.read_csv("books.csv")
print(table["pages"].mean())            # average of a column
print(table[table["pages"] > 100])      # only rows with more than 100 pages
print(table.groupby("author")["pages"].sum())
```
[en]
This page cannot run here, because pandas has to be installed first.
[de]
Diese Seite kann hier nicht laufen, weil pandas erst installiert werden muss.
---
[en]
Real data has holes. pandas marks a missing value as `NaN` and leaves it out of averages.
[de]
Echte Daten haben Lücken. pandas markiert einen fehlenden Wert als `NaN` und lässt ihn beim Durchschnitt weg.
```py show
table["pages"] = pd.to_numeric(table["pages"], errors="coerce")   # "n/a" becomes NaN
print(table["pages"].isna().sum())                                # how many are missing?
table = table.dropna(subset=["pages"])                            # remove those rows
```
[en]
Never fill holes silently with 0: that would pull every average down. Remove them, and say how many there were.
[de]
Fülle Lücken nie heimlich mit 0: Das würde jeden Durchschnitt senken. Entferne sie und sag, wie viele es waren.

# chart | A first chart | Ein erstes Diagramm | 2
[en]
**matplotlib** draws charts. A chart needs a title and labelled axes, otherwise nobody knows what it shows.
[de]
**matplotlib** zeichnet Diagramme. Ein Diagramm braucht einen Titel und beschriftete Achsen, sonst weiß niemand, was es zeigt.
```py show
import matplotlib.pyplot as plt

months = [1, 2, 3]
values = [0.5, 2.1, 6.0]
plt.plot(months, values, marker="o")
plt.title("Average temperature 2025")
plt.xlabel("Month")
plt.ylabel("Temperature in °C")
plt.savefig("chart.png")
```

# pytest2 | pytest, part 2 | pytest, Teil 2 | 2
[en]
Three tools for better tests:

- `pytest.raises(ValueError)` passes only if that error happens
- `parametrize` runs one test with many values
- `tmp_path` is an empty folder that pytest makes for each test
[de]
Drei Werkzeuge für bessere Tests:

- `pytest.raises(ValueError)` besteht nur, wenn dieser Fehler auftritt
- `parametrize` führt einen Test mit vielen Werten aus
- `tmp_path` ist ein leerer Ordner, den pytest für jeden Test anlegt
```py show
import pytest
from weather import read_day, save

@pytest.mark.parametrize("text", ["", "n/a", "2025-13-01"])
def test_broken_dates(text):
    with pytest.raises(ValueError):
        read_day(text)

def test_save(tmp_path):
    file = tmp_path / "out.json"
    save({}, file)
    assert file.exists()
```
