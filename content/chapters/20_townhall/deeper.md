# argv
## why
[en] `python copy.py photo.png backup` is quicker than answering two questions with `input()`. And above all, another program or a timetable can start it, without anybody sitting at the keyboard.
[de] `python copy.py photo.png backup` geht schneller, als zwei Fragen mit `input()` zu beantworten. Und vor allem kann ein anderes Programm oder ein Zeitplan es starten, ohne dass jemand an der Tastatur sitzt.
## lines
```py
import sys

sys.argv = ["repeat.py", "hello", "3"]
arguments = sys.argv[1:]
if len(arguments) != 2:
    print("usage: repeat.py TEXT TIMES")
else:
    text, times = arguments
    print(text * int(times))
```
[en]
- The arguments are in the module `sys`.
- Only for trying out here. Normally the terminal fills the list: `python repeat.py hello 3`.
- Leave out the name of the program itself.
- Is something missing, or is there too much?
- Then say how it is done. `TEXT` in capitals stands for something of your own.
- Otherwise
- unpack them.
- Everything arrives as text, so the number has to be converted.
[de]
- Die Argumente stecken im Modul `sys`.
- Nur hier zum Ausprobieren. Normalerweise füllt das Terminal die Liste: `python repeat.py hello 3`.
- Den Namen des Programms selbst weglassen.
- Fehlt etwas, oder ist es zu viel?
- Dann sag, wie es geht. `TEXT` in Großbuchstaben steht für etwas Eigenes.
- Sonst
- auspacken.
- Alles kommt als Text an, die Zahl muss also umgewandelt werden.
## mistakes
[en] **Simply reaching in.** If somebody starts the program without arguments, they see a traceback instead of help.
[de] **Einfach hineingreifen.** Startet jemand das Programm ohne Argumente, sieht er einen Traceback statt einer Hilfe.
```py error
import sys
sys.argv = ["repeat.py"]
print(sys.argv[1])
```
---
[en] **Spaces in an argument.** The terminal cuts at the spaces. Whoever wants to pass `my photo.png` as one argument has to put it in quotation marks: `python copy.py "my photo.png"`.
[de] **Leerzeichen in einem Argument.** Das Terminal trennt an den Leerzeichen. Wer `my photo.png` als ein Argument übergeben will, muss es in Anführungszeichen setzen: `python copy.py "my photo.png"`.
## turn
[en] Print the sum of all arguments, no matter how many there are.
[de] Gib die Summe aller Argumente aus, egal wie viele es sind.
```py starter
import sys

sys.argv = ["add.py", "4", "8", "30"]

```
```py solution needs=[1:]
import sys

sys.argv = ["add.py", "4", "8", "30"]
print(sum(int(text) for text in sys.argv[1:]))
```
## extra | Programs in a chain | Programme in einer Kette
[en] In the terminal, `|` connects programs: the output of the left one becomes the input of the right one. For this, your program reads from `sys.stdin`, line by line, like from a file.
[de] Im Terminal verbindet `|` Programme: Die Ausgabe des linken wird die Eingabe des rechten. Dafür liest dein Programm aus `sys.stdin`, Zeile für Zeile, wie aus einer Datei.
```py show
type names.txt | python shout.py          (Windows)
cat names.txt | python shout.py           (Mac, Linux)
```
```py run input=ann,ben
import sys

for line in sys.stdin:
    print(line.strip().upper())
```
[en] That is an old and very good idea: many small tools, each of which can do one thing, put together as needed.
[de] Das ist eine alte und sehr gute Idee: viele kleine Werkzeuge, die je eine Sache können und nach Bedarf verbunden werden.

# argparse
## why
[en] Nobody remembers whether the number or the file comes first. Good tools explain themselves: `--help` shows everything, and wrong input is answered with a friendly sentence. `argparse` gives you that almost for free.
[de] Niemand merkt sich, ob erst die Zahl oder erst die Datei kommt. Gute Werkzeuge erklären sich selbst: `--help` zeigt alles, und auf falsche Eingaben folgt ein freundlicher Satz. Bei `argparse` bekommst du das fast geschenkt.
## lines
```py
import argparse

parser = argparse.ArgumentParser(prog="stamp")
parser.add_argument("files", nargs="+")
parser.add_argument("--color", choices=["red", "blue"])
parser.add_argument("-c", "--copies", type=int, default=1)
args = parser.parse_args(["a.txt", "b.txt", "-c", "2"])
print(args.files, args.copies)
print(args.color)
```
[en]
- Part of Python.
- `prog` is the name shown in the help.
- Without dashes: required. `nargs="+"` collects one or more in a list.
- Only these two values are allowed, everything else is refused with a message.
- A short and a long name. `type=int` converts, and complains about `-c two`.
- For trying out with a list. In the real program the brackets are empty.
- The long name becomes the attribute.
- Not given and no default: `None`.
[de]
- Teil von Python.
- `prog` ist der Name, der in der Hilfe steht.
- Ohne Striche: Pflicht. `nargs="+"` sammelt eins oder mehrere in einer Liste.
- Nur diese beiden Werte sind erlaubt, alles andere wird mit einer Meldung abgelehnt.
- Ein kurzer und ein langer Name. `type=int` wandelt um und beschwert sich über `-c two`.
- Zum Ausprobieren mit einer Liste. Im echten Programm bleiben die Klammern leer.
- Der lange Name wird zum Attribut.
- Nicht angegeben und kein Standardwert: `None`.
## mistakes
[en] **A dash in the name.** `--dry-run` cannot become an attribute with a minus. argparse makes `args.dry_run` of it.
[de] **Ein Bindestrich im Namen.** Aus `--dry-run` kann kein Attribut mit Minus werden. argparse macht `args.dry_run` daraus.
```py run
import argparse
parser = argparse.ArgumentParser()
parser.add_argument("--dry-run", action="store_true")
print(parser.parse_args(["--dry-run"]).dry_run)
```
---
[en] **type=bool.** Every text that is not empty is true, even `"False"`. For switches, use `action="store_true"`.
[de] **type=bool.** Jeder nicht leere Text ist wahr, sogar `"False"`. Für Schalter nimm `action="store_true"`.
```py run
import argparse
parser = argparse.ArgumentParser()
parser.add_argument("--loud", type=bool)
print(parser.parse_args(["--loud", "False"]).loud)
```
## turn
[en] Add an option `--width` (whole number, normally 10) to the parser. The program prints a line of this width.
[de] Ergänze beim Parser die Option `--width` (ganze Zahl, normalerweise 10). Das Programm gibt eine Linie dieser Breite aus.
```py starter
import argparse

parser = argparse.ArgumentParser(prog="line")
parser.add_argument("char")

for command in (["-"], ["=", "--width", "4"]):
    args = parser.parse_args(command)
    print(args.char * args.width)
```
```py solution needs=default
import argparse

parser = argparse.ArgumentParser(prog="line")
parser.add_argument("char")
parser.add_argument("--width", type=int, default=10)

for command in (["-"], ["=", "--width", "4"]):
    args = parser.parse_args(command)
    print(args.char * args.width)
```
## extra | Subcommands | Unterbefehle
[en] `git add`, `git commit`, `pip install`: large tools have commands within the command. With `add_subparsers`, each of them gets options of its own.
[de] `git add`, `git commit`, `pip install`: Große Werkzeuge haben Befehle im Befehl. Mit `add_subparsers` bekommt jeder davon eigene Optionen.
```py run
import argparse

parser = argparse.ArgumentParser(prog="tasks")
commands = parser.add_subparsers(dest="command", required=True)
add = commands.add_parser("add", help="write down a new task")
add.add_argument("text")
commands.add_parser("list", help="show all tasks")

args = parser.parse_args(["add", "buy ink"])
print(args.command, "|", args.text)
print(parser.parse_args(["list"]).command)
```

# exit
## why
[en] A postman does not have to know what is in a letter. A tick is enough: delivered or not. For programs, this tick is the exit code. Other programs can react to it without reading a single word.
[de] Wer Briefe austrägt, muss nicht wissen, was darin steht. Ein Haken genügt: zugestellt oder nicht. Bei Programmen ist dieser Haken der Exit-Code. Andere Programme können darauf reagieren, ohne ein Wort zu lesen.
## lines
```py
import sys

def main(pages):
    if pages < 1:
        print("error: nothing to print", file=sys.stderr)
        return 2
    print("printed", pages)
    return 0

code = main(3)
print("exit code", code)
```
[en]
- For `stderr` and `exit`.
- The whole program in one function, so tests can call it.
- Check first.
- Errors go to `stderr`, the second output channel.
- 2 usually means "used wrongly", 1 "something went wrong".
- The normal output goes to `stdout`.
- 0 is success. All other numbers are kinds of failure.
- At the end of a real program stands `sys.exit(main(3))`.
- Here we only look at the number.
[de]
- Für `stderr` und `exit`.
- Das ganze Programm in einer Funktion, so können Tests sie aufrufen.
- Erst prüfen.
- Fehler gehen nach `stderr`, dem zweiten Ausgabekanal.
- 2 heißt meist "falsch benutzt", 1 "etwas ging schief".
- Die normale Ausgabe geht nach `stdout`.
- 0 ist Erfolg. Alle anderen Zahlen sind Arten von Misserfolg.
- Am Ende eines echten Programms steht `sys.exit(main(3))`.
- Hier sehen wir uns nur die Zahl an.
## mistakes
[en] **sys.exit deep in a function.** It is an exception (`SystemExit`) and ends the whole program. Nobody can use this function any more in another program. Return a value or raise an error, and call `sys.exit` only at the very outside.
[de] **sys.exit tief in einer Funktion.** Es ist eine Ausnahme (`SystemExit`) und beendet das ganze Programm. Niemand kann diese Funktion mehr in einem anderen Programm benutzen. Gib einen Wert zurück oder löse einen Fehler aus, und ruf `sys.exit` nur ganz außen auf.
```py run
import sys

def load():
    sys.exit("no file")

try:
    load()
except SystemExit as stop:
    print("caught:", stop.code)
```
## turn
[en] Complete `main`: if the age is below 0, print `invalid` to `stderr` and return 1. Otherwise print `ok` and return 0.
[de] Vervollständige `main`: Ist das Alter kleiner als 0, gib `invalid` auf `stderr` aus und 1 zurück. Sonst gib `ok` aus und 0 zurück.
```py starter
import sys

def main(age):


print(main(12), main(-3))
```
```py solution needs=stderr
import sys

def main(age):
    if age < 0:
        print("invalid", file=sys.stderr)
        return 1
    print("ok")
    return 0

print(main(12), main(-3))
```
## extra | Seeing it in the terminal | Im Terminal ansehen
[en] After each command, you can ask for the exit code of the last program:
[de] Nach jedem Befehl kannst du nach dem Exit-Code des letzten Programms fragen:
```py show
python tool.py
echo $LASTEXITCODE          (PowerShell)
echo $?                     (Mac, Linux)

python tool.py > result.txt          only the normal output
python tool.py 2> errors.txt         only the errors
```
[en] An unhandled exception gives the code 1 automatically. That is how GitHub notices that your tests have failed: pytest ends with a number other than 0, and the tick turns into a red cross.
[de] Eine nicht gefangene Ausnahme ergibt automatisch den Code 1. So merkt GitHub, dass deine Tests gescheitert sind: pytest endet mit einer anderen Zahl als 0, und aus dem Haken wird ein rotes Kreuz.

# logging
## why
[en] The program failed last night at 3 o'clock, and nobody was watching. A captain would look into the logbook. `logging` keeps such a book: when, how important, what.
[de] Das Programm ist heute Nacht um 3 gescheitert, und niemand hat zugesehen. Auf einem Schiff sähe man jetzt ins Logbuch. `logging` führt so ein Buch: wann, wie wichtig, was.
## lines
```py
import logging
import sys

logging.basicConfig(stream=sys.stdout, level="INFO",
                    format="%(levelname)s: %(message)s")
log = logging.getLogger("office")
log.debug("counter = %s", 7)
log.info("open")
try:
    1 / 0
except ZeroDivisionError:
    log.error("cannot divide", exc_info=False)
```
[en]
- Part of Python.
- So that we see it in the normal output here.
- Set up **once**, at the start of the program. From `INFO` upwards, everything is shown.
- What a line looks like. With `%(asctime)s` you also get the time.
- Each module gets a logger with its own name, usually `__name__`.
- `DEBUG` is below `INFO`, so nothing appears. But the line may stay in the program.
- This one is shown.
- Something goes wrong here.
- For the example.
- The error is caught,
- but it is not lost. With `log.exception("...")` the whole traceback would be in the log as well.
[de]
- Teil von Python.
- Damit wir es hier in der normalen Ausgabe sehen.
- **Einmal** einrichten, am Anfang des Programms. Ab `INFO` wird alles gezeigt.
- Wie eine Zeile aussieht. Mit `%(asctime)s` steht auch die Uhrzeit dabei.
- Jedes Modul bekommt einen Logger mit eigenem Namen, meist `__name__`.
- `DEBUG` liegt unter `INFO`, also erscheint nichts. Die Zeile darf aber im Programm bleiben.
- Das hier wird gezeigt.
- Hier geht etwas schief.
- Für das Beispiel.
- Der Fehler wird gefangen,
- geht aber nicht verloren. Mit `log.exception("...")` stünde auch der ganze Traceback im Log.
## mistakes
[en] **Nothing appears.** Without setting anything up, only `WARNING` and above is shown.
[de] **Es erscheint nichts.** Ohne Einrichtung wird erst ab `WARNING` etwas gezeigt.
```py run
import logging
log = logging.getLogger("office")
log.info("is anybody there?")
print(log.getEffectiveLevel() == logging.WARNING)
```
---
[en] **Secrets in the log.** Log files are often sent on when searching for errors. Passwords, keys and private data do not belong there.
[de] **Geheimnisse im Log.** Logdateien werden bei der Fehlersuche oft weitergegeben. Passwörter, Schlüssel und private Daten gehören nicht hinein.
## turn
[en] Report `paper low` as a **warning** and `printing` as an **info**. Set up the logging so that both appear.
[de] Melde `paper low` als **Warnung** und danach `printing` als **Info**. Richte das Logging so ein, dass beides erscheint.
```py starter
import logging
import sys

logging.basicConfig(stream=sys.stdout,
                    format="%(levelname)s: %(message)s")
log = logging.getLogger("printer")

```
```py solution needs=INFO,warning(,info(
import logging
import sys

logging.basicConfig(stream=sys.stdout, level=logging.INFO,
                    format="%(levelname)s: %(message)s")
log = logging.getLogger("printer")
log.warning("paper low")
log.info("printing")
```
## extra | Into a file | In eine Datei
[en] Usually the log goes into a file. So that it does not grow forever, a `RotatingFileHandler` begins a new one at a certain size and keeps only a few old ones.
[de] Meistens geht das Log in eine Datei. Damit sie nicht ewig wächst, beginnt ein `RotatingFileHandler` ab einer gewissen Größe eine neue und behält nur ein paar alte.
```py run
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

handler = RotatingFileHandler("app.log", maxBytes=200, backupCount=2)
log = logging.getLogger("app")
log.setLevel(logging.INFO)
log.addHandler(handler)
for n in range(30):
    log.info("message number %s", n)
print(sorted(path.name for path in Path(".").glob("app.log*")))
```
[en] When do you take `print`, and when `logging`? `print` is the **result** that the user wanted. `logging` is everything that you would like to know about how it came about.
[de] Wann nimmst du `print` und wann `logging`? `print` ist das **Ergebnis**, das jemand haben wollte. `logging` ist alles, was du über seine Entstehung wissen willst.

# git
## why
[en] `report_new.py`, `report_new2.py`, `report_REALLY_final.py`: everybody has had such a folder. git keeps **one** file and remembers every version of it, with date and reason.
[de] `report_neu.py`, `report_neu2.py`, `report_WIRKLICH_final.py`: So einen Ordner hatten alle schon einmal. git behält **eine** Datei und merkt sich jede Fassung davon, mit Datum und Grund.
## lines
```py show
git switch -c dark-mode
git add settings.py
git commit -m "Add a dark theme"
git switch main
git merge dark-mode
git push
```
[en]
- A new branch, and go there at once. Your main version is safe.
- Put this change on the pile for the next commit. Nothing has been saved yet.
- Now the step is saved, with a message that says what it does.
- Back to the main path. The files on your disk change with it!
- Bring over the changes from the branch.
- Up to now everything happened on your computer only. This sends the commits to GitHub.
[de]
- Ein neuer Branch, und gleich dorthin wechseln. Deine Hauptfassung ist in Sicherheit.
- Diese Änderung auf den Stapel für den nächsten Commit legen. Gespeichert ist noch nichts.
- Jetzt ist der Schritt gesichert, mit einer Nachricht, die sagt, was er tut.
- Zurück zum Hauptweg. Die Dateien auf deiner Festplatte ändern sich mit!
- Die Änderungen aus dem Branch herüberholen.
- Bisher geschah alles nur auf deinem Computer. Das hier schickt die Commits zu GitHub.
## mistakes
[en] **A merge conflict.** Two branches have changed the same line. git does not guess, but asks you:
[de] **Ein Merge-Konflikt.** Zwei Branches haben dieselbe Zeile geändert. git rät nicht, sondern fragt dich:
```py show
<<<<<<< HEAD
color = "black"
=======
color = "navy"
>>>>>>> dark-mode
```
[en] Keep the line that is right, delete the three marker lines, then `git add` and `git commit`. No drama, that is quite normal.
[de] Behalte die richtige Zeile, lösche die drei Markierungszeilen, dann `git add` und `git commit`. Kein Drama, das ist ganz normal.
---
[en] **Throwing things away too quickly.** `git restore file.py` and `git reset --hard` delete changes that have not been committed yet, for good. What has been committed, however, can almost always be recovered. So: commit often.
[de] **Zu schnell verwerfen.** `git restore file.py` und `git reset --hard` löschen Änderungen, die noch nicht im Commit sind, und zwar endgültig. Was committet ist, lässt sich dagegen fast immer retten. Also: oft committen.
## turn
[en] A tool that reads git: count the commits of each person and print them, the busiest first, for example `ann 2`.
[de] Ein Werkzeug, das git liest: Zähle die Commits pro Person und gib sie aus, die fleißigste zuerst, zum Beispiel `ann 2`.
```py starter
from collections import Counter

log = """a1f3 ann Fix empty file
b7c2 ben Add help
c9d8 ann Count words"""

```
```py solution needs=Counter(,split
from collections import Counter

log = """a1f3 ann Fix empty file
b7c2 ben Add help
c9d8 ann Count words"""
names = Counter(line.split()[1] for line in log.splitlines())
for name, count in names.most_common():
    print(name, count)
```
## extra | What is a commit? | Was ist ein Commit?
[en] The strange number of a commit, such as `a1f3...`, is a **hash** of its content: files, message, date and the number of its predecessor. If a single letter is different, the number is a completely different one.
[de] Die seltsame Nummer eines Commits, etwa `a1f3...`, ist ein **Hash** seines Inhalts: Dateien, Nachricht, Datum und die Nummer des Vorgängers. Ändert sich ein Buchstabe, kommt eine völlig andere Nummer heraus.
```py run
import hashlib

def number(text):
    return hashlib.sha1(text.encode()).hexdigest()[:7]

first = number("print('hello')")
second = number("print('hallo')" + first)
print(first, second)
```
[en] As each commit contains the number of the one before, nobody can change the past unnoticed.

Handy commands for everyday life: `git diff` before each commit, `git log --oneline --graph` for the big picture, and `git blame file.py` to find out when and why a line was written.
[de] Weil jeder Commit die Nummer des vorigen enthält, kann niemand unbemerkt die Vergangenheit ändern.

Praktische Befehle für jeden Tag: `git diff` vor jedem Commit, `git log --oneline --graph` für den Überblick und `git blame file.py`, um herauszufinden, wann und warum eine Zeile entstand.

# secrets
## why
[en] You would not write your PIN on your bank card. But many people write passwords into their programs and then put them on the internet. Bots search for exactly that, and they often find it within minutes.
[de] Du würdest deine PIN nicht auf die Bankkarte schreiben. Viele schreiben aber Passwörter in ihre Programme und stellen sie dann ins Internet. Bots suchen genau danach, und sie werden oft in wenigen Minuten fündig.
## lines
```py
import os

os.environ["OFFICE_KEY"] = "test-123"
os.environ["OFFICE_LIMIT"] = "20"

key = os.environ.get("OFFICE_KEY")
if not key:
    raise SystemExit("Please set OFFICE_KEY.")
limit = int(os.environ.get("OFFICE_LIMIT", "10"))
print("key found:", key[:4] + "...", "limit:", limit)
```
[en]
- The environment variables are in `os.environ`, a kind of dictionary.
- Only for trying out here. Normally they are set **outside** the program.
- They are always texts.
- Fetch it, without a crash if it is missing.
- Not there or empty?
- Then stop with a sentence that helps.
- For settings that are not secret, a default value makes sense. Convert it to a number.
- Never print the whole key, not even while searching for errors.
[de]
- Die Umgebungsvariablen stecken in `os.environ`, einer Art Dictionary.
- Nur hier zum Ausprobieren. Normalerweise werden sie **außerhalb** des Programms gesetzt.
- Es sind immer Texte.
- Holen, ohne Absturz, falls sie fehlt.
- Nicht da oder leer?
- Dann mit einem Satz anhalten, der weiterhilft.
- Für Einstellungen, die nicht geheim sind, ist ein Standardwert sinnvoll. In eine Zahl umwandeln.
- Gib nie den ganzen Schlüssel aus, auch nicht bei der Fehlersuche.
## mistakes
[en] **A number in the environment.** Only texts are allowed there.
[de] **Eine Zahl in der Umgebung.** Dort sind nur Texte erlaubt.
```py error
import os
os.environ["OFFICE_LIMIT"] = 20
```
---
[en] **The .env file is uploaded after all.** Put it into `.gitignore` **before** the first commit. If git already knows the file, the entry does not help any more, and you also need `git rm --cached .env`.
[de] **Die .env-Datei landet doch im Netz.** Trag sie **vor** dem ersten Commit in `.gitignore` ein. Kennt git die Datei schon, hilft der Eintrag nicht mehr, und du brauchst zusätzlich `git rm --cached .env`.
## turn
[en] Read the setting `CITY`, and use `Ulm` if it is not set. Then read `PORT` as a number, normally 8000, and print both: `Ulm 8000`.
[de] Lies die Einstellung `CITY` und nimm `Ulm`, wenn sie nicht gesetzt ist. Lies dann `PORT` als Zahl, normalerweise 8000, und gib beides aus: `Ulm 8000`.
```py starter
import os

for name in ("CITY", "PORT"):
    os.environ.pop(name, None)

```
```py solution needs=environ.get
import os

for name in ("CITY", "PORT"):
    os.environ.pop(name, None)
city = os.environ.get("CITY", "Ulm")
port = int(os.environ.get("PORT", "8000"))
print(city, port)
```
## extra | How passwords are stored | Wie Passwörter gespeichert werden
[en] A good website does not know your password. It stores only a hash, from which nobody can calculate back. When you log in, it hashes what you typed and compares.
[de] Eine gute Website kennt dein Passwort nicht. Sie speichert nur einen Hash, aus dem niemand zurückrechnen kann. Beim Anmelden hasht sie, was du getippt hast, und vergleicht.
```py run
import hashlib
import hmac

def lock(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)

salt = b"different for everybody"
stored = lock("tea4two", salt)
print(hmac.compare_digest(stored, lock("tea4two", salt)))
print(hmac.compare_digest(stored, lock("tea4too", salt)))
```
[en] The **salt** makes sure that the same password looks different for two people. In real programs it is random (`secrets.token_bytes(16)`). And for random keys, always take the module `secrets`, not `random`.
[de] Das **Salt** sorgt dafür, dass dasselbe Passwort bei zwei Leuten verschieden aussieht. In echten Programmen ist es zufällig (`secrets.token_bytes(16)`). Und für zufällige Schlüssel nimm immer das Modul `secrets`, nicht `random`.

# package
## why
[en] A parcel needs a label: what is inside, who is it from, what else do you need for it? `pyproject.toml` is this label for your project, and every tool in the Python world can read it.
[de] Ein Paket braucht einen Aufkleber: Was ist drin, von wem kommt es, was braucht man noch dazu? `pyproject.toml` ist dieser Aufkleber für dein Projekt, und jedes Werkzeug der Python-Welt kann ihn lesen.
## lines
```py
import tomllib

text = """
[project]
name = "stamp"
version = "0.2.0"
dependencies = ["rich>=13"]
[project.scripts]
stamp = "stamp:main"
"""
data = tomllib.loads(text)
print(data["project"]["name"], data["project"]["dependencies"])
print(data["project"]["scripts"])
```
[en]
- Python can read TOML itself, but not write it.
- As a text here, in the project it is a file of its own.
- A **table**. What comes now belongs to it.
- The name for `pip install`.
- For each new release, a higher number.
- pip installs these along with it.
- A table within the table.
- The command `stamp` calls `main` in `stamp.py`.
- The end of the text.
- TOML becomes a dictionary.
- Texts and lists are already finished values.
- The table within the table is a dictionary within the dictionary.
[de]
- Python kann TOML selbst lesen, aber nicht schreiben.
- Hier als Text, im Projekt ist es eine eigene Datei.
- Eine **Tabelle**. Was jetzt kommt, gehört dazu.
- Der Name für `pip install`.
- Bei jeder neuen Ausgabe eine höhere Nummer.
- Die installiert pip gleich mit.
- Eine Tabelle in der Tabelle.
- Der Befehl `stamp` ruft `main` in `stamp.py` auf.
- Das Ende des Textes.
- Aus TOML wird ein Dictionary.
- Texte und Listen sind schon fertige Werte.
- Aus der Tabelle in der Tabelle wird ein Dictionary im Dictionary.
## mistakes
[en] **Text without quotation marks.** TOML is stricter than it looks.
[de] **Text ohne Anführungszeichen.** TOML ist strenger, als es aussieht.
```py error
import tomllib
tomllib.loads("name = stamp")
```
---
[en] **Installing again after every change.** While developing, use `python -m pip install -e .`. The `e` stands for "editable": the command then always uses your current files.
[de] **Nach jeder Änderung neu installieren.** Nimm beim Entwickeln `python -m pip install -e .`. Das `e` steht für "editable": Der Befehl benutzt dann immer deine aktuellen Dateien.
## turn
[en] Print the name and version of the project in the form `stamp 0.2.0`.
[de] Gib Namen und Version des Projekts in der Form `stamp 0.2.0` aus.
```py starter
import tomllib

text = """
[project]
name = "stamp"
version = "0.2.0"
"""

```
```py solution needs=tomllib.loads
import tomllib

text = """
[project]
name = "stamp"
version = "0.2.0"
"""
project = tomllib.loads(text)["project"]
print(project["name"], project["version"])
```
## extra | One place for all tools | Ein Ort für alle Werkzeuge
[en] Other tools look for their settings in the same file. In PyQuest's own `pyproject.toml` you find, for example, how long a line may be:
[de] Auch andere Werkzeuge suchen ihre Einstellungen in derselben Datei. In der `pyproject.toml` von PyQuest selbst steht zum Beispiel, wie lang eine Zeile sein darf:
```py show
[tool.ruff]
line-length = 110

[tool.pytest.ini_options]
testpaths = ["tests"]
```
[en] For a project of your own that others should use, this order has proved its worth: README, licence, tests, `pyproject.toml`, and a file with the changes of each version. A project without a **licence** may be looked at, but strictly speaking nobody may use it.
[de] Für ein eigenes Projekt, das andere benutzen sollen, hat sich diese Reihenfolge bewährt: README, Lizenz, Tests, `pyproject.toml` und eine Datei mit den Änderungen jeder Version. Ein Projekt ohne **Lizenz** darf man ansehen, aber streng genommen darf es niemand benutzen.
