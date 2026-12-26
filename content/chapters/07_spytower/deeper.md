# arguments
## why
[en] "Meet me at five, at the bridge." Swap time and place, and nobody understands you. With functions the order matters as well, unless you say the names.
[de] "Treffen um fünf, an der Brücke." Vertausche Zeit und Ort, und niemand versteht dich. Auch bei Funktionen zählt die Reihenfolge, es sei denn, du nennst die Namen.
## lines
```py
def meet(place, hour=17, code="blue"):
    return f"{place} at {hour}, code {code}"

print(meet("bridge"))
print(meet("tower", 20))
print(meet("park", code="red"))
```
[en]
- `place` has no default, so it is required. The other two may be left out.
- The body does not care where the values came from.
- Only the place is given. The defaults fill in the rest.
- The second value goes to the second parameter, `hour`.
- `hour` is skipped here. That is only possible with a name.
[de]
- `place` hat keinen Standardwert, ist also Pflicht. Die anderen zwei dürfen fehlen.
- Dem Rumpf ist egal, woher die Werte kamen.
- Nur der Ort ist angegeben. Den Rest füllen die Standardwerte.
- Der zweite Wert geht an den zweiten Parameter, `hour`.
- `hour` wird hier übersprungen. Das geht nur mit einem Namen.
## mistakes
[en] **A name first, then a plain value.** Python cannot count places any more after the first name.
[de] **Erst ein Name, dann ein bloßer Wert.** Nach dem ersten Namen kann Python die Plätze nicht mehr abzählen.
```py error
def meet(place, hour):
    print(place, hour)

meet(place="bridge", 17)
```
---
[en] **The same parameter twice.** The first place already filled `place`.
[de] **Derselbe Parameter zweimal.** Der erste Platz hat `place` schon gefüllt.
```py error
def meet(place, hour):
    print(place, hour)

meet("bridge", place="tower")
```
## turn
[en] Give `shout` a second parameter `times` with the default value 1. The text is repeated that many times, and `!` comes at the end.
[de] Gib `shout` einen zweiten Parameter `times` mit dem Standardwert 1. So oft wird der Text wiederholt, und am Ende kommt ein `!`.
```py starter
def shout(text):
    return text + "!"

print(shout("hey"))
print(shout("go", 3))
```
```py solution needs=times=1
def shout(text, times=1):
    return text * times + "!"

print(shout("hey"))
print(shout("go", 3))
```
## extra | Names required | Namen vorgeschrieben
[en] What does `copy("a.txt", "b.txt", True)` mean? Nobody knows what `True` stands for. A single `*` in the definition forces the caller to write the names of everything behind it.
[de] Was bedeutet `copy("a.txt", "b.txt", True)`? Niemand weiß, wofür `True` steht. Ein einzelner `*` in der Definition zwingt den Aufrufer, bei allem dahinter den Namen zu schreiben.
```py run
def copy(old, new, *, overwrite=False):
    print(old, "->", new, "overwrite:", overwrite)

copy("a.txt", "b.txt", overwrite=True)
```
[en] Now the call explains itself. `copy("a.txt", "b.txt", True)` would be a `TypeError`.
[de] Jetzt erklärt der Aufruf sich selbst. `copy("a.txt", "b.txt", True)` wäre ein `TypeError`.

# return
## why
[en] A spy who shouts the answer out loud is of no use. The answer has to go back to headquarters, so that somebody can work with it. That is the difference between `print` and `return`.
[de] Ein Spion, der die Antwort laut ausruft, nützt nichts. Sie muss zurück in die Zentrale, damit jemand damit arbeiten kann. Das ist der Unterschied zwischen `print` und `return`.
## lines
```py
def find(names, wanted):
    for place, name in enumerate(names):
        if name == wanted:
            return place
    return None

team = ["Kim", "Ada"]
print(find(team, "Ada"), find(team, "Bo"))
```
[en]
- Look for a name in a list.
- Number and name together.
- Found?
- Then hand back the place. The function ends here, even in the middle of the loop.
- Everything was searched and nothing found. `None` says so clearly.
- Two agents.
- `Ada` is at place 1. `Bo` is not in the list.
[de]
- Suche einen Namen in einer Liste.
- Nummer und Name zusammen.
- Gefunden?
- Dann gib den Platz zurück. Hier endet die Funktion, sogar mitten in der Schleife.
- Alles durchsucht und nichts gefunden. `None` sagt das deutlich.
- Zwei Agenten.
- `Ada` ist auf Platz 1. `Bo` steht nicht in der Liste.
## mistakes
[en] **print instead of return.** It looks right on the screen, but you cannot calculate with it.
[de] **print statt return.** Auf dem Bildschirm sieht es richtig aus, aber rechnen kannst du damit nicht.
```py error
def double(n):
    print(n * 2)

print(double(4) + 1)
```
[en] `double` returned nothing, that is `None`, and `None + 1` does not work.
[de] `double` hat nichts zurückgegeben, also `None`, und `None + 1` geht nicht.
---
[en] **Lines after the return.** They are never reached.
[de] **Zeilen nach dem return.** Sie werden nie erreicht.
```py run
def price(euro):
    return euro * 1.19
    print("calculated!")

print(price(100))
```
## turn
[en] Write `first_long(words)`: it returns the first word with more than 4 letters, or `None` if there is none.
[de] Schreib `first_long(words)`: Es gibt das erste Wort mit mehr als 4 Buchstaben zurück, oder `None`, wenn es keins gibt.
```py starter


print(first_long(["map", "agent", "tower"]))
print(first_long(["map", "key"]))
```
```py solution needs=def+first_long,return
def first_long(words):
    for word in words:
        if len(word) > 4:
            return word
    return None

print(first_long(["map", "agent", "tower"]))
print(first_long(["map", "key"]))
```
## extra | Pure functions | Reine Funktionen
[en] A function is called **pure** if it only looks at its parameters and does nothing except return a value. No `print`, no `input`, no changed list.

- The same input always gives the same output.
- You can test it with one line.
- You can use it anywhere without surprises.
[de] Eine Funktion heißt **rein**, wenn sie nur auf ihre Parameter schaut und nichts tut, außer einen Wert zurückzugeben. Kein `print`, kein `input`, keine veränderte Liste.

- Dieselbe Eingabe ergibt immer dieselbe Ausgabe.
- Du kannst sie mit einer Zeile testen.
- Du kannst sie überall ohne Überraschungen benutzen.
```py run
def is_strong(password):
    return len(password) >= 12

print(is_strong("a" * 12), is_strong("short"))
```
[en] A good plan: pure functions do the thinking, and one small `main` does all the printing and asking.
[de] Ein guter Plan: Reine Funktionen denken, und ein kleines `main` erledigt alle Ausgaben und Fragen.

# several
## why
[en] Where is the treasure? You need two numbers for that, one to the right and one upwards. Many answers come in pairs, and Python can hand back both at once.
[de] Wo liegt der Schatz? Dafür brauchst du zwei Zahlen, eine nach rechts und eine nach oben. Viele Antworten kommen paarweise, und Python kann beide auf einmal zurückgeben.
## lines
```py
def split_time(minutes):
    return minutes // 60, minutes % 60

hours, rest = split_time(135)
print(hours, rest)
both = split_time(61)
print(both, both[0])
```
[en]
- One value goes in.
- Two values come out, separated by a comma.
- Two names on the left catch them, in the same order.
- Now they are two normal variables.
- One name catches both together, as a group.
- The group is called a **tuple**. You reach into it like into a list.
[de]
- Ein Wert geht hinein.
- Zwei Werte kommen heraus, getrennt durch ein Komma.
- Links fangen zwei Namen sie auf, in derselben Reihenfolge.
- Jetzt sind es zwei ganz normale Variablen.
- Ein einzelner Name fängt beide zusammen auf, als Gruppe.
- Die Gruppe heißt **Tupel**. Du greifst hinein wie in eine Liste.
## mistakes
[en] **The number of names does not fit.**
[de] **Die Anzahl der Namen passt nicht.**
```py error
def position():
    return 3, 4, 5

x, y = position()
```
[en] "Too many values" means: more values came than there are names on the left. "Not enough values" is the opposite.
[de] "Too many values" heißt: Es kamen mehr Werte, als links Namen stehen. "Not enough values" ist das Gegenteil.
---
[en] **Swapping in two lines.** The first line already destroys the old value.
[de] **In zwei Zeilen tauschen.** Die erste Zeile zerstört schon den alten Wert.
```py run
a = 1
b = 2
a = b
b = a
print(a, b)
```
[en] `a, b = b, a` works, because the right side is completely worked out first.
[de] `a, b = b, a` klappt, weil zuerst die ganze rechte Seite ausgerechnet wird.
## turn
[en] Write `ends(word)`: it returns the first and the last letter. The call is ready.
[de] Schreib `ends(word)`: Es gibt den ersten und den letzten Buchstaben zurück. Der Aufruf steht schon da.
```py starter


first, last = ends("agent")
print(first, last)
```
```py solution needs=def+ends
def ends(word):
    return word[0], word[-1]

first, last = ends("agent")
print(first, last)
```
## extra | Unpacking everywhere | Auspacken überall
[en] Unpacking works with everything that has several parts: lists, texts, and the parts from `split()`. It also works directly in a `for` loop.
[de] Auspacken klappt mit allem, was mehrere Teile hat: mit Listen, Texten und den Teilen von `split()`. Es geht auch direkt in einer `for`-Schleife.
```py run
day, month, _ = "24.12.2026".split(".")
print(month, day)
for name, code in [("Kim", 7), ("Ada", 12)]:
    print(name, code)
```
[en] The underscore `_` is a common name for values that you do not need.
[de] Der Unterstrich `_` ist ein üblicher Name für Werte, die du nicht brauchst.

# hints
## why
[en] A socket and a plug fit together because their shapes tell you so. Type hints do the same for functions: at a glance you see what goes in and what comes out.
[de] Stecker und Steckdose passen zusammen, weil ihre Form es zeigt. Type Hints tun dasselbe für Funktionen: Auf einen Blick siehst du, was hineingeht und was herauskommt.
## lines
```py
def longest(words: list[str]) -> str:
    best: str = ""
    for word in words:
        if len(word) > len(best):
            best = word
    return best

print(longest(["map", "agent"]))
```
[en]
- It takes a list of texts and returns a text.
- Variables can have hints, too. Here it would not be necessary.
- Thanks to the hint, an editor knows that `word` is a text, and suggests methods for it.
- The longest so far?
- Then keep it.
- A `str`, as promised.
- The hints change nothing about how the program runs.
[de]
- Es nimmt eine Liste von Texten und gibt einen Text zurück.
- Auch Variablen dürfen Hinweise haben. Hier wäre es nicht nötig.
- Dank des Hinweises weiß ein Editor, dass `word` ein Text ist, und schlägt passende Methoden vor.
- Das bisher längste?
- Dann behalte es.
- Ein `str`, wie versprochen.
- Die Hinweise ändern nichts daran, wie das Programm läuft.
## mistakes
[en] **Trusting the hints.** Python does not check them. A wrong type simply goes through.
[de] **Sich auf die Hinweise verlassen.** Python prüft sie nicht. Ein falscher Typ geht einfach durch.
```py run
def double(n: int) -> int:
    return n * 2

print(double("ha"))
```
[en] Tools like `mypy` read the hints and warn you **before** you run the program.
[de] Werkzeuge wie `mypy` lesen die Hinweise und warnen dich, **bevor** du das Programm startest.
---
[en] **An equals sign instead of a colon.** `n=int` is a default value, not a hint.
[de] **Ein Gleichheitszeichen statt Doppelpunkt.** `n=int` ist ein Standardwert, kein Hinweis.
```py run
def double(n=int):
    return n

print(double())
```
## turn
[en] Add the type hints: `name` is a text, `age` a whole number, and the function returns a truth value. Then show all hints with `print(may_enter.__annotations__)`.
[de] Ergänze die Type Hints: `name` ist ein Text, `age` eine ganze Zahl, und die Funktion gibt einen Wahrheitswert zurück. Gib danach mit `print(may_enter.__annotations__)` alle Hinweise aus.
```py starter
def may_enter(name, age):
    return name != "" and age >= 12

print(may_enter("Kim", 12))
```
```py solution needs=:+str,:+int,->+bool
def may_enter(name: str, age: int) -> bool:
    return name != "" and age >= 12

print(may_enter("Kim", 12))
print(may_enter.__annotations__)
```
## extra | A value or nothing | Ein Wert oder nichts
[en] Some functions return a value or `None`. You write that with `|`, which again means "or".
[de] Manche Funktionen liefern einen Wert oder `None`. Das schreibst du mit `|`, was wieder "oder" bedeutet.
```py run
def find(names: list[str], wanted: str) -> int | None:
    return names.index(wanted) if wanted in names else None

print(find(["Kim", "Ada"], "Ada"), find([], "Bo"))
```
[en] Now everybody who calls `find` sees: think about the case in which nothing was found. Exactly this forgotten case is one of the most frequent bugs of all.
[de] Jetzt sieht jeder, der `find` aufruft: Denk an den Fall, dass nichts gefunden wurde. Genau dieser vergessene Fall gehört zu den häufigsten Fehlern überhaupt.

# letters
## why
[en] Julius Caesar wrote secret letters by moving every letter three places on in the alphabet. If letters are numbers, that is just an addition.
[de] Julius Caesar schrieb Geheimbriefe, indem er jeden Buchstaben im Alphabet um drei Plätze verschob. Wenn Buchstaben Zahlen sind, ist das bloß eine Addition.
## lines
```py
letter = "y"
place = ord(letter) - ord("a")
moved = (place + 3) % 26
secret = chr(moved + ord("a"))
print(letter, "->", secret)
```
[en]
- The last letter but one.
- `y` has number 121 and `a` 97. The difference is the place in the alphabet, counted from 0.
- 24 + 3 is 27, one more than there are letters. `% 26` starts again at the front.
- Back from the place to the number, and from the number to the letter.
- `y` has become `b`.
[de]
- Der vorletzte Buchstabe.
- `y` hat die Nummer 121 und `a` die 97. Der Unterschied ist der Platz im Alphabet, ab 0 gezählt.
- 24 + 3 ist 27, mehr als es Buchstaben gibt. `% 26` fängt vorn wieder an.
- Vom Platz zurück zur Nummer und von der Nummer zum Buchstaben.
- Aus `y` ist `b` geworden.
## mistakes
[en] **ord with a whole word.** It takes exactly one character.
[de] **ord mit einem ganzen Wort.** Es nimmt genau ein Zeichen.
```py error
print(ord("spy"))
```
---
[en] **The ring is forgotten.** Without `% 26` you leave the alphabet.
[de] **Der Ring ist vergessen.** Ohne `% 26` verlässt du das Alphabet.
```py run
print(chr(ord("y") + 3))
print(chr(ord("Y") + 3))
```
[en] Capital letters have their own numbers, from 65 on. For them you subtract `ord("A")`.
[de] Großbuchstaben haben eigene Nummern, ab 65. Bei ihnen ziehst du `ord("A")` ab.
## turn
[en] Print the letter that comes directly after the given one. After `z` comes `a` again.
[de] Gib den Buchstaben aus, der direkt nach dem eingegebenen kommt. Nach `z` kommt wieder `a`.
```py starter
letter = input()

```
```py solution input=c input=z needs=ord,chr
letter = input()
place = (ord(letter) - ord("a") + 1) % 26
print(chr(place + ord("a")))
```
## extra | How safe is Caesar? | Wie sicher ist Caesar?
[en] Not at all: there are only 25 possible shifts. A computer tries them all before you have blinked.
[de] Gar nicht: Es gibt nur 25 mögliche Verschiebungen. Ein Computer probiert sie alle, bevor du geblinzelt hast.
```py run
secret = "dwwdfn"
for shift in range(1, 6):
    text = ""
    for letter in secret:
        text += chr((ord(letter) - 97 - shift) % 26 + 97)
    print(shift, text)
```
[en] Do you see the message? Modern encryption uses keys with so many possibilities that trying them out would take longer than the universe is old. Never invent your own encryption for real secrets, use a well-tested library.
[de] Siehst du die Botschaft? Moderne Verschlüsselung nutzt Schlüssel mit so vielen Möglichkeiten, dass Durchprobieren länger dauern würde, als das Universum alt ist. Erfinde für echte Geheimnisse nie eine eigene Verschlüsselung, sondern nimm eine gut geprüfte Bibliothek.

# methods
## why
[en] Is this a phone number? Where does the at sign stand in an address? Texts can answer such questions themselves, and you do not need a loop.
[de] Ist das eine Telefonnummer? Wo steht das @ in einer Adresse? Solche Fragen können Texte selbst beantworten, ganz ohne Schleife.
## lines
```py
mail = "kim@tower.org"
at = mail.find("@")
print(mail[:at])
print(mail[at + 1:])
print(mail.endswith(".org"), mail.count("o"))
```
[en]
- An address.
- `find` gives the place of the first match.
- Everything before the `@`.
- Everything behind it. `+ 1` skips the `@` itself.
- A question with yes or no, and a number: `o` appears twice.
[de]
- Eine Adresse.
- `find` liefert den Platz des ersten Treffers.
- Alles vor dem `@`.
- Alles dahinter. `+ 1` überspringt das `@` selbst.
- Eine Ja-Nein-Frage und eine Zahl: `o` kommt zweimal vor.
## mistakes
[en] **find used as a yes-no question.** Not found is -1, and that counts as true. Found at the very start is 0, and that counts as false!
[de] **find als Ja-Nein-Frage.** Nicht gefunden ist -1, und das zählt als wahr. Ganz vorn gefunden ist 0, und das zählt als falsch!
```py run
text = "agent"
if text.find("x"):
    print("x found?!")
if not text.find("a"):
    print("a not found?!")
```
[en] For yes or no use `in`: `if "x" in text:`
[de] Für Ja oder Nein nimm `in`: `if "x" in text:`
---
[en] **isdigit with a sign.** Only digits count, no minus and no point.
[de] **isdigit mit Vorzeichen.** Nur Ziffern zählen, kein Minus und kein Punkt.
```py run
print("42".isdigit(), "-42".isdigit(), "4.2".isdigit())
```
## turn
[en] Read a file name. Print `picture` if it ends with `.png` or `.jpg`, otherwise `other`.
[de] Lies einen Dateinamen ein. Gib `picture` aus, wenn er mit `.png` oder `.jpg` endet, sonst `other`.
```py starter
name = input()

```
```py solution input=map.png input=photo.jpg input=png.txt needs=endswith
name = input()
if name.endswith(".png") or name.endswith(".jpg"):
    print("picture")
else:
    print("other")
```
## extra | Cutting off ends | Enden abschneiden
[en] `strip(".txt")` does not remove the ending `.txt`! It removes all characters `.`, `t` and `x` from both ends. For endings there is `removesuffix`.
[de] `strip(".txt")` entfernt nicht die Endung `.txt`! Es entfernt an beiden Enden alle Zeichen `.`, `t` und `x`. Für Endungen gibt es `removesuffix`.
```py run
print("text.txt".strip(".txt"))
print("text.txt".removesuffix(".txt"))
print("kim@tower.org".partition("@"))
```
[en] `partition` cuts at the first match and always gives three parts: before, the mark itself, and behind. If the mark is missing, the last two are empty. That saves you the calculation with `find`.
[de] `partition` schneidet beim ersten Treffer und liefert immer drei Teile: davor, das Zeichen selbst und dahinter. Fehlt das Zeichen, sind die letzten zwei leer. Das erspart dir das Rechnen mit `find`.
