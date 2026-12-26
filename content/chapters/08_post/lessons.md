# dicts | Dictionaries | Dictionaries
[en]
A **dictionary** stores pairs of **key** and **value**. You look things up by key, not by position.
[de]
Ein **Dictionary** speichert Paare aus **Schlüssel** und **Wert**. Du findest Dinge über den Schlüssel, nicht über die Position.
```py predict
ages = {"Ann": 12, "Ben": 15}
ages["Cem"] = 9
ages["Ann"] += 1
print(ages["Ann"], len(ages))
```
---
[en]
A missing key gives a `KeyError`. Ask with `in` first, or use `get()`, which returns a default instead.
[de]
Fehlt ein Schlüssel, gibt es einen `KeyError`. Frag vorher mit `in` oder nimm `get()`, das dann einen Standardwert liefert.
```py predict
ages = {"Ann": 12}
print("Ben" in ages, ages.get("Ben"), ages.get("Ben", 0))
```
[en]
`del ages["Ann"]` removes a pair. `ages.pop("Ann")` removes it and gives you the value.
[de]
`del ages["Ann"]` entfernt ein Paar. `ages.pop("Ann")` entfernt es und gibt dir den Wert.

# loop | Going through a dictionary | Ein Dictionary durchgehen
[en]
`items()` gives you key and value together. A plain loop gives you only the keys.
[de]
`items()` liefert Schlüssel und Wert zusammen. Eine einfache Schleife liefert nur die Schlüssel.
```py run
stamps = {"red": 3, "blue": 5}
for color, count in stamps.items():
    print(color, count)
print(sum(stamps.values()))
```
---
[en]
A classic: counting. `get(word, 0)` starts at 0 when a word is new.
[de]
Ein Klassiker: Zählen. `get(word, 0)` beginnt bei 0, wenn ein Wort neu ist.
```py predict
counts = {}
for word in ["hi", "ho", "hi"]:
    counts[word] = counts.get(word, 0) + 1
print(counts)
```

# tuples | Tuples | Tupel
[en]
A **tuple** is a fixed group of values, written with commas, usually in round brackets. It cannot be changed.
[de]
Ein **Tupel** ist eine feste Gruppe von Werten, mit Kommas geschrieben, meist in runden Klammern. Es kann nicht verändert werden.
```py predict
point = (3, 4)
x, y = point
print(point[0] + y)
```
---
[en]
Because tuples never change, they can be keys in a dictionary. Lists cannot: if a key changed, Python would never find its value again.
[de]
Weil sich Tupel nie ändern, können sie Schlüssel im Dictionary sein. Listen nicht: Würde sich ein Schlüssel ändern, fände Python den Wert nie wieder.
```py run
board = {(0, 0): "X", (1, 2): "O"}
print(board[(1, 2)])
```
```py error
board = {[0, 0]: "X"}
```

# sets | Sets | Mengen
[en]
A **set** is a bag in which every value exists only once. It has no order and no index.
[de]
Eine **Menge** (`set`) ist ein Beutel, in dem jeder Wert nur einmal vorkommt. Sie hat keine Reihenfolge und keinen Index.
```py predict
cities = ["Bonn", "Ulm", "Bonn", "Bonn"]
print(len(cities), len(set(cities)))
```
[en]
An empty set is `set()`, because `{}` is an empty dictionary.
[de]
Eine leere Menge ist `set()`, denn `{}` ist ein leeres Dictionary.
---
[en]
Compare two groups: `&` in both, `|` in at least one, `-` only in the first.
[de]
Zwei Gruppen vergleichen: `&` in beiden, `|` in mindestens einer, `-` nur in der ersten.
```py run
monday = {"Ann", "Ben", "Cem"}
friday = {"Ben", "Dora"}
print(monday & friday)
print(monday - friday)
print(len(monday | friday))
```
[en]
Asking `x in a_set` is also much faster than in a long list. In the Harbour you will learn why.
[de]
Die Frage `x in menge` ist auch viel schneller als bei einer langen Liste. Warum, lernst du im Hafen.

# nesting | Data inside data | Daten in Daten
[en]
Values can be lists or dictionaries themselves. Go step by step: every pair of square brackets opens one box.
[de]
Werte können selbst Listen oder Dictionaries sein. Geh Schritt für Schritt: Jedes Paar eckiger Klammern öffnet eine Kiste.
```py predict
data = {"anna": {"points": [90, 75], "city": "Ulm"}}
print(data["anna"]["points"][1])
```
---
[en]
A list of dictionaries is the most common form for tables:
[de]
Eine Liste von Dictionaries ist die häufigste Form für Tabellen:
```py run
letters = [
    {"to": "Ann", "weight": 20},
    {"to": "Ben", "weight": 55},
]
for letter in letters:
    if letter["weight"] > 50:
        print(letter["to"], "needs a second stamp")
```

# comprehension | A first list comprehension | Eine erste List Comprehension
[en]
Building a new list from an old one is so common that there is a short form. Read it from the middle: **for** each p in points, **if** it is at least 50, take p.
[de]
Aus einer alten Liste eine neue zu bauen, ist so häufig, dass es eine Kurzform gibt. Lies sie von der Mitte: **für** jedes p in points, **wenn** es mindestens 50 ist, nimm p.
```py predict
points = [80, 35, 50]
passed = [p for p in points if p >= 50]
print(passed, [p * 2 for p in points])
```

# names | Names and objects | Namen und Objekte
[en]
Now one of the most important ideas in Python. A variable is a **name tag**, not a box. `b = a` puts a second tag on the **same** list.
[de]
Jetzt kommt eine der wichtigsten Ideen in Python. Eine Variable ist ein **Namensschild**, keine Kiste. `b = a` hängt ein zweites Schild an **dieselbe** Liste.
```py predict
a = [1, 2]
b = a
b.append(3)
print(a)
```
---
[en]
If you want your own list, make a copy with `a.copy()`. It copies only the outer level. For nested data there is `copy.deepcopy()`.
[de]
Willst du eine eigene Liste, mach mit `a.copy()` eine Kopie. Sie kopiert nur die äußere Ebene. Für verschachtelte Daten gibt es `copy.deepcopy()`.
```py run
import copy
a = [[1], [2]]
flat = a.copy()
deep = copy.deepcopy(a)
a[0].append(99)
print(flat)
print(deep)
```
---
[en]
The same happens with functions: the parameter is a new tag on the caller's list. So a function **can** change your list.
[de]
Bei Funktionen passiert dasselbe: Der Parameter ist ein neues Schild an der Liste des Aufrufers. Eine Funktion **kann** deine Liste also verändern.
```py predict
def add_stamp(letters):
    letters.append("stamp")

post = ["card"]
add_stamp(post)
print(post)
```
---
[en]
A famous trap: a list as a default value is created **only once** and shared by all calls. Use `None` instead.
[de]
Eine berühmte Falle: Eine Liste als Standardwert wird **nur einmal** angelegt und von allen Aufrufen geteilt. Nimm stattdessen `None`.
```py run
def add_bad(item, items=[]):
    items.append(item)
    return items

def add_good(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items

print(add_bad("a"), add_bad("b"))
print(add_good("a"), add_good("b"))
```
