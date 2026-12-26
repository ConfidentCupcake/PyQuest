# comprehensions | Comprehensions | Comprehensions
[en]
You know list comprehensions. The same idea builds dictionaries and sets.
[de]
List Comprehensions kennst du schon. Dieselbe Idee baut auch Dictionaries und Mengen.
```py run
words = ["oven", "belt", "oil", "belt"]
print([w.upper() for w in words if len(w) > 3])
print({w: len(w) for w in words})
print(len({w[0] for w in words}))
```
---
[en]
When is a normal loop better? As soon as you have to read a comprehension twice. This one is too much:
[de]
Wann ist eine normale Schleife besser? Sobald du eine Comprehension zweimal lesen musst. Diese hier ist zu viel:
```py run
rows = [[1, -2], [3, 4]]
print([n * 2 for row in rows for n in row if n > 0 if n % 2])

result = []
for row in rows:
    for n in row:
        if n > 0 and n % 2 == 1:
            result.append(n * 2)
print(result)
```

# lambda | Functions as arguments | Funktionen als Argumente
[en]
A function can be passed on like any other value. `sorted` takes a `key`: a function that says **what to compare**.
[de]
Eine Funktion lässt sich weitergeben wie jeder andere Wert. `sorted` nimmt einen `key`: eine Funktion, die sagt, **was verglichen wird**.
```py predict
words = ["motor", "oil", "belt"]
print(sorted(words, key=len))
```
---
[en]
For a tiny function used only once there is `lambda`: parameters, a colon, and the value to return.
[de]
Für eine winzige Funktion, die nur einmal gebraucht wird, gibt es `lambda`: Parameter, Doppelpunkt und der Rückgabewert.
```py predict
parts = [("bolt", 5), ("gear", 2), ("cog", 9)]
print(max(parts, key=lambda part: part[1]))
```
[en]
As soon as it needs a name or a second step, use `def`.
[de]
Sobald sie einen Namen oder einen zweiten Schritt braucht, nimm `def`.
---
[en]
`map(f, items)` applies a function to everything, `filter(f, items)` keeps what is true. Often a comprehension is easier to read.
[de]
`map(f, items)` wendet eine Funktion auf alles an, `filter(f, items)` behält, was wahr ist. Oft ist eine Comprehension leichter zu lesen.
```py run
numbers = ["3", "14", "8"]
print(list(map(int, numbers)))
print(list(filter(lambda n: n > 5, map(int, numbers))))
```

# iterators | What a for loop really does | Was eine for-Schleife wirklich tut
[en]
`for` first asks for an **iterator** with `iter()`. Then it calls `next()` again and again, until `StopIteration` says: nothing left.
[de]
`for` holt sich zuerst mit `iter()` einen **Iterator**. Dann ruft es immer wieder `next()` auf, bis `StopIteration` meldet: Nichts mehr da.
```py run
belt = iter(["bolt", "gear"])
print(next(belt))
print(next(belt))
try:
    next(belt)
except StopIteration:
    print("the belt is empty")
```
---
[en]
An iterator remembers its position. It can only go forward, and only once.
[de]
Ein Iterator merkt sich seine Position. Er kann nur vorwärts, und nur einmal.
```py predict
belt = iter([1, 2, 3])
next(belt)
print(list(belt), list(belt))
```

# generators | Generators | Generatoren
[en]
A function with `yield` is a **generator**. Each `next()` runs it up to the next `yield`. There it pauses and remembers everything.
[de]
Eine Funktion mit `yield` ist ein **Generator**. Jedes `next()` lässt sie bis zum nächsten `yield` laufen. Dort macht sie Pause und merkt sich alles.
```py predict
def machine():
    print("start", end=" ")
    yield 1
    print("again", end=" ")
    yield 2

parts = machine()
print("ready", end=" ")
print(next(parts), next(parts))
```
[en]
Calling `machine()` runs nothing yet. The work starts with the first `next()`.
[de]
Der Aufruf `machine()` führt noch nichts aus. Die Arbeit beginnt mit dem ersten `next()`.
---
[en]
So a generator can even be endless. Only one value is in memory at a time.
[de]
So darf ein Generator sogar endlos sein. Im Speicher ist immer nur ein Wert.
```py run
from itertools import islice

def count_up():
    n = 1
    while True:
        yield n
        n += 1

print(list(islice(count_up(), 5)))
```
---
[en]
Round brackets make a **generator expression**. `sum` asks for one number after another, and no list is ever built.
[de]
Runde Klammern ergeben einen **Generatorausdruck**. `sum` holt sich eine Zahl nach der anderen, eine Liste entsteht nie.
```py predict
print(sum(n * n for n in range(4)))
```

# pipeline | Generators in a row | Generatoren in Reihe
[en]
Generators can feed each other, like stations at a conveyor belt. Each line travels through all stations before the next one starts.
[de]
Generatoren können sich gegenseitig füttern, wie Stationen an einem Fließband. Jede Zeile wandert durch alle Stationen, bevor die nächste beginnt.
```py run
def clean(lines):
    for line in lines:
        line = line.strip()
        if line:
            print("clean:", line)
            yield line

def shout(lines):
    for line in lines:
        yield line.upper() + "!"

for line in shout(clean([" oil low ", "", "belt stuck"])):
    print(line)
```

# collections | Special containers | Besondere Behälter
[en]
The module `collections` has containers for common jobs:

- `Counter` counts
- `defaultdict(list)` creates missing entries by itself
- `deque` is fast at both ends
[de]
Das Modul `collections` hat Behälter für häufige Aufgaben:

- `Counter` zählt
- `defaultdict(list)` legt fehlende Einträge selbst an
- `deque` ist an beiden Enden schnell
```py run
from collections import Counter, defaultdict, deque

print(Counter("banana").most_common(2))

groups = defaultdict(list)
for word in ["oil", "oven", "belt"]:
    groups[word[0]].append(word)
print(dict(groups))

last = deque(maxlen=2)
for n in range(5):
    last.append(n)
print(last)
```
---
[en]
`itertools` connects iterators: `islice` takes a piece, `chain` puts several in a row.
[de]
`itertools` verbindet Iteratoren: `islice` nimmt ein Stück, `chain` hängt mehrere hintereinander.
```py predict
from itertools import chain, islice

print(list(islice(chain("ab", "cd"), 3)))
```

# regex | Regular expressions, part 1 | Reguläre Ausdrücke, Teil 1
[en]
A **regular expression** describes a pattern in text.

- `\d` a digit, `\w` a letter, digit or `_`, `\s` a space
- `+` one or more, `*` zero or more, `?` optional
- `[abc]` one of these characters

Write patterns as raw strings, `r"..."`, so that Python leaves the backslashes alone.
[de]
Ein **regulärer Ausdruck** beschreibt ein Muster im Text.

- `\d` eine Ziffer, `\w` Buchstabe, Ziffer oder `_`, `\s` ein Leerzeichen
- `+` eins oder mehr, `*` null oder mehr, `?` freiwillig
- `[abc]` eines dieser Zeichen

Schreib Muster als Raw-Strings, `r"..."`, damit Python die Backslashes in Ruhe lässt.
```py predict
import re

print(re.findall(r"\d+", "oven 12 at 250 degrees"))
```
---
[en]
`re.search` finds the first match, or `None`. Round brackets make **groups** that you can read one by one.
[de]
`re.search` findet den ersten Treffer oder `None`. Runde Klammern bilden **Gruppen**, die du einzeln auslesen kannst.
```py run
import re

line = "08:15 ERROR oven too hot"
match = re.search(r"(\d+):(\d+) (\w+)", line)
if match:
    print(match.group(1), match.group(2), match.group(3))
    print(match.groups())
```
[en]
For simple tasks, `in`, `split` and `startswith` are easier to read than a pattern.
[de]
Für einfache Aufgaben sind `in`, `split` und `startswith` leichter zu lesen als ein Muster.
