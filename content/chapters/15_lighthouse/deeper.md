# colors
## why
[en] A red light means "danger" at sea, a green one "free". Nobody has to read anything. Colours in an editor work the same way: you notice a forgotten quotation mark before you have read a single word.
[de] Ein rotes Licht heißt auf See "Gefahr", ein grünes "frei". Niemand muss etwas lesen. Farben in einem Editor wirken genauso: Du bemerkst ein vergessenes Anführungszeichen, bevor du ein Wort gelesen hast.
## lines
```py
DAY = {"keyword": "blue", "plain": "black"}
NIGHT = {"keyword": "pink", "plain": "white"}

def paint(tokens, theme):
    result = []
    for text, kind in tokens:
        color = theme.get(kind, theme["plain"])
        result.append((text, color))
    return result

tokens = [("if", "keyword"), ("x", "name")]
print(paint(tokens, DAY))
print(paint(tokens, NIGHT))
```
[en]
- A theme is a table: from the kind to the colour.
- A second theme with the same keys.
- The function knows no colours itself, it gets them handed in.
- Pairs of text and colour are collected here.
- The kinds come from the lexer.
- Look up the kind. `name` is not in the table, so it gets the normal colour.
- Text and colour together make one pair.
- Whoever draws it needs only the pairs.
- What the lexer has found.
- By day.
- And at night: the same tokens, only another table.
[de]
- Ein Farbschema ist eine Tabelle: von der Art zur Farbe.
- Ein zweites Schema mit denselben Schlüsseln.
- Die Funktion kennt selbst keine Farben, sie bekommt sie übergeben.
- Hier werden Paare aus Text und Farbe gesammelt.
- Die Arten kommen vom Lexer.
- Die Art nachschlagen. `name` steht nicht in der Tabelle, bekommt also die normale Farbe.
- Text und Farbe ergeben zusammen ein Paar.
- Wer zeichnet, braucht nur die Paare.
- Was der Lexer gefunden hat.
- Am Tag.
- Und in der Nacht: dieselben Tokens, nur eine andere Tabelle.
## mistakes
[en] **Colours in the lexer.** `if word == "if": color = "pink"` works for one theme. For the second you have to search the whole program. Keep **what it is** and **what it looks like** apart. The same idea separates HTML and CSS on websites.
[de] **Farben im Lexer.** `if word == "if": color = "pink"` klappt für ein Schema. Beim zweiten musst du das ganze Programm durchsuchen. Trenne, **was es ist** und **wie es aussieht**. Dieselbe Idee trennt HTML und CSS auf Websites.
---
[en] **A kind without a colour.** With square brackets, a new kind crashes the editor.
[de] **Eine Art ohne Farbe.** Mit eckigen Klammern bringt eine neue Art den Editor zum Absturz.
```py error
theme = {"plain": "white"}
print(theme["comment"])
```
## turn
[en] Print each word with its colour, for example `if pink`. Unknown kinds become `white`.
[de] Gib jedes Wort mit seiner Farbe aus, zum Beispiel `if pink`. Unbekannte Arten werden `white`.
```py starter
theme = {"keyword": "pink", "number": "orange"}
tokens = [("if", "keyword"), ("x", "name"), ("7", "number")]

```
```py solution needs=get
theme = {"keyword": "pink", "number": "orange"}
tokens = [("if", "keyword"), ("x", "name"), ("7", "number")]
for text, kind in tokens:
    print(text, theme.get(kind, "white"))
```
## extra | Colours in the terminal | Farben im Terminal
[en] A terminal can show colours, too. You send it special characters, the **ANSI codes**. They begin with the character number 27 (Escape), and `0` switches back to normal.
[de] Auch ein Terminal kann Farben. Du schickst ihm besondere Zeichen, die **ANSI-Codes**. Sie beginnen mit dem Zeichen Nummer 27 (Escape), und `0` schaltet zurück auf normal.
```py run
def red(text):
    return f"\x1b[31m{text}\x1b[0m"

print(repr(red("danger")))
print(len("danger"), len(red("danger")))
```
[en] Try `print(red("danger"))` in your own terminal. And watch out when aligning columns: the invisible characters count for `len`.
[de] Probier `print(red("danger"))` in deinem eigenen Terminal aus. Und Vorsicht beim Ausrichten von Spalten: Die unsichtbaren Zeichen zählen bei `len` mit.

# tokenize
## why
[en] You could write a lexer for Python yourself. But do you know all the ways to write a number: `1_000`, `0xFF`, `1e-3`, `2j`? Python has already done this work, and you may use it.
[de] Du könntest selbst einen Lexer für Python schreiben. Aber kennst du alle Schreibweisen für Zahlen: `1_000`, `0xFF`, `1e-3`, `2j`? Python hat diese Arbeit schon erledigt, und du darfst sie benutzen.
## lines
```py
import io
import tokenize

code = "tax = 0.19  # rate"
reader = io.StringIO(code).readline
for token in tokenize.generate_tokens(reader):
    if token.type == tokenize.NUMBER:
        print("number", token.string)
    elif token.type == tokenize.COMMENT:
        print("comment at", token.start[1])
```
[en]
- For a text that behaves like a file.
- The real lexer of Python, as a module.
- The program to be cut up. It is only read, never run.
- Without brackets: we hand over the function that fetches the next line.
- A generator: one token after the other.
- The types are numbers with a name, such as `tokenize.NUMBER`.
- `string` is the text of the token.
- Comments are tokens here as well. The parser does not see them.
- `start` is (row, column), so `[1]` is the column.
[de]
- Für einen Text, der sich wie eine Datei verhält.
- Der echte Lexer von Python, als Modul.
- Das Programm, das zerlegt wird. Es wird nur gelesen, nie ausgeführt.
- Ohne Klammern: Wir übergeben die Funktion, die die nächste Zeile holt.
- Ein Generator: ein Token nach dem anderen.
- Die Typen sind Zahlen mit Namen, etwa `tokenize.NUMBER`.
- `string` ist der Text des Tokens.
- Auch Kommentare sind hier Tokens. Der Parser bekommt sie nicht zu sehen.
- `start` ist (Zeile, Spalte), also ist `[1]` die Spalte.
## mistakes
[en] **Handing over the text itself.** `generate_tokens` wants a function that gives lines.
[de] **Den Text selbst übergeben.** `generate_tokens` will eine Funktion, die Zeilen liefert.
```py error
import tokenize
print(list(tokenize.generate_tokens("x = 1")))
```
---
[en] **Mixing up rows and list places.** Rows count from 1. The row 1 is `lines[0]`.
[de] **Zeilen und Listenplätze verwechseln.** Zeilen zählen ab 1. Zeile 1 ist `lines[0]`.
```py run
lines = ["a = 1", "b = 2"]
row, column = 2, 4
print(lines[row - 1][column:])
```
## turn
[en] Count the names in the code (type `tokenize.NAME`) and print the number.
[de] Zähle die Namen im Code (Typ `tokenize.NAME`) und gib die Anzahl aus.
```py starter
import io
import tokenize

code = "total = price * count + 1"
count = 0

print(count)
```
```py solution needs=tokenize.NAME
import io
import tokenize

code = "total = price * count + 1"
count = 0
for token in tokenize.generate_tokens(io.StringIO(code).readline):
    if token.type == tokenize.NAME:
        count += 1
print(count)
```
## extra | Invisible tokens | Unsichtbare Tokens
[en] Python has no curly brackets for blocks. How does the parser know where one ends? The lexer counts the spaces at the beginning of each line and hands out invisible tokens: `INDENT` and `DEDENT`.
[de] Python hat keine geschweiften Klammern für Blöcke. Woher weiß der Parser, wo einer endet? Der Lexer zählt die Leerzeichen am Zeilenanfang und liefert unsichtbare Tokens: `INDENT` und `DEDENT`.
```py run
import io
import tokenize

code = "if x:\n    y\nz\n"
names = []
for token in tokenize.generate_tokens(io.StringIO(code).readline):
    names.append(tokenize.tok_name[token.type])
print(" ".join(names))
```
[en] Now you also know where the `IndentationError` comes from: from the lexer, long before your program runs.
[de] Jetzt weißt du auch, woher der `IndentationError` kommt: vom Lexer, lange bevor dein Programm läuft.

# names
## why
[en] `if` belongs to the language, `print` was brought along by Python, `boat` is your invention. If your editor colours them differently, you notice a typing mistake such as `pritn` at once: it stays white.
[de] `if` gehört zur Sprache, `print` hat Python mitgebracht, `boat` ist deine Erfindung. Färbt dein Editor sie verschieden, fällt dir ein Tippfehler wie `pritn` sofort auf: Er bleibt weiß.
## lines
```py
import builtins
import keyword

def kind_of(name, before=""):
    if keyword.iskeyword(name):
        return "keyword"
    if before in ("def", "class"):
        return "definition"
    if hasattr(builtins, name):
        return "builtin"
    return "name"

print(kind_of("def"), kind_of("boat", "def"))
print(kind_of("print"), kind_of("boat"))
```
[en]
- All names that Python brings along live in this module.
- And this one knows the words of the language.
- `before` is the token in front of it.
- Keywords first: nothing may be called like them.
- They always win.
- Directly after `def` or `class`
- a new name is being introduced.
- Is there something with this name in `builtins`?
- Then it is `print`, `len` and so on.
- Everything else is yours.
- The same word `boat` is a definition here
- and an ordinary name there.
[de]
- In diesem Modul wohnen alle Namen, die Python mitbringt.
- Und dieses kennt die Wörter der Sprache.
- `before` ist das Token davor.
- Schlüsselwörter zuerst: So darf nichts anderes heißen.
- Sie gewinnen immer.
- Direkt nach `def` oder `class`
- wird ein neuer Name eingeführt.
- Gibt es in `builtins` etwas mit diesem Namen?
- Dann ist es `print`, `len` und so weiter.
- Alles andere gehört dir.
- Dasselbe Wort `boat` ist hier eine Definition
- und dort ein gewöhnlicher Name.
## mistakes
[en] **match is not always a keyword.** Since old programs already used `match` and `type` as names, they are only keywords in certain places. These are called **soft keywords**.
[de] **match ist nicht immer ein Schlüsselwort.** Weil alte Programme `match` und `type` schon als Namen benutzten, sind sie nur an bestimmten Stellen Schlüsselwörter. Sie heißen **weiche Schlüsselwörter**.
```py run
import keyword
match = 3
print(match, keyword.iskeyword("match"))
print(keyword.issoftkeyword("match"))
```
## turn
[en] Print for each name `keyword`, `builtin` or `name`.
[de] Gib für jeden Namen `keyword`, `builtin` oder `name` aus.
```py starter
import builtins
import keyword

for name in ["while", "len", "boat"]:

```
```py solution needs=iskeyword,hasattr
import builtins
import keyword

for name in ["while", "len", "boat"]:
    if keyword.iskeyword(name):
        print("keyword")
    elif hasattr(builtins, name):
        print("builtin")
    else:
        print("name")
```
## extra | How many are there? | Wie viele gibt es?
[en] Python gets by with surprisingly few words. Almost everything else is a function, a class or a module.
[de] Python kommt mit erstaunlich wenigen Wörtern aus. Fast alles andere ist eine Funktion, eine Klasse oder ein Modul.
```py run
import builtins
import keyword

print(len(keyword.kwlist))
print(keyword.kwlist[:6])
errors = [n for n in dir(builtins) if n.endswith("Error")]
print(len(errors) > 40, errors[:2])
```
[en] For better colours, an editor has to understand the program: is `boat` a variable, a parameter or a module? A **language server** does that. It parses your code in the background and tells the editor about it.
[de] Für bessere Farben muss ein Editor das Programm verstehen: Ist `boat` eine Variable, ein Parameter oder ein Modul? Das erledigt ein **Language Server**. Er parst deinen Code im Hintergrund und berichtet dem Editor.

# unfinished
## why
[en] A lighthouse shines in fog, too. An editor has to cope with code that is broken nearly all the time, because you are in the middle of typing it. Whoever only colours finished programs colours almost never.
[de] Ein Leuchtturm leuchtet auch bei Nebel. Ein Editor muss mit Code zurechtkommen, der fast immer kaputt ist, weil du ihn gerade erst tippst. Wer nur fertige Programme färbt, färbt fast nie.
## lines
```py
import io
import tokenize

def safe_tokens(code):
    reader = io.StringIO(code).readline
    try:
        for token in tokenize.generate_tokens(reader):
            yield token.string
    except (tokenize.TokenError, SyntaxError):
        yield "<broken>"

print(list(safe_tokens("a + 1"))[:3])
print(list(safe_tokens("f(1, 2")))
```
[en]
- For the text as a file.
- The lexer of Python.
- A generator of our own around the one of Python.
- The function that gives lines.
- From here on, the lexer may complain.
- Pass on each token at once.
- So everything before the broken place is already safe.
- Two kinds of errors can come, both are caught.
- We say that something is missing, and do not crash.
- A finished line.
- A bracket is open: the tokens before are there, then comes the mark.
[de]
- Für den Text als Datei.
- Der Lexer von Python.
- Ein eigener Generator um den von Python herum.
- Die Funktion, die Zeilen liefert.
- Ab hier darf sich der Lexer beschweren.
- Jedes Token sofort weiterreichen.
- So ist alles vor der kaputten Stelle schon in Sicherheit.
- Zwei Arten von Fehlern können kommen, beide werden gefangen.
- Wir melden, dass etwas fehlt, und stürzen nicht ab.
- Eine fertige Zeile.
- Eine Klammer ist offen: Die Tokens davor sind da, dann kommt die Markierung.
## mistakes
[en] **list() inside try.** Then the error comes before anything is stored, and all tokens are lost.
[de] **list() im try.** Dann kommt der Fehler, bevor etwas gespeichert ist, und alle Tokens sind verloren.
```py run
import io
import tokenize

found = []
try:
    found = list(tokenize.generate_tokens(io.StringIO("f(1").readline))
except (tokenize.TokenError, SyntaxError):
    pass
print(len(found))
```
[en] Collect them one by one in a loop, or with `yield`.
[de] Sammle sie einzeln in einer Schleife oder mit `yield`.
## turn
[en] `numbers()` raises an error in the middle. Collect in `found` everything that came before it.
[de] `numbers()` löst mittendrin einen Fehler aus. Sammle in `found` alles, was davor kam.
```py starter
def numbers():
    yield 1
    yield 2
    raise ValueError("fog")

found = []

print(found)
```
```py solution needs=except+ValueError
def numbers():
    yield 1
    yield 2
    raise ValueError("fog")

found = []
try:
    for n in numbers():
        found.append(n)
except ValueError:
    pass
print(found)
```
## extra | Only what has changed | Nur was sich geändert hat
[en] With each key you press, the whole file could be coloured anew. For 10,000 lines that would be noticeable. So editors remember the result of each line and only do the changed ones again.
[de] Bei jeder Taste könnte man die ganze Datei neu färben. Bei 10.000 Zeilen würde man das merken. Darum merken sich Editoren das Ergebnis jeder Zeile und färben nur die geänderten neu.
```py run
work = []
cache = {}

def color(line):
    if line not in cache:
        work.append(line)
        cache[line] = line.upper()
    return cache[line]

before = ["x = 1", "y = 2", "z = 3"]
after = ["x = 1", "y = 22", "z = 3"]
for line in before + after:
    color(line)
print(len(work), "of", len(before + after), "lines coloured")
```
[en] Such a memory is called a **cache**. At the racetrack you will get to know the ready-made tool for it.
[de] So ein Gedächtnis heißt **Cache**. Auf der Rennstrecke lernst du das fertige Werkzeug dafür kennen.

# lines
## why
[en] A long banner is hung over three windows: every window shows only its own piece. A token over several lines is such a banner, and each line of the editor is a window.
[de] Ein langes Banner hängt über drei Fenster: Jedes Fenster zeigt nur sein eigenes Stück. Ein Token über mehrere Zeilen ist so ein Banner, und jede Zeile des Editors ist ein Fenster.
## lines
```py
def pieces(lines, start, end):
    result = []
    for row in range(start[0], end[0] + 1):
        line = lines[row - 1]
        first = start[1] if row == start[0] else 0
        last = end[1] if row == end[0] else len(line)
        result.append((row, line[first:last]))
    return result

print(pieces(["ab(", "cd", ")ef"], (1, 2), (3, 1)))
print(pieces(["x = 42"], (1, 4), (1, 6)))
```
[en]
- `start` and `end` are pairs of row and column.
- One piece per row is collected.
- All rows concerned. `+ 1`, because `range` leaves out the end.
- Rows count from 1, the list from 0.
- Only in the first row does the piece begin in the middle.
- Only in the last row does it end in the middle.
- Row and piece belong together.
- All windows are done.
- Three rows: end of the first, the whole second, beginning of the third.
- Everything in one row: then both conditions are true at the same time.
[de]
- `start` und `end` sind Paare aus Zeile und Spalte.
- Pro Zeile wird ein Stück gesammelt.
- Alle betroffenen Zeilen. `+ 1`, weil `range` das Ende auslässt.
- Zeilen zählen ab 1, die Liste ab 0.
- Nur in der ersten Zeile beginnt das Stück mittendrin.
- Nur in der letzten Zeile endet es mittendrin.
- Zeile und Stück gehören zusammen.
- Alle Fenster sind fertig.
- Drei Zeilen: das Ende der ersten, die ganze zweite, der Anfang der dritten.
- Alles in einer Zeile: Dann sind beide Bedingungen zugleich wahr.
## mistakes
[en] **Only thinking of long tokens.** If you treat the first and the last row in separate branches (`if ... elif`), the most common case goes wrong: start and end in the same row.
[de] **Nur an lange Tokens denken.** Behandelst du erste und letzte Zeile in getrennten Zweigen (`if ... elif`), geht der häufigste Fall schief: Anfang und Ende in derselben Zeile.
```py run
line, first, last = "x = 42 + y", 4, 6
row = start = end = 1
if row == start:
    print("wrong:", line[first:])
print("right:", line[first:last])
```
## turn
[en] Write `rows(text)`: a list of pairs with the row number from 1 and the length of the line.
[de] Schreib `rows(text)`: eine Liste von Paaren aus der Zeilennummer ab 1 und der Länge der Zeile.
```py starter
def rows(text):


print(rows("ab\ncde\n\nf"))
```
```py solution needs=split
def rows(text):
    return [(row, len(line)) for row, line in enumerate(text.split("\n"), 1)]

print(rows("ab\ncde\n\nf"))
```
## extra | split or splitlines? | split oder splitlines?
[en] Both cut a text into lines, but not in the same way. If the cursor stands in an empty last line, an editor needs that line.
[de] Beide zerlegen einen Text in Zeilen, aber nicht gleich. Steht der Cursor in einer leeren letzten Zeile, braucht ein Editor diese Zeile.
```py run
text = "a\nb\n"
print(text.split("\n"))
print(text.splitlines())
print("one\r\ntwo".split("\n"), "one\r\ntwo".splitlines())
```
[en] The `\r` comes from Windows, where a line ends with two characters. If you open a file with `open`, Python has already turned them into a single `\n`.
[de] Das `\r` kommt von Windows, wo eine Zeile mit zwei Zeichen endet. Öffnest du eine Datei mit `open`, hat Python daraus schon ein einzelnes `\n` gemacht.
