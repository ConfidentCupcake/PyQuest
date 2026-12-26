# read
## why
[en] You move into an old house. Before you knock down a wall, you want to know what is behind it. So you walk through all rooms, switch on every light once, and draw a plan. Only then you take the hammer.
[de] Du ziehst in ein altes Haus. Bevor du eine Wand einreißt, willst du wissen, was dahinter ist. Also gehst du durch alle Zimmer, machst jedes Licht einmal an und zeichnest einen Plan. Erst dann nimmst du den Hammer.
## lines
```py
def f(a, b=3):
    r = {}
    for w in a.split():
        if len(w) >= b:
            r[w] = r.get(w, 0) + 1
    return max(r, key=r.get)
print(f("we see the sea and the sun"))
```
[en]
- `a` has `.split()` further down, so it is a text. `b` is a number, 3 if nobody says anything.
- An empty dictionary. What goes into it?
- `w` is one **word** of the text.
- Only words with at least `b` letters.
- The well-known way of counting: how often each word appears.
- The key with the highest number: the most frequent word.
- `the`. So a good name would be `most_common_word(text, shortest=3)`.
[de]
- `a` hat weiter unten ein `.split()`, ist also ein Text. `b` ist eine Zahl, 3, wenn niemand etwas sagt.
- Ein leeres Dictionary. Was kommt hinein?
- `w` ist ein **Wort** des Textes.
- Nur Wörter mit mindestens `b` Buchstaben.
- Die bekannte Art zu zählen: wie oft jedes Wort vorkommt.
- Der Schlüssel mit der höchsten Zahl: das häufigste Wort.
- `the`. Ein guter Name wäre also `most_common_word(text, shortest=3)`.
## mistakes
[en] **Believing the names.** Code changes, names stay. Here the name promises something that has not been true for a long time.
[de] **Den Namen glauben.** Code ändert sich, Namen bleiben. Hier verspricht der Name etwas, das schon lange nicht mehr stimmt.
```py run
def get_first_three(names):
    return sorted(names)[:5]

print(get_first_three(["Tom", "Ann", "Mia", "Bob"]))
```
---
[en] **Rewriting at once.** "That is terrible, I will do it anew" is what everybody thinks after five minutes. Often the strange line is there for a reason that you only find out later. Understand first.
[de] **Sofort neu schreiben.** „Das ist ja furchtbar, das mache ich neu“, denkt jeder nach fünf Minuten. Oft hat die seltsame Zeile einen Grund, den du erst später entdeckst. Erst verstehen.
## turn
[en] Find out what `g` does. Then print the result of `g` for `[4, 9, 2]` **without** calling `g`: use a function that is built into Python and that does the same.
[de] Finde heraus, was `g` tut. Gib dann das Ergebnis von `g` für `[4, 9, 2]` aus, **ohne** `g` aufzurufen: mit einer Funktion, die in Python schon eingebaut ist und dasselbe tut.
```py starter
def g(l):
    m = l[0]
    for x in l:
        if x > m:
            m = x
    return m

```
```py solution needs=max(
def g(l):
    m = l[0]
    for x in l:
        if x > m:
            m = x
    return m

print(max([4, 9, 2]))
```
## extra | Tools for detectives | Werkzeug für die Detektivarbeit
[en] - **Search in all files** for a name: who calls this function? In most editors Ctrl+Shift+F.
- **Jump to the definition:** Ctrl+click on a name.
- **The debugger:** stop at a line and look at all values. `breakpoint()` does that without any editor.
- `git blame` shows who changed a line when, and in which commit. Often the reason is in the message.
- `help(function)` in the console shows the docstring.
[de] - **In allen Dateien suchen**: Wer ruft diese Funktion auf? In den meisten Editoren Strg+Umschalt+F.
- **Zur Definition springen:** Strg+Klick auf einen Namen.
- **Der Debugger:** an einer Zeile anhalten und alle Werte ansehen. `breakpoint()` kann das ganz ohne Editor.
- `git blame` zeigt, wer eine Zeile wann geändert hat und in welchem Commit. Oft steht der Grund in der Nachricht.
- `help(funktion)` zeigt in der Konsole den Docstring.

# names
## why
[en] Jars in a kitchen: "sugar", "salt", "flour". Nobody would write "x", "x2" and "white stuff" on them. You would have to taste every time, and one day the cake is salty.
[de] Gläser in der Küche: „Zucker“, „Salz“, „Mehl“. Niemand würde „x“, „x2“ und „weißes Zeug“ darauf schreiben. Du müsstest jedes Mal probieren, und eines Tages ist der Kuchen salzig.
## lines
```py
FREE_FROM = 50
SHIPPING = 4.90
def total(prices):
    goods = sum(prices)
    is_free = goods >= FREE_FROM
    return goods if is_free else goods + SHIPPING
print(total([20, 30]), total([20]))
```
[en]
- The limit has a name and stands at the top. The shop can change it without searching.
- The second magic number.
- A noun is fine here: it says what comes back.
- `goods`, not `s`: the price of the goods **without** shipping.
- A condition with a name reads like a sentence.
- No comment needed.
- `50 24.9`
[de]
- Die Grenze hat einen Namen und steht oben. Der Laden kann sie ändern, ohne zu suchen.
- Die zweite magische Zahl.
- Hier passt ein Hauptwort: Es sagt, was zurückkommt.
- `goods`, nicht `s`: der Preis der Waren **ohne** Versand.
- Eine Bedingung mit Namen liest sich wie ein Satz.
- Kein Kommentar nötig.
- `50 24.9`
## mistakes
[en] **Naming the type instead of the meaning.** `price_list` and `name_dict` tell you nothing about what is in them. And they become wrong when the type changes.
[de] **Den Typ statt der Bedeutung benennen.** `price_list` und `name_dict` verraten nichts über den Inhalt. Und sie werden falsch, sobald sich der Typ ändert.
---
[en] **Covering up Python's own names.** After this, `list` is no longer available.
[de] **Pythons eigene Namen verdecken.** Danach gibt es `list` nicht mehr.
```py error
list = [3, 1, 2]
print(list("abc"))
```
## turn
[en] Give everything a good name: the function `is_leap_year` with the parameter `year`. It should do the same as `s`. Print it for 2024 and for 2100, one per line.
[de] Gib allem gute Namen: der Funktion `is_leap_year` mit dem Parameter `year`. Sie soll dasselbe tun wie `s`. Gib sie für 2024 und für 2100 aus, eins pro Zeile.
```py starter
def s(j):
    return j % 4 == 0 and (j % 100 != 0 or j % 400 == 0)

```
```py solution needs=is_leap_year,year
def is_leap_year(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
print(is_leap_year(2024))
print(is_leap_year(2100))
```
## extra | The style guide PEP 8 | Der Stil-Ratgeber PEP 8
[en] Python has a common style, called **PEP 8**:

- `snake_case` for variables and functions, `CamelCase` for classes, `CAPITALS` for constants
- 4 spaces, lines not much longer than 80 to 100 letters
- two empty lines between functions
- `if ready:` instead of `if ready == True:`

Programs such as `ruff` check this and format your files by themselves. Then nobody has to argue about spaces. PyQuest itself uses it, too.
[de] Python hat einen gemeinsamen Stil, **PEP 8**:

- `snake_case` für Variablen und Funktionen, `CamelCase` für Klassen, `GROSSBUCHSTABEN` für Konstanten
- 4 Leerzeichen, Zeilen nicht viel länger als 80 bis 100 Zeichen
- zwei Leerzeilen zwischen Funktionen
- `if ready:` statt `if ready == True:`

Programme wie `ruff` prüfen das und formatieren deine Dateien von selbst. Dann muss niemand über Leerzeichen streiten. Auch PyQuest benutzt es.

# repeat
## why
[en] Your phone number stands on ten notes in ten flats. You get a new number. Will you find all ten notes? With one address book for everybody, one change would be enough.
[de] Deine Telefonnummer steht auf zehn Zetteln in zehn Wohnungen. Du bekommst eine neue Nummer. Findest du alle zehn Zettel? Mit einem Adressbuch für alle würde eine Änderung reichen.
## lines
```py
LIMITS = [(90, "A"), (75, "B"), (50, "C")]
def grade(points):
    for limit, letter in LIMITS:
        if points >= limit:
            return letter
    return "D"
print([grade(points) for points in (95, 80, 50, 12)])
```
[en]
- What was once a chain of `elif` is now a table. New grades need no new code.
- One function with one parameter.
- From the highest limit to the lowest. The order matters.
- The one condition that used to stand there four times.
- The first hit ends the function.
- If nothing fits.
- `['A', 'B', 'C', 'D']`
[de]
- Was einmal eine Kette aus `elif` war, ist jetzt eine Tabelle. Neue Noten brauchen keinen neuen Code.
- Eine Funktion mit einem Parameter.
- Von der höchsten Grenze zur niedrigsten. Die Reihenfolge ist wichtig.
- Die eine Bedingung, die früher viermal dastand.
- Der erste Treffer beendet die Funktion.
- Wenn nichts passt.
- `['A', 'B', 'C', 'D']`
## mistakes
[en] **The forgotten copy.** Three copies, and one of them was not changed. This is the most frequent bug of all in copied code.
[de] **Die vergessene Kopie.** Drei Kopien, und eine wurde nicht geändert. Das ist der häufigste Bug in kopiertem Code.
```py run
x1, x2, x3 = 3, 5, 8
print(x1 * 1.2, x2 * 1.2, x2 * 1.2)
```
---
[en] **One function for everything.** If a function gets five switches such as `price(count, True, False, True)`, it wants to be several functions. Then the repetition was not a real one.
[de] **Eine Funktion für alles.** Bekommt eine Funktion fünf Schalter wie `price(count, True, False, True)`, will sie mehrere Funktionen sein. Dann war es keine echte Wiederholung.
## turn
[en] Three times almost the same. Write **one** function `box(text)` for it and use it in a loop. The output stays the same.
[de] Dreimal fast dasselbe. Schreib dafür **eine** Funktion `box(text)` und benutze sie in einer Schleife. Die Ausgabe bleibt gleich.
```py starter
# print("+" + "-" * len("tea") + "+")
# print("|" + "tea" + "|")
# print("+" + "-" * len("lemon") + "+")
# print("|" + "lemon" + "|")
words = ["tea", "lemon"]

```
```py solution needs=def,for
words = ["tea", "lemon"]
def box(text):
    print("+" + "-" * len(text) + "+")
    print("|" + text + "|")
for word in words:
    box(word)
```
## extra | Look whether it exists already | Schau, ob es das schon gibt
[en] The best way to avoid repeating is not to write it at all. Python's standard library already has a lot of what is built again and again:

- `collections.Counter` counts, `defaultdict` groups
- `itertools.pairwise` gives neighbours, `batched` gives packets
- `statistics.mean`, `median`
- `textwrap.fill` breaks lines
[de] Am besten vermeidest du Wiederholungen, indem du es gar nicht erst schreibst. Pythons Standardbibliothek kennt vieles schon, was ständig neu gebaut wird:

- `collections.Counter` zählt, `defaultdict` gruppiert
- `itertools.pairwise` gibt Nachbarn, `batched` gibt Päckchen
- `statistics.mean`, `median`
- `textwrap.fill` bricht Zeilen um
```py run
from collections import Counter
from itertools import pairwise

print(Counter("banana").most_common(1))
print([b - a for a, b in pairwise([3, 7, 12])])
```

# split
## why
[en] In a kitchen one person washes, one chops, one cooks. If one person did everything at once, nobody else could help, and if the soup is too salty, nobody knows at which step it happened.
[de] In einer Küche wäscht eine Person ab, eine schneidet, eine kocht. Würde eine alles gleichzeitig tun, könnte niemand helfen, und ist die Suppe versalzen, weiß niemand, bei welchem Schritt es passiert ist.
## lines
```py
def read(text):
    return [row.split(",") for row in text.split("\n") if row]
def only(rows, city):
    return [name for name, home in rows if home == city]
def show(names):
    return ", ".join(sorted(names)) or "nobody"
data = "Tom,Rome\nAnn,Oslo\nBea,Rome\n"
print(show(only(read(data), "Rome")))
print(show(only(read(data), "Paris")))
```
[en]
- Part one: text becomes rows. It knows nothing about cities.
- Empty lines are left out **here**, so the other parts never see them.
- Part two: choosing. It does not care where the rows come from.
- In a test, a small list with two pairs is enough for it.
- Part three: how it looks.
- An empty text counts as `False`, so `or` jumps in.
- The input.
- Three parts one behind the other: `Bea, Tom`
- `nobody`. The special case is dealt with in one place.
[de]
- Teil eins: Aus Text werden Zeilen. Von Städten weiß er nichts.
- Leere Zeilen werden **hier** weggelassen, die anderen Teile sehen sie nie.
- Teil zwei: auswählen. Woher die Zeilen kommen, ist ihm egal.
- Für einen Test reicht ihm eine kleine Liste mit zwei Paaren.
- Teil drei: wie es aussieht.
- Ein leerer Text zählt als `False`, also springt `or` ein.
- Die Eingabe.
- Drei Teile hintereinander: `Bea, Tom`
- `nobody`. Der Sonderfall wird an einer Stelle erledigt.
## mistakes
[en] **Splitting, but sharing global variables.** Then the parts are still tied together, only invisibly. Hand things over as parameters and give them back with `return`.
[de] **Teilen, aber globale Variablen gemeinsam benutzen.** Dann hängen die Teile immer noch zusammen, nur unsichtbar. Übergib Dinge als Parameter und gib sie mit `return` zurück.
```py run
total = 0

def add_all(numbers):
    global total
    for number in numbers:
        total += number

add_all([1, 2])
add_all([1, 2])
print(total)
```
---
[en] **Splitting too small.** A function of one line that is called only once and whose name says no more than the line itself makes you jump around for nothing.
[de] **Zu klein teilen.** Eine Funktion mit einer Zeile, die nur einmal aufgerufen wird und deren Name nicht mehr sagt als die Zeile selbst, lässt dich nur unnötig hin und her springen.
## turn
[en] Rewrite `ticket` without nested `if` blocks, only with early `return` lines and **without** `else`. Then print `ticket(age)` for 3, 10 and 70, one per line.
[de] Schreib `ticket` ohne verschachtelte `if`-Blöcke, nur mit frühen `return`-Zeilen und **ohne** `else`. Gib dann `ticket(age)` für 3, 10 und 70 aus, eins pro Zeile.
```py starter
# def ticket(age):
#     if age >= 6:
#         if age < 65:
#             return 8
#         else:
#             return 5
#     else:
#         return 0

```
```py solution needs=print
def ticket(age):
    if age < 6:
        return 0
    if age < 65:
        return 8
    return 5
for age in (3, 10, 70):
    print(ticket(age))
```
## extra | How long may a function be? | Wie lang darf eine Funktion sein?
[en] There is no fixed number. A good test: does it fit on the screen, and can you say in one sentence what it does? Many teams start asking questions at about 30 lines.

More important than the length is the **depth**. Every step to the right is something you have to keep in mind. With more than three steps it is worth thinking about guard clauses or a function of its own.
[de] Eine feste Zahl gibt es nicht. Ein guter Test: Passt sie auf den Bildschirm, und kannst du in einem Satz sagen, was sie tut? Viele Teams fangen bei etwa 30 Zeilen an nachzufragen.

Wichtiger als die Länge ist die **Tiefe**. Jeder Schritt nach rechts ist etwas, das du im Kopf behalten musst. Bei mehr als drei Schritten lohnt es sich, über Wächterklauseln oder eine eigene Funktion nachzudenken.

# safety
## why
[en] Climbers have a rope. Not because they want to fall, but because with a rope they dare to do more. Tests are the rope: with them you may change even the most important function on a Friday afternoon.
[de] Wer klettert, hat ein Seil. Nicht, um zu fallen, sondern weil man sich mit Seil mehr traut. Tests sind das Seil: Damit darfst du sogar die wichtigste Funktion am Freitagnachmittag ändern.
## lines
```py
def old(n):
    return n - 1 if n % 2 else n // 2
def new(number):
    is_odd = number % 2 == 1
    return number - 1 if is_odd else number // 2
different = [n for n in range(-50, 51) if old(n) != new(n)]
print(different)
assert not different, "the new version does something else"
```
[en]
- The old program. We do not quite know why, but it is used.
- An odd number gets smaller by 1, an even one is halved.
- The tidy version, with names.
- In Python, `%` with a positive number is never negative, so this also holds for -3.
- The same decision.
- Not three examples, but a hundred and one. That costs nothing.
- `[]`: no difference.
- And if there ever is one, the program says so at once.
[de]
- Das alte Programm. Warum es so ist, wissen wir nicht genau, aber es wird benutzt.
- Eine ungerade Zahl wird um 1 kleiner, eine gerade halbiert.
- Die aufgeräumte Fassung, mit Namen.
- In Python ist `%` mit einer positiven Zahl nie negativ, also stimmt das auch für -3.
- Dieselbe Entscheidung.
- Nicht drei Beispiele, sondern hunderteins. Das kostet nichts.
- `[]`: kein Unterschied.
- Und falls es je einen gibt, sagt das Programm es sofort.
## mistakes
[en] **Correcting on the way.** The old program rounds strangely. You make it "right" while tidying up, and somebody's invoices no longer add up. First tidy up, then talk about the bug.
[de] **Nebenbei verbessern.** Das alte Programm rundet seltsam. Du machst es beim Aufräumen „richtig“, und bei jemandem stimmen die Rechnungen nicht mehr. Erst aufräumen, dann über den Bug reden.
```py run
def old(cents):
    return int(cents * 1.19)

def new(cents):
    return round(cents * 1.19)

print([n for n in range(1, 12) if old(n) != new(n)])
```
---
[en] **Only testing the nice cases.** With 5 and 20 both versions agree. The mistake is at the border.
[de] **Nur die netten Fälle testen.** Bei 5 und 20 sind sich beide einig. Der Fehler sitzt an der Grenze.
```py run
old = lambda n: n > 10
new = lambda n: n >= 10
print(old(5) == new(5), old(20) == new(20), old(10) == new(10))
```
## turn
[en] `new` should do the same as `old`, but does not. Find all numbers from 0 to 20 for which they differ and print them as a list.
[de] `new` soll dasselbe tun wie `old`, tut es aber nicht. Finde alle Zahlen von 0 bis 20, bei denen sie sich unterscheiden, und gib sie als Liste aus.
```py starter
def old(n):
    if n < 5 or n > 15:
        return "no"
    return "yes"

def new(n):
    return "yes" if 5 < n <= 15 else "no"

```
```py solution needs=print
def old(n):
    if n < 5 or n > 15:
        return "no"
    return "yes"

def new(n):
    return "yes" if 5 < n <= 15 else "no"

print([n for n in range(21) if old(n) != new(n)])
```
## extra | Let a robot look for differences | Einen Roboter nach Unterschieden suchen lassen
[en] For texts and lists you cannot try all values, but you can roll the dice: a thousand random inputs, and the old and the new version have to agree every time. With a fixed `seed`, a found mistake comes again.

The library `hypothesis` does this very cleverly. It even looks for the **smallest** input that shows the difference.
[de] Bei Texten und Listen kannst du nicht alle Werte ausprobieren, aber würfeln: tausend zufällige Eingaben, und die alte und die neue Fassung müssen jedes Mal übereinstimmen. Mit einem festen `seed` kommt ein gefundener Fehler wieder.

Die Bibliothek `hypothesis` macht das sehr schlau. Sie sucht sogar die **kleinste** Eingabe, die den Unterschied zeigt.
```py run
import random

def old(numbers):
    return sorted(numbers)[::-1]

def new(numbers):
    return sorted(numbers, reverse=True)

dice = random.Random(1)
cases = [[dice.randint(0, 9) for _ in range(dice.randint(0, 6))] for _ in range(1000)]
print(all(old(case) == new(case) for case in cases))
```

# feedback
## why
[en] A friend reads your letter before you send it and says: "Here I did not understand who 'he' is." That is not an insult but a present: you find out in time what is only clear to you.
[de] Jemand liest deinen Brief, bevor du ihn abschickst, und sagt: „Hier habe ich nicht verstanden, wer ‚er‘ ist.“ Das ist keine Beleidigung, sondern ein Geschenk: Du erfährst rechtzeitig, was nur dir klar ist.
## lines
```py
comments = [("must", "crashes with []"), ("taste", "say days")]
comments.append(("praise", "the tests are great"))
ORDER = ["praise", "must", "taste"]
comments.sort(key=lambda c: ORDER.index(c[0]))
for kind, text in comments:
    print(f"[{kind}] {text}")
ready = all(kind != "must" for kind, _ in comments)
print("ready" if ready else "one more round")
```
[en]
- Every comment says how important it is. Then the other person knows what has to be done.
- Something good belongs to every review.
- The order in which one likes to read it.
- Sorted by the place in `ORDER`.
- One comment after the other.
- Short, about the code, with a reason.
- Matters of taste never stop a change.
- Here there is one more thing to do.
[de]
- Jeder Kommentar sagt, wie wichtig er ist. Dann weiß die andere Person, was zu tun ist.
- Zu jedem Review gehört auch etwas Gutes.
- Die Reihenfolge, in der man es gern liest.
- Sortiert nach dem Platz in `ORDER`.
- Ein Kommentar nach dem anderen.
- Kurz, über den Code, mit Begründung.
- Geschmackssachen halten eine Änderung nie auf.
- Hier ist noch eine Sache zu tun.
## mistakes
[en] **"You" instead of "the code".** "You always forget the tests" makes people defend themselves. "With a test for the empty list I would feel safer" makes them write one.
[de] **„Du“ statt „der Code“.** „Du vergisst immer die Tests“ führt zu Verteidigung. „Mit einem Test für die leere Liste wäre mir wohler“ führt zu einem Test.
---
[en] **A thousand changed lines at once.** Nobody reads that properly. To a change of ten lines you get ten comments, to one of a thousand lines "looks good".
[de] **Tausend geänderte Zeilen auf einmal.** Das liest niemand gründlich. Zu zehn Zeilen bekommst du zehn Kommentare, zu tausend Zeilen „sieht gut aus“.
## turn
[en] Write a tiny reviewer: print a line for each parameter in `names` that has only **one** letter, exactly like this: `How about a longer name for x?`
[de] Schreib einen winzigen Reviewer: Gib für jeden Parameter in `names`, der nur **einen** Buchstaben hat, eine Zeile aus, genau so: `How about a longer name for x?`
```py starter
names = ["days", "x", "price", "q"]

```
```py solution needs=if,for+name
names = ["days", "x", "price", "q"]
for name in names:
    if len(name) == 1:
        print(f"How about a longer name for {name}?")
```
## extra | How to take part in an open project | Wie du bei einem offenen Projekt mitmachst
[en] - Choose something you use yourself.
- Look for issues with the label **good first issue**. Improving the documentation is also a real contribution.
- Read `CONTRIBUTING.md`: how do they work?
- **Fork** the project, make a branch, change something small, run the tests, open a **pull request**.
- Be patient. Most people do this in their free time.

And have a look at the **licence**: it says what you may do with the code. No licence means: you may read it, but not use it.
[de] - Such dir etwas aus, das du selbst benutzt.
- Such nach Issues mit dem Etikett **good first issue**. Auch die Anleitung zu verbessern ist ein echter Beitrag.
- Lies `CONTRIBUTING.md`: Wie arbeiten sie dort?
- Mach einen **Fork**, einen Branch, ändere etwas Kleines, lass die Tests laufen und öffne einen **Pull Request**.
- Hab Geduld. Die meisten machen das in ihrer Freizeit.

Und sieh dir die **Lizenz** an: Sie sagt, was du mit dem Code tun darfst. Keine Lizenz heißt: lesen ja, benutzen nein.
