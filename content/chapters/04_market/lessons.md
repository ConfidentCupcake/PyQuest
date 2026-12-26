# modules | Modules | Module
[en]
Python brings a big toolbox: the **standard library**. Each tool is a **module**. `import` fetches it, and a dot reaches inside.
[de]
Python bringt eine große Werkzeugkiste mit: die **Standardbibliothek**. Jedes Werkzeug ist ein **Modul**. `import` holt es, und der Punkt greift hinein.
```py run
import math
print(math.pi)
print(math.sqrt(16))
```
---
[en]
`from … import …` fetches a single name, so you can use it without the dot.
[de]
`from … import …` holt einen einzelnen Namen. Dann brauchst du den Punkt nicht.
```py run
from random import randint
print(randint(1, 6))
print(randint(1, 6))
```
[en]
`randint(1, 6)` rolls a dice: every whole number from 1 to 6, **both included**. Every run is different.
[de]
`randint(1, 6)` würfelt: jede ganze Zahl von 1 bis 6, **beide eingeschlossen**. Jeder Start ist anders.
---
[en]
A trap: never call your own file `random.py` or `math.py`. Python looks in your folder first, finds your file and never reaches the real module. PyQuest warns you about that.
[de]
Eine Falle: Nenne deine eigene Datei nie `random.py` oder `math.py`. Python sucht zuerst in deinem Ordner, findet deine Datei und kommt nie beim echten Modul an. PyQuest warnt dich davor.

# lists | Lists | Listen
[en]
A **list** keeps many values in order. Each has a number, the **index**, and counting starts at **0**.
[de]
Eine **Liste** hält viele Werte in einer Reihenfolge. Jeder hat eine Nummer, den **Index**, und gezählt wird ab **0**.
```py predict
fruits = ["apple", "pear", "plum"]
print(fruits[1])
```
---
[en]
Negative indexes count from the end: `-1` is the last element.
[de]
Negative Indexe zählen vom Ende: `-1` ist das letzte Element.
```py predict
fruits = ["apple", "pear", "plum"]
print(fruits[-1], len(fruits))
```
---
[en]
You can replace an element. An index that does not exist gives an `IndexError`: with 3 elements, the last index is 2.
[de]
Du kannst ein Element ersetzen. Ein Index, den es nicht gibt, führt zum `IndexError`: Bei 3 Elementen ist der letzte Index 2.
```py error
fruits = ["apple", "pear", "plum"]
fruits[0] = "melon"
print(fruits)
print(fruits[3])
```

# change | Changing lists | Listen verändern
[en]
- `append(x)` adds at the end
- `insert(i, x)` adds at position i
- `remove(x)` removes the first x
- `pop()` removes the last element and gives it to you
[de]
- `append(x)` hängt hinten an
- `insert(i, x)` fügt an Stelle i ein
- `remove(x)` entfernt das erste x
- `pop()` entfernt das letzte Element und gibt es dir
```py predict
queue = ["Ann", "Ben"]
queue.append("Cem")
queue.remove("Ann")
last = queue.pop()
print(queue, last)
```
---
[en]
`in` asks whether something is in the list. An empty list counts as `False`, just like an empty text.
[de]
`in` fragt, ob etwas in der Liste ist. Eine leere Liste gilt als `False`, genau wie ein leerer Text.
```py run
basket = ["egg", "milk"]
print("egg" in basket, "tea" in basket)
basket = []
if not basket:
    print("Your basket is empty.")
```

# strings | Texts are rows of letters | Texte sind Reihen aus Buchstaben
[en]
A text works like a list of characters: it has indexes, `len()` and `in`.
[de]
Ein Text funktioniert wie eine Liste aus Zeichen: Er hat Indexe, `len()` und `in`.
```py predict
word = "market"
print(word[0], word[-1], "ark" in word)
```
---
[en]
But you cannot change a letter in place. Make a new text instead.
[de]
Einzelne Buchstaben kannst du aber nicht ändern. Bau stattdessen einen neuen Text.
```py error
word = "cat"
word[0] = "b"
```
---
[en]
Texts have many **methods**. They give you a **new** text; the old one stays.
[de]
Texte haben viele **Methoden**. Sie geben dir einen **neuen** Text, der alte bleibt.
```py run
name = "  Mia Moon "
print(name.strip())
print(name.upper())
print(name.replace("Moon", "Sun"))
```
---
[en]
`split()` cuts a text into a list, and `join()` glues a list together.
[de]
`split()` zerlegt einen Text in eine Liste, und `join()` klebt eine Liste zusammen.
```py predict
parts = "red green blue".split()
print("-".join(parts))
```

# slicing | Slicing | Slicing
[en]
A **slice** takes a piece: `[start:stop]`. The element at `start` is included, the one at `stop` is not.
[de]
Ein **Slice** nimmt ein Stück: `[start:stop]`. Das Element bei `start` ist dabei, das bei `stop` nicht.
```py predict
letters = ["a", "b", "c", "d", "e"]
print(letters[1:3])
```
---
[en]
Leave out a side and the slice goes to the edge. The third number is the step.
[de]
Lässt du eine Seite weg, geht der Slice bis zum Rand. Die dritte Zahl ist die Schrittweite.
```py predict
word = "python"
print(word[:2], word[4:], word[::2])
```
---
[en]
A step of `-1` goes backwards. Unlike an index, a slice never fails: beyond the end it just stops.
[de]
Mit Schrittweite `-1` geht es rückwärts. Anders als ein Index scheitert ein Slice nie: Hinter dem Ende hört er einfach auf.
```py predict
word = "abc"
print(word[::-1], word[1:100])
```

# lookup | Looking things up | Nachschlagen
[en]
Nobody knows everything by heart. `help()` explains a function, and `dir()` lists what an object can do.
[de]
Niemand weiß alles auswendig. `help()` erklärt eine Funktion, und `dir()` listet auf, was ein Objekt kann.
```py run
help(len)
print(dir("text")[-6:])
```
---
[en]
Good places to look:

- the Python documentation: **docs.python.org** (also search for "python str methods")
- for an error, search for its **last line**, without your own names
- try it: a small test at the `>>>` prompt answers many questions faster than a search
[de]
Gute Orte zum Nachschlagen:

- die Python-Dokumentation: **docs.python.org** (such auch nach "python str methods")
- bei einem Fehler such nach der **letzten Zeile**, ohne deine eigenen Namen
- probier es aus: Ein kleiner Test am `>>>`-Prompt beantwortet viele Fragen schneller als jede Suche
