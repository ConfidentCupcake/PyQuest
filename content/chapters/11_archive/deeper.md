# files
## why
[en] When a program ends, all its variables are gone. A high score, a diary, a shopping list should still be there tomorrow. For that they have to be written into a file.
[de] Wenn ein Programm endet, sind alle Variablen weg. Ein Highscore, ein Tagebuch, eine Einkaufsliste sollen aber morgen noch da sein. Dafür müssen sie in eine Datei.
## lines
```py
with open("diary.txt", "w", encoding="utf-8") as file:
    file.write("Monday: rain\n")
with open("diary.txt", "a", encoding="utf-8") as file:
    file.write("Tuesday: sun\n")
with open("diary.txt", encoding="utf-8") as file:
    lines = file.read().splitlines()
print(len(lines), lines[-1])
```
[en]
- `"w"` creates the file, or empties it if it already exists.
- `write` adds no new line by itself. You have to write the `\n`.
- `"a"` keeps the old content and goes on at the end.
- So this is the second line.
- Without a letter it is opened for reading.
- `read()` gets the whole text, and `splitlines()` cuts it into lines without `\n`.
- The file has been closed for a while, but the list stays.
[de]
- `"w"` legt die Datei an oder leert sie, falls es sie schon gibt.
- `write` fügt keine neue Zeile hinzu. Das `\n` musst du selbst schreiben.
- `"a"` behält den alten Inhalt und schreibt am Ende weiter.
- Das hier ist also die zweite Zeile.
- Ohne Buchstabe wird zum Lesen geöffnet.
- `read()` holt den ganzen Text, und `splitlines()` zerlegt ihn in Zeilen ohne `\n`.
- Die Datei ist längst geschlossen, aber die Liste bleibt.
## mistakes
[en] **Reading twice.** An open file has a reading position. After `read()` it is at the end, and nothing is left.
[de] **Zweimal lesen.** Eine offene Datei hat eine Leseposition. Nach `read()` steht sie am Ende, und es kommt nichts mehr.
```py run
with open("a.txt", "w", encoding="utf-8") as file:
    file.write("hello")
with open("a.txt", encoding="utf-8") as file:
    print(repr(file.read()))
    print(repr(file.read()))
```
---
[en] **Writing something that is no text.** Convert it with `str()` first.
[de] **Etwas schreiben, das kein Text ist.** Wandle es vorher mit `str()` um.
```py error
with open("score.txt", "w", encoding="utf-8") as file:
    file.write(100)
```
[en] And remember: at this moment the old content is already gone, because `"w"` has emptied the file.
[de] Und bedenke: In diesem Moment ist der alte Inhalt schon weg, denn `"w"` hat die Datei geleert.
## turn
[en] Add the line `milk` to the end of `list.txt`. The rest of the program is ready.
[de] Häng die Zeile `milk` an das Ende von `list.txt` an. Der Rest des Programms ist fertig.
```py starter
with open("list.txt", "w", encoding="utf-8") as file:
    file.write("tea\n")


with open("list.txt", encoding="utf-8") as file:
    print(file.read())
```
```py solution
with open("list.txt", "w", encoding="utf-8") as file:
    file.write("tea\n")

with open("list.txt", "a", encoding="utf-8") as file:
    file.write("milk\n")

with open("list.txt", encoding="utf-8") as file:
    print(file.read())
```
## extra | What encoding means | Was Encoding bedeutet
[en] A file contains no letters, only numbers from 0 to 255, the **bytes**. The encoding is the table that says which bytes make which letter. In UTF-8, `a` needs one byte, `ü` two and most emoji four.
[de] Eine Datei enthält keine Buchstaben, sondern nur Zahlen von 0 bis 255, die **Bytes**. Das Encoding ist die Tabelle, die sagt, welche Bytes welchen Buchstaben ergeben. In UTF-8 braucht `a` ein Byte, `ü` zwei und die meisten Emojis vier.
```py run
print(list("aü".encode("utf-8")))
print("Bücher".encode("utf-8").decode("latin-1"))
```
[en] The second line reads the bytes with the wrong table. You have certainly seen such texts before. Now you know where they come from.
[de] Die zweite Zeile liest die Bytes mit der falschen Tabelle. Solche Texte hast du bestimmt schon einmal gesehen. Jetzt weißt du, woher sie kommen.

# paths
## why
[en] Where exactly is the file? On Windows a path looks different from the one on a Mac, and gluing it together by hand goes wrong sooner or later. `Path` knows all the rules.
[de] Wo genau liegt die Datei? Unter Windows sieht ein Pfad anders aus als auf dem Mac, und Zusammenkleben von Hand geht früher oder später schief. `Path` kennt alle Regeln.
## lines
```py
from pathlib import Path

folder = Path("photos") / "2026"
folder.mkdir(parents=True, exist_ok=True)
for name in ["sea.png", "notes.txt"]:
    (folder / name).write_text("...", encoding="utf-8")
picture = folder / "sea.png"
print(picture.stem, picture.suffix, picture.parent.name)
print([p.name for p in folder.glob("*.png")])
```
[en]
- The tool for paths.
- `/` joins the parts. Nothing is created on the disk yet.
- Now the folders are made, `photos` as well. If they already exist, that is fine.
- Two files.
- `write_text` opens, writes and closes in one step.
- A path to one of them.
- The name without ending, the ending, and the name of the folder it lies in.
- `*` stands for anything. Only the picture fits.
[de]
- Das Werkzeug für Pfade.
- `/` fügt die Teile zusammen. Auf der Festplatte entsteht noch nichts.
- Jetzt werden die Ordner angelegt, auch `photos`. Gibt es sie schon, ist das in Ordnung.
- Zwei Dateien.
- `write_text` öffnet, schreibt und schließt in einem Schritt.
- Ein Pfad zu einer davon.
- Der Name ohne Endung, die Endung und der Name des Ordners, in dem sie liegt.
- `*` steht für alles Mögliche. Nur das Bild passt.
## mistakes
[en] **The folder does not exist.** Python creates files, but never the folder for them.
[de] **Den Ordner gibt es nicht.** Python legt Dateien an, aber nie den Ordner dafür.
```py error
from pathlib import Path
Path("missing/notes.txt").write_text("hi", encoding="utf-8")
```
[en] First `path.parent.mkdir(parents=True, exist_ok=True)`.
[de] Vorher `path.parent.mkdir(parents=True, exist_ok=True)`.
---
[en] **Looking in the wrong place.** `Path("notes.txt")` means: in the folder in which the program was **started**. That need not be the folder of your file.
[de] **Am falschen Ort suchen.** `Path("notes.txt")` heißt: in dem Ordner, in dem das Programm **gestartet** wurde. Das muss nicht der Ordner deiner Datei sein.
```py show
here = Path(__file__).parent        # the folder of this program
data = here / "notes.txt"           # works from everywhere
```
## turn
[en] Read a file name and print only its ending without the dot, in small letters. For `Trip.PNG` print `png`.
[de] Lies einen Dateinamen ein und gib nur seine Endung ohne Punkt aus, klein geschrieben. Bei `Trip.PNG` kommt `png`.
```py starter
from pathlib import Path

path = Path(input())

```
```py solution input=Trip.PNG input=a.b.txt needs=suffix
from pathlib import Path

path = Path(input())
print(path.suffix[1:].lower())
```
## extra | More that a path can do | Was ein Pfad noch kann
[en] A few useful methods:

- `path.exists()`, `path.is_file()`, `path.is_dir()`
- `folder.iterdir()`: everything in the folder
- `folder.rglob("*.py")`: searches all subfolders as well
- `path.with_suffix(".bak")`: the same name with another ending
- `path.rename(new)` and `path.unlink()`: rename and delete

Careful: `unlink()` does not use the recycle bin. What is gone is gone. Print the paths first before you delete in a loop.
[de] Ein paar nützliche Methoden:

- `path.exists()`, `path.is_file()`, `path.is_dir()`
- `folder.iterdir()`: alles in diesem Ordner
- `folder.rglob("*.py")`: durchsucht auch alle Unterordner
- `path.with_suffix(".bak")`: derselbe Name mit anderer Endung
- `path.rename(new)` und `path.unlink()`: umbenennen und löschen

Vorsicht: `unlink()` benutzt keinen Papierkorb. Weg ist weg. Gib die Pfade erst aus, bevor du in einer Schleife löschst.
```py run
from pathlib import Path
print(Path("photos/sea.png").with_suffix(".bak").as_posix())
print(Path("photos/sea.png").parts)
```

# errors
## why
[en] A file is missing, the internet is slow, somebody types nonsense: not every error is your fault. But what your program does then is up to you. It can crash, or it can react sensibly.
[de] Eine Datei fehlt, das Internet ist langsam, jemand tippt Unsinn: Nicht jeder Fehler ist deine Schuld. Aber was dein Programm dann tut, liegt bei dir. Es kann abstürzen oder vernünftig reagieren.
## lines
```py
def share(text):
    try:
        result = 60 / int(text)
    except ValueError:
        return "no number"
    except ZeroDivisionError:
        return "nobody there"
    else:
        return f"{result} each"
    finally:
        print("checked", text)

print(share("4"), share("0"), share("x"))
```
[en]
- Three calls: with 4, 0 and x.
- From here on something may go wrong.
- Two things can happen in this line. It only gets a value for `"4"`.
- Python goes through the branches from top to bottom.
- For `x`: `int` cannot read it.
- The second kind of error has a branch of its own.
- For `0`: nothing can be divided by it.
- Only if nothing went wrong.
- For `4`.
- In every case, even after a `return`.
- That is why this line appears three times.
- The three answers.
[de]
- Drei Aufrufe: mit 4, 0 und x.
- Ab hier darf etwas schiefgehen.
- In dieser Zeile können zwei Dinge passieren. Einen Wert bekommt sie nur bei `"4"`.
- Python geht die Zweige von oben nach unten durch.
- Bei `x`: `int` kann es nicht lesen.
- Die zweite Art von Fehler hat einen eigenen Zweig.
- Bei `0`: Dadurch kann man nicht teilen.
- Nur wenn nichts schiefging.
- Bei `4`.
- In jedem Fall, sogar nach einem `return`.
- Darum erscheint diese Zeile dreimal.
- Die drei Antworten.
## mistakes
[en] **Swallowing the error.** `pass` in an `except` makes it invisible. Later you wonder why the result is wrong.
[de] **Den Fehler verschlucken.** `pass` in einem `except` macht ihn unsichtbar. Später wunderst du dich, warum das Ergebnis nicht stimmt.
```py run
total = 0
for text in ["10", "2O", "5"]:
    try:
        total += int(text)
    except ValueError:
        pass
print(total)
```
[en] `2O` contains the letter O. At least report it: `print("skipped:", text)`.
[de] `2O` enthält den Buchstaben O. Melde es wenigstens: `print("skipped:", text)`.
---
[en] **The general error first.** `Exception` catches everything, so the branch below is never reached.
[de] **Der allgemeine Fehler zuerst.** `Exception` fängt alles, also wird der Zweig darunter nie erreicht.
```py run
try:
    int("x")
except Exception:
    print("something went wrong")
except ValueError:
    print("no number")
```
## turn
[en] Look up a price. If the thing does not exist (`KeyError`), print `not found`, and in the other case the price.
[de] Schlag einen Preis nach. Gibt es das Ding nicht (`KeyError`), gib `not found` aus, sonst den Preis.
```py starter
prices = {"map": 12, "pen": 2}
thing = input()

```
```py solution input=map input=car needs=except+KeyError
prices = {"map": 12, "pen": 2}
thing = input()
try:
    print(prices[thing])
except KeyError:
    print("not found")
```
## extra | The family of errors | Die Familie der Fehler
[en] Errors are classes and have parents. If you catch the parent, you catch all of its children.

- `OSError`: everything about files, such as `FileNotFoundError` and `PermissionError`
- `LookupError`: `KeyError` and `IndexError`
- `ArithmeticError`: `ZeroDivisionError`

You can also name several in brackets: `except (KeyError, IndexError):`
[de] Fehler sind Klassen und haben Eltern. Fängst du die Eltern, fängst du auch alle ihre Kinder.

- `OSError`: alles rund um Dateien, etwa `FileNotFoundError` und `PermissionError`
- `LookupError`: `KeyError` und `IndexError`
- `ArithmeticError`: `ZeroDivisionError`

Du kannst auch mehrere in Klammern nennen: `except (KeyError, IndexError):`
```py run
try:
    open("missing.txt", encoding="utf-8")
except OSError as error:
    print(type(error).__name__, error.errno)
```

# json
## why
[en] Your game has a player with a name, points and a bag full of things. How does all that get into a text file, and out again? JSON is the language that programs all over the world have agreed on.
[de] Dein Spiel hat eine Figur mit Namen, Punkten und einer Tasche voller Dinge. Wie kommt das alles in eine Textdatei und wieder heraus? JSON ist die Sprache, auf die sich Programme in aller Welt geeinigt haben.
## lines
```py
import json

game = {"name": "Mia", "points": 7, "boss": None}
with open("save.json", "w", encoding="utf-8") as file:
    json.dump(game, file)
with open("save.json", encoding="utf-8") as file:
    loaded = json.load(file)
print(json.dumps(game))
print(loaded == game, loaded is game)
```
[en]
- From the standard library.
- A dictionary, as you know it.
- Open a file for writing.
- `dump` without s: straight into the file.
- And open it again for reading.
- `load` without s: straight from the file.
- `dumps` with s, like "string": a text. In JSON, `None` is called `null`.
- The content is the same, but it is a new object.
[de]
- Aus der Standardbibliothek.
- Ein Dictionary, wie du es kennst.
- Eine Datei zum Schreiben öffnen.
- `dump` ohne s: direkt in die Datei.
- Und wieder zum Lesen öffnen.
- `load` ohne s: direkt aus der Datei.
- `dumps` mit s, wie "String": ein Text. In JSON heißt `None` `null`.
- Der Inhalt ist gleich, aber es ist ein neues Objekt.
## mistakes
[en] **Things that JSON does not know:** sets, dates and your own objects.
[de] **Dinge, die JSON nicht kennt:** Sets, Datumswerte und deine eigenen Objekte.
```py error
import json
print(json.dumps({"seen": {1, 2}}))
```
[en] Convert them first, for example with `sorted(my_set)`.
[de] Wandle sie vorher um, zum Beispiel mit `sorted(my_set)`.
---
[en] **Python quotes in JSON.** Only double quotes are allowed there, and no comma after the last value.
[de] **Python-Anführungszeichen in JSON.** Dort sind nur doppelte erlaubt und kein Komma nach dem letzten Wert.
```py error
import json
json.loads("{'name': 'Mia'}")
```
[en] The message names the line and the column.
[de] Die Meldung nennt Zeile und Spalte.
## turn
[en] The input is a line of JSON with a list of points. Print their sum.
[de] Die Eingabe ist eine Zeile JSON mit einer Liste von Punkten. Gib ihre Summe aus.
```py starter
import json

text = '{"name": "Mia", "points": [4, 9, 2]}'

```
```py solution needs=json.loads
import json

text = '{"name": "Mia", "points": [4, 9, 2]}'
player = json.loads(text)
print(sum(player["points"]))
```
## extra | Nice for people, too | Auch für Menschen schön
[en] `indent=2` makes the file readable, `ensure_ascii=False` leaves umlauts as they are, and `sort_keys=True` keeps the order the same every time, which helps when comparing two versions.
[de] `indent=2` macht die Datei lesbar, `ensure_ascii=False` lässt Umlaute, wie sie sind, und `sort_keys=True` hält die Reihenfolge immer gleich, was beim Vergleichen zweier Fassungen hilft.
```py run
import json
data = {"town": "Köln", "age": 12}
print(json.dumps(data))
print(json.dumps(data, ensure_ascii=False, sort_keys=True))
```
[en] A warning: Python also has a module `pickle`, which stores every object. But loading a pickle file can run foreign code. Use it only for files that you made yourself, and JSON for everything else.
[de] Eine Warnung: Python hat auch ein Modul `pickle`, das jedes Objekt speichert. Beim Laden einer pickle-Datei kann aber fremder Code laufen. Nimm es nur für Dateien, die du selbst gemacht hast, und JSON für alles andere.

# csv
## why
[en] Your bank, a weather station, a table from Excel: they can all export CSV. It is the simplest form of a table, and so nearly every program understands it.
[de] Deine Bank, eine Wetterstation, eine Tabelle aus Excel: Alle können CSV exportieren. Es ist die einfachste Form einer Tabelle, und darum versteht sie fast jedes Programm.
## lines
```py
import csv
import io

text = "name,points\nMia,40\nLeo,95\n"
reader = csv.DictReader(io.StringIO(text))
best = None
for row in reader:
    row["points"] = int(row["points"])
    if best is None or row["points"] > best["points"]:
        best = row
print(best["name"])
```
[en]
- The module that knows the rules of CSV.
- `StringIO` lets a text behave like an open file.
- A small table. The first line contains the names of the columns.
- The reader turns every further line into a dictionary.
- Nobody is the best yet.
- One row after the other.
- All values are texts. So convert the points at once.
- The first row, or a better one?
- Then remember the whole row.
- Leo has 95.
[de]
- Das Modul, das die Regeln von CSV kennt.
- Mit `StringIO` verhält sich ein Text wie eine offene Datei.
- Eine kleine Tabelle. Die erste Zeile enthält die Namen der Spalten.
- Der Reader macht aus jeder weiteren Zeile ein Dictionary.
- Noch ist niemand am besten.
- Eine Zeile nach der anderen.
- Alle Werte sind Texte. Wandle die Punkte also gleich um.
- Die erste Zeile oder eine bessere?
- Dann merk dir die ganze Zeile.
- Leo hat 95.
## mistakes
[en] **Calculating with texts.** `max` compares letter by letter then.
[de] **Mit Texten rechnen.** `max` vergleicht dann Buchstabe für Buchstabe.
```py run
points = ["95", "100", "40"]
print(max(points))
print(max([int(p) for p in points]))
```
---
[en] **Another separator.** In Germany, Excel writes a semicolon, because the comma is used in decimal numbers.
[de] **Ein anderes Trennzeichen.** In Deutschland schreibt Excel ein Semikolon, weil das Komma in Kommazahlen steckt.
```py run
import csv
line = ["Tea;2,50"]
print(next(csv.reader(line)))
print(next(csv.reader(line, delimiter=";")))
```
[en] With `price.replace(",", ".")` you can then turn the text into a number.
[de] Mit `price.replace(",", ".")` lässt sich der Text dann in eine Zahl umwandeln.
## turn
[en] Print the titles of all books with more than 100 pages.
[de] Gib die Titel aller Bücher mit mehr als 100 Seiten aus.
```py starter
import csv
import io

text = "title,pages\nMomo,304\nTips,80\nTimm,220\n"
for row in csv.DictReader(io.StringIO(text)):

```
```py solution needs=int
import csv
import io

text = "title,pages\nMomo,304\nTips,80\nTimm,220\n"
for row in csv.DictReader(io.StringIO(text)):
    if int(row["pages"]) > 100:
        print(row["title"])
```
## extra | Writing a table | Eine Tabelle schreiben
[en] `DictWriter` is the opposite. It puts quotes around a value by itself if there is a comma in it.
[de] `DictWriter` ist das Gegenstück. Es setzt von allein Anführungszeichen, wenn in einem Wert ein Komma steckt.
```py run
import csv
import io

out = io.StringIO()
writer = csv.DictWriter(out, ["title", "pages"], lineterminator="\n")
writer.writeheader()
writer.writerow({"title": "Tea, a story", "pages": 90})
print(out.getvalue())
```
[en] CSV or JSON? CSV fits plain tables in which all rows look alike. JSON fits nested data, and it keeps numbers and texts apart.
[de] CSV oder JSON? CSV passt für einfache Tabellen, in denen alle Zeilen gleich aussehen. JSON passt für verschachtelte Daten und hält Zahlen und Texte auseinander.

# dates
## why
[en] How many days are left until your birthday? Months have 28 to 31 days, and every four years there is one more, but not always. Leave that to somebody who knows all the exceptions.
[de] Wie viele Tage sind es noch bis zu deinem Geburtstag? Monate haben 28 bis 31 Tage, und alle vier Jahre kommt einer dazu, aber nicht immer. Überlass das jemandem, der alle Ausnahmen kennt.
## lines
```py
from datetime import date, timedelta

today = date(2026, 12, 26)
birthday = date(2027, 3, 1)
left = birthday - today
print(left.days)
print(today + timedelta(weeks=1))
print(birthday.strftime("%d.%m."), birthday.weekday())
```
[en]
- `date` is a day, `timedelta` is a length of time.
- Year, month, day. The real current day is `date.today()`.
- The next birthday.
- Day minus day gives a length of time.
- As a normal number.
- Day plus length gives a day again, here in the next year.
- Day and month as you like them. `weekday()` counts from Monday, which is 0.
[de]
- `date` ist ein Tag, `timedelta` ist eine Zeitspanne.
- Jahr, Monat, Tag. Der echte heutige Tag ist `date.today()`.
- Der nächste Geburtstag.
- Tag minus Tag ergibt eine Zeitspanne.
- Als normale Zahl.
- Tag plus Zeitspanne ergibt wieder einen Tag, hier im nächsten Jahr.
- Tag und Monat, wie du sie magst. `weekday()` zählt ab Montag, der ist 0.
## mistakes
[en] **Comparing dates as texts.** "24.12." and "3.1.": the text comparison only looks at the first characters.
[de] **Datumswerte als Text vergleichen.** "24.12." und "3.1.": Der Textvergleich sieht nur auf die ersten Zeichen.
```py run
print("24.12.2026" < "3.1.2026")
from datetime import date
print(date(2026, 12, 24) < date(2026, 1, 3))
```
---
[en] **Mixing up %m and %M.** Small `%m` is the month, capital `%M` the minute.
[de] **%m und %M verwechseln.** Kleines `%m` ist der Monat, großes `%M` die Minute.
```py run
from datetime import datetime
moment = datetime(2026, 12, 24, 18, 30)
print(moment.strftime("%d.%M."), moment.strftime("%d.%m."))
```
## turn
[en] Read two dates such as `2026-02-27`, each in its own line. Print the number of days between them.
[de] Lies zwei Datumsangaben wie `2026-02-27` ein, jede in einer eigenen Zeile. Gib die Anzahl der Tage dazwischen aus.
```py starter
from datetime import date

start = date.fromisoformat(input())
end = date.fromisoformat(input())

```
```py solution input=2026-02-27,2026-03-02 input=2028-02-27,2028-03-02
from datetime import date

start = date.fromisoformat(input())
end = date.fromisoformat(input())
print((end - start).days)
```
## extra | Time zones | Zeitzonen
[en] "Tomorrow at 8" is a different moment in Tokyo than in Berlin. A `datetime` without a time zone is called **naive**, because it does not know where it is. For programs with users in several countries, store the time in UTC and convert it only for the display.
[de] "Morgen um 8" ist in Tokio ein anderer Moment als in Berlin. Ein `datetime` ohne Zeitzone heißt **naiv**, weil es nicht weiß, wo es ist. Bei Programmen für mehrere Länder speichere die Zeit in UTC und rechne erst für die Anzeige um.
```py run
from datetime import datetime, timedelta, timezone

utc = datetime(2026, 12, 24, 18, 0, tzinfo=timezone.utc)
tokyo = timezone(timedelta(hours=9))
print(utc.isoformat())
print(utc.astimezone(tokyo).strftime("%d.%m. %H:%M"))
```
[en] The form year-month-day (ISO 8601) has another advantage: as a text it is sorted correctly, too.
[de] Die Form Jahr-Monat-Tag (ISO 8601) hat noch einen Vorteil: Sie lässt sich auch als Text richtig sortieren.

# packages
## why
[en] You want to draw a chart. Somebody has worked on exactly that for twenty years and gives it away for free. One command, and you have it. You only have to know how to keep order while doing so.
[de] Du willst ein Diagramm zeichnen. Jemand arbeitet genau daran seit zwanzig Jahren und verschenkt es. Ein Befehl, und du hast es. Du musst nur wissen, wie du dabei Ordnung hältst.
## lines
```py show
python -m venv .venv
.venv\Scripts\activate
python -m pip install rich
python -m pip list
python -m pip freeze > requirements.txt
deactivate
```
[en]
- Makes a folder `.venv` with a Python of its own for this project.
- From now on, `python` means the one in the folder. You see `(.venv)` at the start of the line. On a Mac or Linux: `source .venv/bin/activate`.
- Fetches the package `rich` from PyPI, and everything that it needs itself.
- Shows what is installed here.
- Writes all packages with their exact versions into a file.
- Leaves the environment again.
[de]
- Legt einen Ordner `.venv` an, mit einem eigenen Python für dieses Projekt.
- Ab jetzt ist mit `python` das im Ordner gemeint. Am Zeilenanfang steht `(.venv)`. Auf dem Mac und unter Linux: `source .venv/bin/activate`.
- Holt das Paket `rich` von PyPI und alles, was es selbst braucht.
- Zeigt, was hier installiert ist.
- Schreibt alle Pakete mit genauer Version in eine Datei.
- Verlässt die Umgebung wieder.
## mistakes
[en] **Installed, but not found.** `ModuleNotFoundError` although pip said that all is well: then `pip` and `python` belong to two different Pythons.
[de] **Installiert, aber nicht gefunden.** `ModuleNotFoundError`, obwohl pip zufrieden war: Dann gehören `pip` und `python` zu zwei verschiedenen Pythons.
```py error
import not_installed_yet
```
[en] That is why you write `python -m pip install ...`: it installs for exactly the Python that you call.
[de] Darum schreibst du `python -m pip install ...`: So wird genau für das Python installiert, das du aufrufst.
---
[en] **The .venv folder in the project's history.** It is large and only works on your computer. Do not pass it on. `requirements.txt` is enough to build it again anywhere.
[de] **Den Ordner .venv weitergeben.** Er ist groß und funktioniert nur auf deinem Computer. Behalte ihn für dich. `requirements.txt` genügt, um ihn überall neu zu bauen.
## turn
[en] A `requirements.txt` has one package per line. Print only the names, without the version behind `>=`.
[de] Eine `requirements.txt` hat ein Paket pro Zeile. Gib nur die Namen aus, ohne die Version hinter `>=`.
```py starter
lines = ["pandas>=2.2", "matplotlib", "rich>=13"]

```
```py solution needs=split
lines = ["pandas>=2.2", "matplotlib", "rich>=13"]
for line in lines:
    print(line.split(">=")[0])
```
## extra | How do I choose a package? | Wie wähle ich ein Paket aus?
[en] Before you install something, look at its page on PyPI:

- Is the name spelled correctly? Fake packages have names that look almost the same.
- When was the last version? Something that nobody has cared for in six years is risky.
- Is there documentation, and a link to the source code?
- Do you need it at all? For a small thing, ten lines of your own are better.

Version numbers often have three parts: `2.4.1`. The first changes when something old no longer works, the second for new features, the third for repairs.
[de] Bevor du etwas installierst, sieh dir seine Seite auf PyPI an:

- Ist der Name richtig geschrieben? Falsche Pakete haben Namen, die fast gleich aussehen.
- Von wann ist die letzte Version? Um etwas, das seit sechs Jahren niemand pflegt, mach lieber einen Bogen.
- Gibt es eine Dokumentation und einen Link zum Quellcode?
- Brauchst du es überhaupt? Für eine Kleinigkeit sind zehn eigene Zeilen besser.

Versionsnummern haben oft drei Teile: `2.4.1`. Der erste ändert sich, wenn etwas Altes nicht mehr geht, der zweite bei neuen Funktionen, der dritte bei Reparaturen.

# pandas
## why
[en] A table with 50,000 rows, and the question: what is the average per city? With loops that is a lot of code. pandas answers it in one line, and most people who work with data use it.
[de] Eine Tabelle mit 50.000 Zeilen und die Frage: Wie hoch ist der Durchschnitt pro Stadt? Mit Schleifen ist das viel Code. pandas beantwortet es in einer Zeile, und die meisten, die mit Daten arbeiten, nutzen es.
## lines
```py show
import pandas as pd
table = pd.read_csv("weather.csv")
print(table.head())
warm = table[table["degrees"] > 20]
print(len(warm))
print(table.groupby("city")["degrees"].mean())
table["fahrenheit"] = table["degrees"] * 9 / 5 + 32
```
[en]
- Everybody uses the short name `pd`.
- Reads the file. The first line becomes the names of the columns.
- Always look first: the first five rows.
- `table["degrees"] > 20` gives a yes or no for each row. The brackets keep the rows with yes.
- How many are they?
- Read it from left to right: group by city, take the column, form the average.
- Calculates a whole column at once, without a loop.
[de]
- Alle benutzen den kurzen Namen `pd`.
- Liest die Datei. Die erste Zeile liefert die Namen der Spalten.
- Immer zuerst ansehen: die ersten fünf Zeilen.
- `table["degrees"] > 20` ergibt für jede Zeile Ja oder Nein. Die Klammern behalten die Zeilen mit Ja.
- Wie viele sind es?
- Lies es von links nach rechts: nach Stadt gruppieren, die Spalte nehmen, den Durchschnitt bilden.
- Berechnet eine ganze Spalte auf einmal, ohne Schleife.
## mistakes
[en] **and instead of &.** For whole columns you need `&` and `|`, and brackets around each condition.
[de] **and statt &.** Bei ganzen Spalten brauchst du `&` und `|` und Klammern um jede Bedingung.
```py show
table[table["a"] > 1 and table["b"] < 5]        # ValueError
table[(table["a"] > 1) & (table["b"] < 5)]      # right
```
---
[en] **The result is thrown away.** Most methods give you a new table and leave the old one as it is.
[de] **Das Ergebnis geht verloren.** Die meisten Methoden liefern eine neue Tabelle und lassen die alte, wie sie ist.
```py show
table.dropna()               # changes nothing
table = table.dropna()       # right
```
## turn
[en] What `groupby` and `mean` do, you can build yourself: `degrees` contains a list for each city. Print every city with its average, for example `Ulm 11.0`.
[de] Was `groupby` und `mean` tun, kannst du selbst bauen: `degrees` enthält für jede Stadt eine Liste. Gib jede Stadt mit ihrem Durchschnitt aus, zum Beispiel `Ulm 11.0`.
```py starter
degrees = {"Ulm": [10, 12], "Bonn": [14, 15, 16]}

```
```py solution needs=sum,len
degrees = {"Ulm": [10, 12], "Bonn": [14, 15, 16]}
for city, values in degrees.items():
    print(city, sum(values) / len(values))
```
## extra | First look, then calculate | Erst ansehen, dann rechnen
[en] Five questions for every new table:

- `table.shape`: how many rows and columns?
- `table.dtypes`: are numbers really stored as numbers?
- `table.isna().sum()`: where are gaps?
- `table.describe()`: smallest, largest, average. Is a temperature of 999 among them?
- `table.duplicated().sum()`: are there rows twice?

And one warning about averages: if nine people earn 2,000 and one earns 100,000, the average is 11,800, and that describes nobody. The **median**, the value in the middle, is 2,000.
[de] Fünf Fragen an jede neue Tabelle:

- `table.shape`: Wie viele Zeilen und Spalten?
- `table.dtypes`: Sind Zahlen wirklich als Zahlen gespeichert?
- `table.isna().sum()`: Wo sind Lücken?
- `table.describe()`: Kleinstes, Größtes, Durchschnitt. Ist eine Temperatur von 999 dabei?
- `table.duplicated().sum()`: Gibt es Zeilen doppelt?

Und eine Warnung zum Durchschnitt: Verdienen neun Leute 2.000 und einer 100.000, ist der Durchschnitt 11.800, und das beschreibt niemanden. Der **Median**, der Wert in der Mitte, ist 2.000.
```py run
from statistics import mean, median
money = [2000] * 9 + [100000]
print(mean(money), median(money))
```

# chart
## why
[en] A column of 365 numbers says nothing to anybody. As a line you see the summer, the winter and the one strange day in March within a second. Our eyes are better at pictures than at tables.
[de] Eine Spalte mit 365 Zahlen sagt niemandem etwas. Als Linie siehst du in einer Sekunde den Sommer, den Winter und den einen seltsamen Tag im März. Unsere Augen können Bilder besser als Tabellen.
## lines
```py show
import matplotlib.pyplot as plt
cities = ["Ulm", "Bonn"]
rain = [40, 65]
plt.bar(cities, rain, color="steelblue")
plt.title("Rain in May 2026")
plt.ylabel("mm")
plt.savefig("rain.png", dpi=150)
plt.close()
```
[en]
- The usual short name is `plt`.
- What stands below the bars.
- The heights, in the same order.
- `bar` for comparing things. For something that runs over time, take `plot`.
- What does the chart show, where and when?
- A number without a unit is worth nothing.
- Stores the picture. A larger `dpi` makes it sharper.
- Tidies up, so that the next chart begins empty.
[de]
- Der übliche kurze Name ist `plt`.
- Was unter den Balken steht.
- Die Höhen, in derselben Reihenfolge.
- `bar`, um Dinge zu vergleichen. Für einen Verlauf über die Zeit nimm `plot`.
- Was zeigt das Diagramm, wo und wann?
- Eine Zahl ohne Einheit ist nichts wert.
- Speichert das Bild. Ein größeres `dpi` macht es schärfer.
- Räumt auf, damit das nächste Diagramm leer beginnt.
## mistakes
[en] **Different lengths.** Every bar needs a height. matplotlib then reports "shape mismatch".
[de] **Verschiedene Längen.** Jeder Balken braucht eine Höhe. matplotlib meldet sonst "shape mismatch".
---
[en] **An empty picture.** `plt.show()` before `savefig` closes the chart in many programs, and then an empty one is stored. Store it first, then show it.
[de] **Ein leeres Bild.** `plt.show()` vor `savefig` schließt in vielen Programmen das Diagramm, und dann wird ein leeres gespeichert. Erst speichern, dann zeigen.
---
[en] **A cut-off axis.** If the axis of a bar chart begins at 95, the difference between 96 and 98 looks huge. Bars should always begin at 0, otherwise the chart lies.
[de] **Eine abgeschnittene Achse.** Beginnt die Achse eines Balkendiagramms bei 95, wirkt der Unterschied zwischen 96 und 98 riesig. Balken sollten immer bei 0 beginnen, sonst lügt das Diagramm.
## turn
[en] Draw a bar chart out of text. For every city print the name, a space and one `#` for every 10 mm of rain.
[de] Zeichne ein Balkendiagramm aus Text. Gib für jede Stadt den Namen, ein Leerzeichen und ein `#` je 10 mm Regen aus.
```py starter
rain = {"Ulm": 40, "Bonn": 60}

```
```py solution needs=*
rain = {"Ulm": 40, "Bonn": 60}
for city, amount in rain.items():
    print(city, "#" * (amount // 10))
```
## extra | Which chart for what? | Welches Diagramm wofür?
[en] The question decides:

- **How does it change over time?** A line.
- **Who has more?** Bars, sorted by size.
- **Do two things belong together?** Points: each one has two values, such as size and weight.
- **How are the values spread?** A histogram: how many fall into each range?

Avoid pie charts with more than three pieces: nobody can compare the angles. And do not rely on red and green alone, because about one man in twelve sees them badly.
[de] Die Frage entscheidet:

- **Wie ändert es sich mit der Zeit?** Eine Linie.
- **Wer hat mehr?** Balken, nach Größe sortiert.
- **Hängen zwei Dinge zusammen?** Punkte: Jeder hat zwei Werte, etwa Größe und Gewicht.
- **Wie verteilen sich die Werte?** Ein Histogramm: Wie viele fallen in jeden Bereich?

Meide Kreisdiagramme mit mehr als drei Stücken: Winkel kann niemand gut vergleichen. Und verlass dich nicht nur auf Rot und Grün, denn etwa jeder zwölfte Mann sieht sie schlecht.

# pytest2
## why
[en] A program that reads files and gets broken data needs many tests: ten broken dates, an empty file, a missing one. Copying the same test ten times is no fun. pytest has something better.
[de] Ein Programm, das Dateien liest und kaputte Daten bekommt, braucht viele Tests: zehn kaputte Datumsangaben, eine leere Datei, eine fehlende. Denselben Test zehnmal zu kopieren macht keinen Spaß. pytest kann es besser.
## lines
```py show
import pytest
from tools import to_minutes

@pytest.mark.parametrize("text, minutes", [
    ("1:30", 90),
    ("0:05", 5),
])
def test_right(text, minutes):
    assert to_minutes(text) == minutes

def test_wrong():
    with pytest.raises(ValueError, match="time"):
        to_minutes("soon")
```
[en]
- For the special tools you have to import pytest itself.
- The function that is tested.
- The names of the values that each run gets.
- First run.
- Second run. A further case costs only one line.
- The end of the list.
- The names appear again as parameters.
- One test, but pytest counts and reports two.
- What about broken input?
- Everything in this block has to raise a `ValueError` whose text contains "time".
- If no error comes, the test fails.
[de]
- Für die besonderen Werkzeuge musst du pytest selbst importieren.
- Die Funktion, die getestet wird.
- Die Namen der Werte, die jeder Durchlauf bekommt.
- Erster Durchlauf.
- Zweiter Durchlauf. Ein weiterer Fall kostet nur eine Zeile.
- Das Ende der Liste.
- Die Namen tauchen als Parameter wieder auf.
- Ein Test, aber pytest zählt und meldet zwei.
- Was ist mit kaputter Eingabe?
- Alles in diesem Block muss einen `ValueError` auslösen, dessen Text "time" enthält.
- Kommt kein Fehler, scheitert der Test.
## mistakes
[en] **Too much inside raises.** After the first error, the rest of the block is skipped. So only one call belongs in there.
[de] **Zu viel in raises.** Nach dem ersten Fehler wird der Rest des Blocks übersprungen. Es gehört also nur ein Aufruf hinein.
```py show
with pytest.raises(ValueError):
    to_minutes("soon")
    assert to_minutes("1:00") == 99     # never runs!
```
---
[en] **Tests that use real files.** They then depend on your computer and leave rubbish behind. `tmp_path` gives every test an empty folder of its own.
[de] **Tests mit echten Dateien.** Sie hängen dann von deinem Computer ab und lassen Müll zurück. `tmp_path` gibt jedem Test einen eigenen leeren Ordner.
## turn
[en] What `pytest.raises` does, you can write with `try`. Complete `raises_value_error`: `True` if `function(value)` raises a `ValueError`, otherwise `False`.
[de] Was `pytest.raises` tut, kannst du mit `try` schreiben. Vervollständige `raises_value_error`: `True`, wenn `function(value)` einen `ValueError` auslöst, sonst `False`.
```py starter
def raises_value_error(function, value):


print(raises_value_error(int, "x"))
print(raises_value_error(int, "7"))
```
```py solution needs=try,except
def raises_value_error(function, value):
    try:
        function(value)
    except ValueError:
        return True
    return False

print(raises_value_error(int, "x"))
print(raises_value_error(int, "7"))
```
## extra | Fixtures and fake things | Fixtures und falsche Dinge
[en] `tmp_path` is a **fixture**: something that pytest prepares for a test. You can write your own. The test simply asks for it by name.
[de] `tmp_path` ist eine **Fixture**: etwas, das pytest für einen Test vorbereitet. Du kannst eigene schreiben. Der Test fragt einfach mit dem Namen danach.
```py show
@pytest.fixture
def player():
    return {"name": "Mia", "points": 0}

def test_start(player):
    assert player["points"] == 0

def test_no_internet(monkeypatch):
    monkeypatch.setattr("weather.download", lambda city: "12,5")
    assert weather.degrees("Ulm") == 12.5
```
[en] Every test gets a fresh player. And `monkeypatch` replaces a part of your program for one test, here the slow and unreliable download.
[de] Jeder Test bekommt eine frische Figur. Und `monkeypatch` ersetzt für einen Test einen Teil deines Programms, hier den langsamen und unzuverlässigen Download.
