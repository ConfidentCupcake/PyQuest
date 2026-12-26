# comprehensions
## why
[en] A price list with new prices, all first letters without duplicates: again and again you build one container out of another. If the pattern is always the same, it deserves a short form.
[de] Eine Preisliste mit neuen Preisen, alle Anfangsbuchstaben ohne Doppelte: Immer wieder baust du einen Behälter aus einem anderen. Wenn das Muster immer gleich ist, verdient es eine Kurzform.
## lines
```py
prices = {"bolt": 5, "gear": 30, "belt": 45}
doubled = {name: p * 2 for name, p in prices.items()}
cheap = {name: p for name, p in prices.items() if p < 40}
turned = {p: name for name, p in prices.items()}
letters = {name[0] for name in prices}
print(doubled["gear"], sorted(cheap))
print(turned[45], sorted(letters))
```
[en]
- A normal dictionary.
- Curly brackets **with** a colon: a dictionary. All prices doubled.
- An `if` at the end leaves things out.
- Key and value swap places. Now you can ask for the price.
- Curly brackets **without** a colon: a set, so every letter comes only once.
- 30 times 2, and the names of the cheap parts.
- Which part costs 45? And which first letters are there?
[de]
- Ein normales Dictionary.
- Geschweifte Klammern **mit** Doppelpunkt: ein Dictionary. Alle Preise verdoppelt.
- Ein `if` am Ende lässt etwas weg.
- Schlüssel und Wert tauschen den Platz. Jetzt kannst du nach dem Preis fragen.
- Geschweifte Klammern **ohne** Doppelpunkt: ein Set, jeder Buchstabe kommt also nur einmal vor.
- 30 mal 2 und die Namen der billigen Teile.
- Welches Teil kostet 45? Und welche Anfangsbuchstaben gibt es?
## mistakes
[en] **Keys get lost.** If two pairs have the same key, only the last one survives. There is no message about it.
[de] **Schlüssel gehen verloren.** Haben zwei Paare denselben Schlüssel, überlebt nur das letzte. Eine Meldung gibt es nicht.
```py run
words = ["oven", "oil", "belt"]
print({w[0]: w for w in words})
```
---
[en] **Two loops in the wrong order.** The outer loop has to stand first, exactly as in a normal program.
[de] **Zwei Schleifen in falscher Reihenfolge.** Die äußere Schleife muss zuerst stehen, genau wie im normalen Programm.
```py error
rows = [[1, 2], [3, 4]]
print([n for n in row for row in rows])
```
[en] Right: `[n for row in rows for n in row]`.
[de] Richtig: `[n for row in rows for n in row]`.
## turn
[en] Build a dictionary with the length of every word whose length is above 3, and print it.
[de] Bau ein Dictionary mit der Länge jedes Wortes, das länger als 3 ist, und gib es aus.
```py starter
words = ["oil", "motor", "belt"]

```
```py solution needs=for,if
words = ["oil", "motor", "belt"]
print({word: len(word) for word in words if len(word) > 3})
```
## extra | any and all | any und all
[en] Many questions about a whole list need no list as an answer, only a yes or no. `any` asks for at least one, `all` for all of them. Both stop as soon as the answer is certain.
[de] Viele Fragen an eine ganze Liste brauchen keine Liste als Antwort, nur ein Ja oder Nein. `any` fragt nach mindestens einem, `all` nach allen. Beide hören auf, sobald die Antwort feststeht.
```py run
heat = [180, 240, 95]
print(any(h > 200 for h in heat))
print(all(h > 100 for h in heat))
print(sum(h > 100 for h in heat), "ovens above 100")
```
[en] In the last line, `True` counts as 1. So `sum` counts how often the condition is true.
[de] In der letzten Zeile zählt `True` als 1. So zählt `sum`, wie oft die Bedingung wahr ist.

# lambda
## why
[en] "Sort by weight", "find the cheapest": the tool stays the same, only the rule changes. So you hand the tool your rule, and the rule is a function.
[de] "Sortiere nach Gewicht", "finde das Billigste": Das Werkzeug bleibt gleich, nur die Regel ändert sich. Also gibst du dem Werkzeug deine Regel mit, und die Regel ist eine Funktion.
## lines
```py
parts = [("bolt", 5), ("gear", 30), ("cog", 12)]

def weight(part):
    return part[1]

print(sorted(parts, key=weight)[0])
print(sorted(parts, key=lambda part: part[1])[0])
print(sorted(parts, key=lambda part: -part[1])[0])
print(min(parts, key=lambda part: len(part[0])))
```
[en]
- Pairs of name and weight.
- The rule as a normal function.
- It gets one element and says what counts.
- No brackets behind `weight`! `sorted` itself calls it, once per element.
- The same rule as a lambda, without a name.
- A minus turns numbers around: the heaviest first.
- Another rule, another tool: the shortest name.
[de]
- Paare aus Name und Gewicht.
- Die Regel als normale Funktion.
- Sie bekommt ein Element und sagt, was zählt.
- Keine Klammern hinter `weight`! Aufgerufen wird sie von `sorted`, einmal pro Element.
- Dieselbe Regel als Lambda, ohne Namen.
- Ein Minus dreht Zahlen um: das Schwerste zuerst.
- Andere Regel, anderes Werkzeug: der kürzeste Name.
## mistakes
[en] **Calling instead of handing over.** With brackets, Python calls the function at once, without an element.
[de] **Aufrufen statt übergeben.** Mit Klammern ruft Python die Funktion sofort auf, und zwar ohne Element.
```py error
def weight(part):
    return part[1]

print(sorted([("bolt", 5)], key=weight()))
```
---
[en] **Lambdas in a loop.** They do not remember the value, but the variable. At the end, `n` is 2 for all of them.
[de] **Lambdas in einer Schleife.** Sie merken sich nicht den Wert, sondern die Variable. Am Ende ist `n` für alle 2.
```py run
tools = [lambda: n for n in range(3)]
print([tool() for tool in tools])
tools = [lambda n=n: n for n in range(3)]
print([tool() for tool in tools])
```
## turn
[en] Sort the machines by their year, the newest first, and print only the names, one per line.
[de] Sortiere die Maschinen nach ihrem Baujahr, die neueste zuerst, und gib nur die Namen aus, einen pro Zeile.
```py starter
machines = [("press", 1990), ("oven", 2021), ("robot", 2008)]

```
```py solution needs=key
machines = [("press", 1990), ("oven", 2021), ("robot", 2008)]
for name, year in sorted(machines, key=lambda m: m[1], reverse=True):
    print(name)
```
## extra | Sorting by two things | Nach zwei Dingen sortieren
[en] If the rule returns a tuple, the first value counts first, and in case of a tie the second. That is how you sort by points downwards and by name upwards.
[de] Gibt die Regel ein Tupel zurück, zählt erst der erste Wert und bei Gleichstand der zweite. So sortierst du nach Punkten abwärts und nach Namen aufwärts.
```py run
from operator import itemgetter

teams = [("Mia", 40), ("Ben", 95), ("Ann", 40)]
for name, points in sorted(teams, key=lambda t: (-t[1], t[0])):
    print(name, points)
print(sorted(teams, key=itemgetter(0))[0])
```
[en] `itemgetter(0)` is a ready-made function for "take element 0". And sorting is **stable**: whatever is equal keeps its old order.
[de] `itemgetter(0)` ist eine fertige Funktion für "nimm Element 0". Und Sortieren ist **stabil**: Was gleich ist, behält seine alte Reihenfolge.

# iterators
## why
[en] A `for` loop works with lists, texts, files, dictionaries and many other things. How does it know them all? It does not. It only knows one question: "Next, please?"
[de] Eine `for`-Schleife klappt mit Listen, Texten, Dateien, Dictionaries und vielem mehr. Woher kennt sie die alle? Gar nicht. Sie kennt nur eine Frage: "Das Nächste, bitte?"
## lines
```py
belt = ["bolt", "gear"]
hand = iter(belt)
print(next(hand))
print(next(hand))
print(next(hand, "empty"))
for part in belt:
    print(part)
```
[en]
- A list can be asked for its elements as often as you like. It is an **iterable**.
- `iter` gives a hand that points in front of the first element. It is the **iterator**.
- Take one and move on.
- The second one.
- Nothing left. With a replacement there is no `StopIteration`.
- `for` takes a hand of its own, so it starts at the beginning.
- Behind the scenes, it calls `next` until nothing is left.
[de]
- Eine Liste kannst du beliebig oft nach ihren Elementen fragen. Sie ist ein **Iterable**.
- `iter` gibt eine Hand, die vor das erste Element zeigt. Sie ist der **Iterator**.
- Eins nehmen und weiterrücken.
- Das zweite.
- Nichts mehr da. Mit einem Ersatzwert gibt es kein `StopIteration`.
- `for` nimmt eine eigene Hand und beginnt darum von vorn.
- Hinter den Kulissen ruft es `next` auf, bis nichts mehr da ist.
## mistakes
[en] **Using it twice.** `map`, `filter`, `zip` and `reversed` give iterators. The second time they are empty, without any message.
[de] **Zweimal benutzen.** `map`, `filter`, `zip` und `reversed` liefern Iteratoren. Beim zweiten Mal sind sie leer, ganz ohne Meldung.
```py run
lengths = map(len, ["oil", "belt"])
print(sum(lengths))
print(sum(lengths))
```
[en] If you need the values more than once, store them: `list(map(...))`.
[de] Brauchst du die Werte öfter, speichere sie: `list(map(...))`.
---
[en] **Calling next on a list.** A list is an iterable, but not an iterator.
[de] **next auf eine Liste anwenden.** Eine Liste ist ein Iterable, aber kein Iterator.
```py error
print(next(["bolt", "gear"]))
```
## turn
[en] The first line is a heading. Take it off with `next`, and then print the sum of the remaining numbers.
[de] Die erste Zeile ist eine Überschrift. Nimm sie mit `next` weg und gib dann die Summe der übrigen Zahlen aus.
```py starter
lines = iter(["amount", "12", "30"])

```
```py solution needs=next
lines = iter(["amount", "12", "30"])
next(lines)
print(sum([int(line) for line in lines]))
```
## extra | Two hands in one list | Zwei Hände in einer Liste
[en] Each call of `iter(list)` gives a new hand. But if you give the **same** iterator to `zip` twice, both sides take turns pulling at it. That cuts a list into pairs:
[de] Jeder Aufruf von `iter(liste)` gibt eine neue Hand. Gibst du `zip` aber zweimal **denselben** Iterator, ziehen beide Seiten abwechselnd daran. So zerlegst du eine Liste in Paare:
```py run
from itertools import pairwise

hand = iter([1, 2, 3, 4])
print(list(zip(hand, hand)))
print(list(pairwise([1, 2, 3, 4])))
print([b - a for a, b in pairwise([10, 13, 19])])
```
[en] `pairwise` gives neighbours that overlap. With it you can calculate the differences between measured values, for example.
[de] `pairwise` liefert Nachbarn, die sich überlappen. Damit berechnest du zum Beispiel die Unterschiede zwischen Messwerten.

# generators
## why
[en] You want the first three matches out of a file with ten million lines. Should the computer really read them all and put them into a list? A generator only works when somebody asks for more.
[de] Du willst die ersten drei Treffer aus einer Datei mit zehn Millionen Zeilen. Soll der Computer wirklich alle lesen und in eine Liste packen? Ein Generator arbeitet nur, wenn jemand mehr verlangt.
## lines
```py
def halves(n):
    while n > 1:
        yield n
        n = n // 2
    yield "end"

steps = halves(4)
print(next(steps))
print(next(steps))
print(list(steps))
```
[en]
- Because there is a `yield` in it, a call gives a generator and runs nothing yet.
- Checked again after each pause.
- Hand out the value and stop here, with all variables kept.
- Continues here at the next `next`.
- After the loop, one more value.
- No line of the body has run up to now.
- Now it runs up to the first `yield`.
- It goes on behind the `yield`: n becomes 2, and round it goes.
- `list` keeps asking until the function ends.
[de]
- Weil ein `yield` darin steckt, liefert ein Aufruf einen Generator und führt noch nichts aus.
- Wird nach jeder Pause neu geprüft.
- Gib den Wert heraus und bleib hier stehen, alle Variablen bleiben erhalten.
- Hier geht es beim nächsten `next` weiter.
- Nach der Schleife noch ein Wert.
- Bis jetzt ist keine Zeile des Rumpfs gelaufen.
- Jetzt läuft er bis zum ersten `yield`.
- Es geht hinter dem `yield` weiter: n wird 2, und die nächste Runde beginnt.
- `list` fragt so lange, bis die Funktion endet.
## mistakes
[en] **Calling it and wondering why nothing happens.**
[de] **Aufrufen und sich wundern, dass nichts passiert.**
```py run
def work():
    print("working")
    yield 1

work()
print("nothing happened")
for _ in work():
    pass
```
---
[en] **return instead of yield.** Then the function is over after the first element.
[de] **return statt yield.** Dann ist die Funktion nach dem ersten Element zu Ende.
```py run
def big(numbers):
    for n in numbers:
        if n > 10:
            return n

print(big([5, 20, 30]))
```
## turn
[en] Write a generator `evens()` that hands out 0, 2, 4, 6 and so on, without end.
[de] Schreib einen Generator `evens()`, der 0, 2, 4, 6 und so weiter liefert, ohne Ende.
```py starter
from itertools import islice


print(list(islice(evens(), 5)))
```
```py solution needs=yield
from itertools import islice

def evens():
    n = 0
    while True:
        yield n
        n += 2

print(list(islice(evens(), 5)))
```
## extra | How much memory? | Wie viel Speicher?
[en] A list has to hold all of its elements, a generator only its current state. You can measure that:
[de] Eine Liste muss alle ihre Elemente halten, ein Generator nur seinen aktuellen Zustand. Das kann man messen:
```py run
import sys

numbers = [n for n in range(100_000)]
stream = (n for n in range(100_000))
print(sys.getsizeof(numbers) > 500_000)
print(sys.getsizeof(stream) < 1000)
```
[en] With `yield from`, a generator passes on everything from another one. Even recursion works that way:
[de] Mit `yield from` reicht ein Generator alles aus einem anderen weiter. Sogar Rekursion klappt damit:
```py run
def flat(items):
    for item in items:
        if isinstance(item, list):
            yield from flat(item)
        else:
            yield item

print(list(flat([1, [2, [3]], 4])))
```

# pipeline
## why
[en] At a conveyor belt, each station does one thing: wash, check, pack. If one is changed, the others stay as they are. Programs that process many lines can be built in the same way.
[de] An einem Fließband macht jede Station eine Sache: waschen, prüfen, einpacken. Wird eine geändert, bleiben die anderen, wie sie sind. Programme, die viele Zeilen verarbeiten, kannst du genauso bauen.
## lines
```py
def numbers(texts):
    for text in texts:
        if text.isdigit():
            yield int(text)

def above(limit, values):
    for value in values:
        if value > limit:
            yield value

belt = above(10, numbers(["7", "x", "12", "40"]))
print(next(belt))
print(sum(belt))
```
[en]
- First station: texts go in, numbers come out.
- It takes them one by one.
- Whatever is no number falls off the belt.
- The rest is passed on right away.
- Second station. It does not know where its values come from.
- Here it asks the first station for more.
- Is the value large enough?
- Then pass it on.
- The belt is put together, but nothing is running yet.
- Now it runs until the first value is through: 7 and x are dropped, 12 arrives.
- The rest: only the 40.
[de]
- Erste Station: Texte hinein, Zahlen heraus.
- Sie nimmt eins nach dem anderen.
- Was keine Zahl ist, fällt vom Band.
- Der Rest wird sofort weitergereicht.
- Zweite Station. Sie weiß nicht, woher ihre Werte kommen.
- Hier verlangt sie Nachschub von der ersten Station.
- Ist der Wert groß genug?
- Dann weiterreichen.
- Das Band ist zusammengebaut, aber noch läuft nichts.
- Jetzt läuft es, bis der erste Wert durch ist: 7 und x fallen weg, 12 kommt an.
- Der Rest: nur die 40.
## mistakes
[en] **Looking into the belt in between.** `list(...)` for a check uses everything up, and the next station gets nothing.
[de] **Zwischendurch ins Band schauen.** Ein `list(...)` zur Kontrolle verbraucht alles, und die nächste Station bekommt nichts.
```py run
def clean(lines):
    for line in lines:
        yield line.strip()

belt = clean([" oil ", " gas "])
print("check:", list(belt))
print("result:", [line.upper() for line in belt])
```
[en] If you want to look, build a station that prints each value and passes it on.
[de] Willst du zusehen, bau eine Station, die jeden Wert ausgibt und weiterreicht.
## turn
[en] Write the station `without_comments(lines)`: it passes on only lines that do not begin with `#`.
[de] Schreib die Station `without_comments(lines)`: Sie reicht nur Zeilen weiter, die nicht mit `#` beginnen.
```py starter
def number(lines):
    for n, line in enumerate(lines, 1):
        yield f"{n}: {line}"


text = ["oil = 3", "# old", "heat = 90"]
for line in number(without_comments(text)):
    print(line)
```
```py solution needs=yield+line,startswith
def number(lines):
    for n, line in enumerate(lines, 1):
        yield f"{n}: {line}"

def without_comments(lines):
    for line in lines:
        if not line.startswith("#"):
            yield line

text = ["oil = 3", "# old", "heat = 90"]
for line in number(without_comments(text)):
    print(line)
```
## extra | Files are belts, too | Auch Dateien sind Bänder
[en] An open file is an iterator over its lines. So even a file of 50 GB can go through your belt, and there is never more than one line in memory.
[de] Eine offene Datei ist ein Iterator über ihre Zeilen. Darum kann sogar eine Datei mit 50 GB durch dein Band laufen, und im Speicher liegt nie mehr als eine Zeile.
```py run
with open("log.txt", "w", encoding="utf-8") as file:
    file.write("ok\nERROR hot\nok\nERROR stuck\n")

with open("log.txt", encoding="utf-8") as file:
    errors = (line for line in file if line.startswith("ERROR"))
    words = (line.split()[1] for line in errors)
    print(list(words))
```
[en] Careful: the belt has to be emptied while the file is still open. After the `with` block it would be too late.
[de] Vorsicht: Das Band muss leer laufen, solange die Datei offen ist. Nach dem `with`-Block wäre es zu spät.

# collections
## why
[en] You can put in a screw with a coin. But if you do it every day, you get yourself a screwdriver. `collections` is the drawer with the right tools for jobs that keep coming back.
[de] Eine Schraube kannst du mit einer Münze eindrehen. Machst du das jeden Tag, besorgst du dir einen Schraubendreher. `collections` ist die Schublade mit dem passenden Werkzeug für Aufgaben, die immer wiederkommen.
## lines
```py
from collections import Counter, defaultdict, deque

stock = Counter(["bolt", "gear", "bolt"])
stock.update(["gear", "gear"])
print(stock.most_common(1), stock["pump"])
groups = defaultdict(list)
groups["metal"].append("bolt")
print(dict(groups))
queue = deque(["Ann", "Ben"])
queue.append("Cem")
print(queue.popleft(), len(queue))
```
[en]
- Three tools from one drawer.
- Counts the elements of a list at once.
- `update` **adds** to the counts, it does not replace them.
- The most frequent one with its number. Something unknown counts as 0, there is no error.
- For a missing key, `list()` is called and stored.
- The key `metal` did not exist, and still `append` works.
- Turned into a normal dictionary for the output.
- A queue: people come at the back and leave at the front.
- Cem joins at the back.
- Ann is next. Two are left.
[de]
- Drei Werkzeuge aus einer Schublade.
- Zählt die Elemente einer Liste auf einen Schlag.
- `update` **addiert** zu den Zahlen dazu, statt sie zu ersetzen.
- Das Häufigste mit seiner Anzahl. Unbekanntes zählt als 0, es gibt keinen Fehler.
- Fehlt ein Schlüssel, wird `list()` aufgerufen und gespeichert.
- Den Schlüssel `metal` gab es nicht, und trotzdem klappt `append`.
- Für die Ausgabe in ein normales Dictionary verwandelt.
- Eine Warteschlange: hinten anstellen, vorn gehen.
- Cem stellt sich hinten an.
- Ann ist dran. Zwei bleiben.
## mistakes
[en] **Looking changes a defaultdict.** Even reading creates the entry.
[de] **Nachsehen verändert ein defaultdict.** Schon das Lesen legt den Eintrag an.
```py run
from collections import defaultdict
seen = defaultdict(int)
if seen["ghost"] > 0:
    print("never")
print(dict(seen))
```
[en] Ask with `"ghost" in seen` or `seen.get("ghost", 0)` instead.
[de] Frag lieber mit `"ghost" in seen` oder `seen.get("ghost", 0)`.
---
[en] **Giving defaultdict a value.** It wants a function that makes the value.
[de] **defaultdict einen Wert geben.** Es will eine Funktion, die den Wert herstellt.
```py error
from collections import defaultdict
seen = defaultdict(0)
```
## turn
[en] Which letter is the most frequent one in the word? Print the letter and how often it appears, for example `a 3`.
[de] Welcher Buchstabe ist im Wort am häufigsten? Gib ihn und seine Anzahl aus, zum Beispiel `a 3`.
```py starter
from collections import Counter

word = input()

```
```py solution input=banana input=coffeebee
from collections import Counter

word = input()
letter, count = Counter(word).most_common(1)[0]
print(letter, count)
```
## extra | More from itertools | Mehr aus itertools
[en] `itertools` can also give you all combinations. That saves you loops within loops:
[de] `itertools` liefert dir auch alle Kombinationen. Das spart Schleifen in Schleifen:
```py run
from itertools import combinations, count, groupby, product

print(list(combinations("ABC", 2)))
print(len(list(product("0123456789", repeat=3))))
print([(letter, len(list(g))) for letter, g in groupby("aaabcc")])
for number, part in zip(count(100, 5), ["bolt", "gear"]):
    print(number, part)
```
[en] `product` with three digits gives every code of a bicycle lock: 1000. And `groupby` only puts **neighbours** together, so usually you sort first.
[de] `product` mit drei Ziffern liefert jeden Code eines Fahrradschlosses: 1000. Und `groupby` fasst nur **Nachbarn** zusammen, darum sortiert man meistens vorher.

# regex
## why
[en] Find all times, all phone numbers, all order numbers in a long text. They are all different, but all have the same **shape**. You describe this shape, and Python finds everything that has it.
[de] Finde alle Uhrzeiten, alle Telefonnummern, alle Bestellnummern in einem langen Text. Alle sind verschieden, aber alle haben dieselbe **Form**. Du beschreibst diese Form, und Python findet alles, was sie hat.
## lines
```py
import re

text = "Order A-17, order B-204, order 9"
print(re.findall(r"[A-Z]-\d+", text))
print(re.findall(r"([A-Z])-(\d+)", text))
match = re.search(r"([A-Z])-(\d{3})", text)
print(match.group(0), match.group(2), match.start())
print(re.sub(r"\d+", "?", text))
```
[en]
- The module for regular expressions.
- Two real order numbers, and one that does not fit.
- A capital letter, a minus, at least one digit.
- With groups in it, `findall` gives the groups as tuples.
- `{3}` means: exactly three times. So the first order does not fit.
- Group 0 is the whole match, 2 is the second bracket. It begins at place 18.
- `sub` replaces every match.
[de]
- Das Modul für reguläre Ausdrücke.
- Zwei echte Bestellnummern und eine, die nicht passt.
- Ein Großbuchstabe, ein Minus, mindestens eine Ziffer.
- Enthält das Muster Gruppen, liefert `findall` die Gruppen als Tupel.
- `{3}` heißt: genau dreimal. Die erste Bestellung passt darum nicht.
- Gruppe 0 ist der ganze Treffer, 2 ist die zweite Klammer. Er beginnt an Stelle 18.
- `sub` ersetzt jeden Treffer.
## mistakes
[en] **Greedy.** `.*` takes as much as possible, up to the **last** quotation mark. With `.*?` it takes as little as possible.
[de] **Gierig.** `.*` nimmt so viel wie möglich, bis zum **letzten** Anführungszeichen. Mit `.*?` nimmt es so wenig wie möglich.
```py run
import re
text = '"oil" and "gas"'
print(re.findall(r'".*"', text))
print(re.findall(r'".*?"', text))
```
---
[en] **Forgetting that nothing may be found.** Then `search` gives `None`.
[de] **Vergessen, dass nichts gefunden werden kann.** Dann liefert `search` `None`.
```py error
import re
print(re.search(r"\d+", "no numbers").group())
```
## turn
[en] Find all times such as `08:15` in the text and print them as a list.
[de] Finde alle Uhrzeiten wie `08:15` im Text und gib sie als Liste aus.
```py starter
import re

text = "Shift 1: 08:15 to 16:45, break at 12:00, room 7"

```
```py solution needs=re.findall
import re

text = "Shift 1: 08:15 to 16:45, break at 12:00, room 7"
print(re.findall(r"\d\d:\d\d", text))
```
## extra | Is the whole text right? | Stimmt der ganze Text?
[en] `search` is content with a match anywhere. For checking input, use `fullmatch`: the pattern must cover the whole text.
[de] `search` ist mit einem Treffer irgendwo zufrieden. Um Eingaben zu prüfen, nimm `fullmatch`: Das Muster muss den ganzen Text abdecken.
```py run
import re

pattern = r"[A-Z]{1,3}-\d{1,4}"
for plate in ["KA-123", "my KA-123!", "KA123"]:
    print(plate, bool(re.fullmatch(pattern, plate)))
```
[en] A tip: build patterns piece by piece and test them with real examples, also with ones that must **not** fit. Nobody writes a long pattern correctly in one go.
[de] Ein Tipp: Bau Muster Stück für Stück und teste sie mit echten Beispielen, auch mit solchen, die **nicht** passen dürfen. Niemand schreibt ein langes Muster auf Anhieb richtig.
