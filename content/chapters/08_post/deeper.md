# dicts
## why
[en] In a phone book you do not look for "entry number 317", but for a name. A dictionary works like that: you ask with a word and get the value that belongs to it.
[de] In einem Telefonbuch suchst du nicht "Eintrag Nummer 317", sondern einen Namen. Genauso arbeitet ein Dictionary: Du fragst mit einem Wort und bekommst den Wert, der dazugehört.
## lines
```py
stock = {"stamp": 20, "card": 5}
stock["stamp"] -= 3
stock["box"] = 2
print(stock["stamp"])
print(stock.get("pen", 0))
print("card" in stock, len(stock))
```
[en]
- Two pairs. Before the colon stands the key, behind it the value.
- Look up `stamp` and store the new value there.
- This key is new, so a new pair is created.
- 20 minus 3.
- There is no `pen`. `get` gives the replacement 0 instead of an error.
- `in` looks at the keys. Now there are three pairs.
[de]
- Zwei Paare. Vor dem Doppelpunkt steht der Schlüssel, dahinter der Wert.
- Schlag `stamp` nach und speichere dort den neuen Wert.
- Diesen Schlüssel gab es noch nicht, also entsteht ein neues Paar.
- 20 minus 3.
- `pen` gibt es nicht. `get` liefert den Ersatz 0 statt eines Fehlers.
- `in` schaut auf die Schlüssel. Jetzt sind es drei Paare.
## mistakes
[en] **A key that does not exist.** `KeyError` shows you the key that was looked for. Check the spelling, also capital letters.
[de] **Ein Schlüssel, den es nicht gibt.** `KeyError` zeigt dir den gesuchten Schlüssel. Prüfe die Schreibweise, auch groß und klein.
```py error
stock = {"stamp": 20}
print(stock["Stamp"])
```
---
[en] **in does not search the values.**
[de] **in durchsucht nicht die Werte.**
```py run
ages = {"Ann": 12}
print(12 in ages)
print(12 in ages.values())
```
## turn
[en] Read the name of a country. Print its capital, or `unknown` if it is not in the dictionary. Use `get`.
[de] Lies den Namen eines Landes ein. Gib die Hauptstadt aus, oder `unknown`, wenn es nicht im Dictionary steht. Nimm `get`.
```py starter
capitals = {"France": "Paris", "Italy": "Rome"}
country = input()

```
```py solution input=Italy input=Peru needs=get
capitals = {"France": "Paris", "Italy": "Rome"}
country = input()
print(capitals.get(country, "unknown"))
```
## extra | How does it find things so fast? | Wie findet es alles so schnell?
[en] A dictionary with a million entries finds a key as fast as one with ten. It does not search at all. From the key it calculates a number, the **hash**, and this number tells it in which drawer to look.
[de] Ein Dictionary mit einer Million Einträgen findet einen Schlüssel so schnell wie eines mit zehn. Es sucht gar nicht. Aus dem Schlüssel berechnet es eine Zahl, den **Hash**, und die verrät, in welcher Schublade es nachsehen muss.
```py run
print(hash(7), hash(7.0))
print(hash("card") == hash("card"))
drawers = 8
print(hash(42) % drawers)
```
[en] So a key must never change: otherwise it would lie in the wrong drawer. Lists can change, and that is why they are not allowed as keys.

Dictionaries also keep the order in which the pairs were added.
[de] Darum darf sich ein Schlüssel nie ändern: Sonst läge er in der falschen Schublade. Listen können sich ändern, und deshalb sind sie als Schlüssel nicht erlaubt.

Dictionaries behalten außerdem die Reihenfolge, in der die Paare dazukamen.

# loop
## why
[en] How many letters go to each city? Which word appears most often in a book? You go through everything once and make a mark for each. A dictionary is the perfect sheet for such marks.
[de] Wie viele Briefe gehen in welche Stadt? Welches Wort kommt in einem Buch am häufigsten vor? Du gehst alles einmal durch und machst jeweils einen Strich. Ein Dictionary ist der perfekte Zettel für solche Strichlisten.
## lines
```py
votes = ["cat", "dog", "cat"]
counts = {}
for vote in votes:
    counts[vote] = counts.get(vote, 0) + 1
for animal, count in counts.items():
    print(animal, count)
```
[en]
- Three votes.
- An empty tally sheet.
- One vote after the other.
- What stands there so far (or 0 if nothing), plus 1. Then store it again.
- `items()` hands out pairs, and two names catch them.
- One line per animal.
[de]
- Drei Stimmen.
- Eine leere Strichliste.
- Eine Stimme nach der anderen.
- Was bisher dasteht (oder 0, wenn nichts dasteht), plus 1. Dann wieder speichern.
- `items()` liefert Paare, und zwei Namen fangen sie auf.
- Eine Zeile pro Tier.
## mistakes
[en] **Forgetting items().** A plain loop gives only the keys. Python then tries to unpack the word `cat` into two names.
[de] **items() vergessen.** Eine einfache Schleife liefert nur die Schlüssel. Python versucht dann, das Wort `cat` auf zwei Namen zu verteilen.
```py error
counts = {"cat": 2, "dog": 1}
for animal, count in counts:
    print(animal, count)
```
---
[en] **Deleting while looping.** The dictionary must not change its size in the loop.
[de] **Löschen beim Durchlaufen.** Das Dictionary darf in der Schleife seine Größe nicht ändern.
```py error
counts = {"cat": 2, "dog": 0}
for animal in counts:
    if counts[animal] == 0:
        del counts[animal]
```
[en] Loop over a copy of the keys: `for animal in list(counts):`
[de] Geh über eine Kopie der Schlüssel: `for animal in list(counts):`
## turn
[en] Print the name and the price of everything that costs more than 3, for example `parcel 7`.
[de] Gib Name und Preis von allem aus, was mehr als 3 kostet, zum Beispiel `parcel 7`.
```py starter
prices = {"card": 1, "parcel": 7, "box": 4}

```
```py solution needs=items
prices = {"card": 1, "parcel": 7, "box": 4}
for name, price in prices.items():
    if price > 3:
        print(name, price)
```
## extra | Sorting a dictionary | Ein Dictionary sortieren
[en] For a ranking you sort the keys by their values. `counts.get` is a function, and `key` asks it about every name.
[de] Für eine Rangliste sortierst du die Schlüssel nach ihren Werten. `counts.get` ist eine Funktion, und `key` fragt sie nach jedem Namen.
```py run
counts = {"cat": 2, "dog": 5, "owl": 3}
for animal in sorted(counts, key=counts.get, reverse=True):
    print(animal, counts[animal])
print(max(counts, key=counts.get))
```
[en] Counting is so common that there is a ready-made tool, `Counter`. It waits for you in the factory. But first understand how it works inside, and you just did.
[de] Zählen ist so häufig, dass es dafür ein fertiges Werkzeug gibt, `Counter`. Es wartet in der Fabrik auf dich. Aber zuerst solltest du verstehen, wie es innen arbeitet, und das hast du gerade.

# tuples
## why
[en] A date consists of day, month and year. A point on a map has two numbers. Such values belong together, and nobody wants to append a fourth one by accident.
[de] Ein Datum besteht aus Tag, Monat und Jahr. Ein Punkt auf einer Karte hat zwei Zahlen. Solche Werte gehören zusammen, und niemand will aus Versehen einen weiteren anhängen.
## lines
```py
home = (2, 5)
x, y = home
visits = {home: "Ann"}
visits[(7, 1)] = "Ben"
print(x + y, visits[(2, 5)])
moved = (x + 1, y)
print(home, moved)
```
[en]
- Two numbers that belong together: a place on the map.
- Unpack them into two names.
- A tuple may be a key.
- A second place with somebody else.
- What counts is the content: a new tuple with the same numbers finds the same entry.
- You cannot change a tuple, but you can build a new one.
- The old one is still the same.
[de]
- Zwei Zahlen, die zusammengehören: ein Ort auf der Karte.
- Auspacken in zwei Namen.
- Ein Tupel darf ein Schlüssel sein.
- Ein zweiter Ort mit jemand anderem.
- Es zählt der Inhalt: Ein neues Tupel mit denselben Zahlen findet denselben Eintrag.
- Ein Tupel kannst du nicht ändern, aber du kannst ein neues bauen.
- Das alte ist noch dasselbe.
## mistakes
[en] **Trying to change it.**
[de] **Der Versuch, es zu ändern.**
```py error
point = (3, 4)
point[0] = 5
```
---
[en] **One element without a comma.** The comma makes the tuple, not the brackets.
[de] **Ein Element ohne Komma.** Das Komma macht das Tupel, nicht die Klammern.
```py run
print(type((5)))
print(type((5,)))
```
[en] The reverse happens as well: a comma at the end of a line turns a number into a tuple by accident, as in `price = 5,`.
[de] Umgekehrt passiert es auch: Ein Komma am Zeilenende macht aus einer Zahl versehentlich ein Tupel, wie bei `price = 5,`.
## turn
[en] `letters` is a list of tuples with name and weight. Print all names whose weight is above 50.
[de] `letters` ist eine Liste von Tupeln mit Name und Gewicht. Gib alle Namen aus, deren Gewicht über 50 liegt.
```py starter
letters = [("Ann", 20), ("Ben", 80), ("Cem", 55)]

```
```py solution
letters = [("Ann", 20), ("Ben", 80), ("Cem", 55)]
for name, weight in letters:
    if weight > 50:
        print(name)
```
## extra | List or tuple? | Liste oder Tupel?
[en] A rule of thumb:

- a **list** holds many things of the same kind, and the number may change: letters in a bag
- a **tuple** holds a fixed group in which every place has its own meaning: name, street, city

Tuples are compared place by place. So a list of tuples can be sorted right away, first by the first value, then by the second.
[de] Eine Faustregel:

- eine **Liste** enthält viele gleichartige Dinge, und die Anzahl darf sich ändern: Briefe in einer Tasche
- ein **Tupel** enthält eine feste Gruppe, in der jeder Platz seine eigene Bedeutung hat: Name, Straße, Stadt

Tupel werden Platz für Platz verglichen. Eine Liste von Tupeln lässt sich darum sofort sortieren, erst nach dem ersten Wert, dann nach dem zweiten.
```py run
people = [(12, "Cem"), (9, "Ann"), (12, "Ben")]
print(sorted(people))
print((2026, 12, 24) < (2027, 1, 1))
```

# sets
## why
[en] Who was there on both days? Which cities appear at all, no matter how often? As soon as you ask "which ones" instead of "how many" or "in which order", a set is the right thing.
[de] Wer war an beiden Tagen da? Welche Städte kommen überhaupt vor, egal wie oft? Sobald du "welche" fragst und nicht "wie viele" oder "in welcher Reihenfolge", ist ein Set das Richtige.
## lines
```py
asked = {"Ann", "Ben", "Cem"}
came = {"Ben", "Dora"}
came.add("Ann")
came.add("Ben")
print(len(came))
print(sorted(asked - came))
print(sorted(asked & came))
```
[en]
- Three people were invited.
- Two came.
- `add` puts something in. Sets have no `append`, because there is no end.
- Ben is already inside. Nothing happens.
- Ben, Dora and Ann.
- Invited, but did not come. `sorted` brings an order into it.
- In both sets.
[de]
- Drei Leute waren eingeladen.
- Zwei sind gekommen.
- `add` legt etwas hinein. Ein `append` haben Sets nicht, denn sie haben kein Ende.
- Ben ist schon drin. Es passiert nichts.
- Ben, Dora und Ann.
- Eingeladen, aber nicht gekommen. `sorted` bringt eine Reihenfolge hinein.
- In beiden Mengen.
## mistakes
[en] **An index for a set.** There is no first element, because there is no order.
[de] **Ein Index für ein Set.** Es gibt kein erstes Element, weil es keine Reihenfolge gibt.
```py error
cities = {"Bonn", "Ulm"}
print(cities[0])
```
[en] Make a list first: `sorted(cities)[0]`.
[de] Mach erst eine Liste daraus: `sorted(cities)[0]`.
---
[en] **set with a word.** It takes the text apart into its letters.
[de] **set mit einem Wort.** Es zerlegt den Text in seine Buchstaben.
```py run
print(sorted(set("post")))
print({"post"})
```
## turn
[en] Read a word. Print how many **different** letters it has. For `banana` that is 3.
[de] Lies ein Wort ein. Gib aus, wie viele **verschiedene** Buchstaben es hat. Bei `banana` sind es 3.
```py starter
word = input()

```
```py solution input=banana input=post needs=set
word = input()
print(len(set(word)))
```
## extra | Questions about groups | Fragen an Mengen
[en] Sets can answer even more questions about two groups:
[de] Sets beantworten noch mehr Fragen über zwei Gruppen:
```py run
small = {1, 2}
big = {1, 2, 3}
print(small <= big)            # is small inside big?
print(small ^ {2, 5})          # in exactly one of the two
print(small.isdisjoint({7}))   # nothing in common?
```
[en] Removing duplicates with `list(set(items))` mixes up the order. If the order matters, there is a pretty trick: the keys of a dictionary exist only once, too, and they stay in order.
[de] Wer mit `list(set(items))` Doppelte entfernt, bringt die Reihenfolge durcheinander. Wenn sie wichtig ist, hilft ein hübscher Trick: Auch die Schlüssel eines Dictionarys gibt es nur einmal, und sie bleiben in der Reihenfolge.
```py run
print(list(dict.fromkeys(["b", "a", "b", "c"])))
```

# nesting
## why
[en] A class has pupils, each pupil has subjects, each subject has marks. Real data almost always contains boxes within boxes. You only have to open them one after the other.
[de] Eine Klasse hat Schüler, jeder Schüler hat Fächer, jedes Fach hat Noten. Echte Daten sind fast immer Kisten in Kisten. Du musst sie nur eine nach der anderen öffnen.
## lines
```py
town = {
    "Elm Street": [{"name": "Ann", "mail": 2}],
    "Oak Street": [{"name": "Ben", "mail": 0}],
}
house = town["Elm Street"][0]
house["mail"] += 1
print(town["Elm Street"][0]["mail"])
for street, people in town.items():
    print(street, len(people))
```
[en]
- The big box: a dictionary.
- Each street has a list, and in the list are dictionaries with people.
- The second street.
- The end of the big box.
- First the street, then the first person in the list.
- One more letter for Ann.
- The big box knows about it: `house` was no copy, but the same dictionary.
- Go through all streets.
- `people` is the list of the street.
[de]
- Die große Kiste: ein Dictionary.
- Jede Straße hat eine Liste, und in der Liste stecken Dictionaries mit Personen.
- Die zweite Straße.
- Das Ende der großen Kiste.
- Erst die Straße, dann die erste Person in der Liste.
- Ein Brief mehr für Ann.
- Die große Kiste weiß davon: `house` war keine Kopie, sondern dasselbe Dictionary.
- Geh alle Straßen durch.
- `people` ist die Liste der Straße.
## mistakes
[en] **One box skipped.** The value is a list, but you ask it like a dictionary.
[de] **Eine Kiste übersprungen.** Der Wert ist eine Liste, aber du fragst sie wie ein Dictionary.
```py error
town = {"Elm Street": [{"name": "Ann"}]}
print(town["Elm Street"]["name"])
```
[en] If you are lost, print step by step: first `town["Elm Street"]`, look at the brackets, then the next step.
[de] Wenn du dich verläufst, gib Schritt für Schritt aus: erst `town["Elm Street"]`, sieh dir die Klammern an, dann der nächste Schritt.
## turn
[en] Print the average mark of `ben`. His marks are in `school["ben"]["marks"]`.
[de] Gib den Notenschnitt von `ben` aus. Seine Noten stehen in `school["ben"]["marks"]`.
```py starter
school = {
    "ann": {"age": 12, "marks": [1, 2]},
    "ben": {"age": 13, "marks": [2, 4, 3]},
}

```
```py solution needs=sum
school = {
    "ann": {"age": 12, "marks": [1, 2]},
    "ben": {"age": 13, "marks": [2, 4, 3]},
}
marks = school["ben"]["marks"]
print(sum(marks) / len(marks))
```
## extra | Printing big data | Große Daten ausgeben
[en] Nested data in one long line is hard to read. The module `pprint` ("pretty print") breaks it up neatly.
[de] Verschachtelte Daten in einer langen Zeile sind schwer zu lesen. Das Modul `pprint` ("pretty print") bricht sie ordentlich um.
```py run
from pprint import pprint
data = {"ann": {"age": 12, "marks": [1, 2, 1, 3]}, "ben": {"age": 13, "marks": [2, 4, 3]}}
pprint(data, width=50)
print(data.get("cem", {}).get("age", "?"))
```
[en] The last line opens two boxes without an error: if `cem` does not exist, an empty dictionary comes back, and the second `get` finds nothing in it.
[de] Die letzte Zeile öffnet zwei Kisten ohne Fehler: Gibt es `cem` nicht, kommt ein leeres Dictionary zurück, und das zweite `get` findet darin nichts.

# comprehension
## why
[en] "All names in capital letters", "all letters that are too heavy": one sentence each. With a loop you need four lines for it. The comprehension brings the program back to the length of the sentence.
[de] "Alle Namen in Großbuchstaben", "alle Briefe, die zu schwer sind": je ein kurzer Satz. Mit einer Schleife brauchst du dafür vier Zeilen. Die Comprehension bringt das Programm wieder auf die Länge des Satzes.
## lines
```py
weights = [20, 80, 55]
heavy = []
for w in weights:
    if w > 50:
        heavy.append(w)
print(heavy)
print([w for w in weights if w > 50])
print([w / 1000 for w in weights])
```
[en]
- Three weights in grams.
- The long way begins with an empty list.
- Go through all of them.
- Is it one of those that you want?
- Then collect it.
- The result.
- The same in one line. The `for` and the `if` stand in the same order as above.
- Without `if` you keep all of them. In front stands what you want to have: here kilograms.
[de]
- Drei Gewichte in Gramm.
- Der lange Weg beginnt mit einer leeren Liste.
- Geh alle durch.
- Ist es eines von denen, die du willst?
- Dann sammle es.
- Das Ergebnis.
- Dasselbe in einer Zeile. `for` und `if` stehen in derselben Reihenfolge wie oben.
- Ohne `if` behältst du alle. Vorn steht, was du haben willst: hier Kilogramm.
## mistakes
[en] **else at the end.** The `if` at the end only filters and has no `else`.
[de] **else am Ende.** Das `if` am Ende filtert nur und hat kein `else`.
```py error
points = [80, 35]
print(["ok" for p in points if p >= 50 else "no"])
```
[en] If you want to choose between two values, put it in front: `["ok" if p >= 50 else "no" for p in points]`.
[de] Willst du zwischen zwei Werten wählen, gehört es nach vorn: `["ok" if p >= 50 else "no" for p in points]`.
## turn
[en] Make a list with the **length** of every word, using a comprehension, and print it.
[de] Bilde mit einer Comprehension eine Liste mit der **Länge** jedes Wortes und gib sie aus.
```py starter
words = ["post", "stamp", "box"]

```
```py solution needs=[len,for
words = ["post", "stamp", "box"]
print([len(word) for word in words])
```
## extra | When a loop is better | Wann eine Schleife besser ist
[en] A comprehension **builds a list**. If you only want to do something, such as `print`, take a normal loop. Otherwise you build a list full of `None` that nobody needs:
[de] Eine Comprehension **baut eine Liste**. Wenn du nur etwas tun willst, etwa `print`, nimm eine normale Schleife. Sonst baust du eine Liste voller `None`, die niemand braucht:
```py run
result = [print(word) for word in ["a", "b"]]
print(result)
```
[en] The second rule: if you have to think for longer than a moment when reading it, write the loop. In the factory you will meet comprehensions for dictionaries and sets.
[de] Die zweite Regel: Wenn du beim Lesen länger als einen Moment nachdenken musst, schreib die Schleife. In der Fabrik triffst du Comprehensions für Dictionaries und Sets.

# names
## why
[en] You lend a friend your only map, and they draw on it. Now your map is painted, too, because it is the same one. With lists this happens in Python all the time, and it has driven many people to despair.
[de] Du leihst jemandem deine einzige Karte, und darauf wird gemalt. Jetzt ist auch deine Karte bemalt, denn es ist dieselbe. Mit Listen passiert das in Python ständig, und es hat schon viele zur Verzweiflung gebracht.
## lines
```py
a = ["card"]
b = a
c = a.copy()
b.append("stamp")
print(a)
print(c)
print(a is b, a is c)
```
[en]
- One list with the name tag `a`.
- No new list! The same one gets a second tag, `b`.
- `copy()` builds a real second list with the same content.
- The first list is changed, through its tag `b`.
- `a` shows the same list, so the stamp appears here as well.
- The copy knows nothing about it.
- `is` asks: do both tags stick to the same object?
[de]
- Eine Liste mit dem Namensschild `a`.
- Keine neue Liste! Dieselbe bekommt ein zweites Schild, `b`.
- `copy()` baut eine echte zweite Liste mit demselben Inhalt.
- Die erste Liste wird geändert, über ihr Schild `b`.
- `a` zeigt dieselbe Liste, also taucht die Briefmarke auch hier auf.
- Die Kopie weiß davon nichts.
- `is` fragt: Kleben beide Schilder am selben Objekt?
## mistakes
[en] **Rows that are all the same row.** `*` copies only the name tag of the inner list.
[de] **Reihen, die alle dieselbe Reihe sind.** `*` kopiert nur das Namensschild der inneren Liste.
```py run
board = [[0, 0]] * 3
board[0][0] = 9
print(board)
board = [[0, 0] for _ in range(3)]
board[0][0] = 9
print(board)
```
---
[en] **A function changes your list** although you wanted to keep it.
[de] **Eine Funktion ändert deine Liste,** obwohl du sie behalten wolltest.
```py run
def without_first(items):
    items.pop(0)
    return items

queue = ["Ann", "Ben"]
print(without_first(queue))
print(queue)
```
[en] `return items[1:]` builds a new list and leaves the old one alone.
[de] `return items[1:]` baut eine neue Liste und lässt die alte in Ruhe.
## turn
[en] `new` should have one letter more, but `old` must stay as it is. Change only one line.
[de] `new` soll einen Brief mehr haben, aber `old` muss bleiben, wie es ist. Ändere nur eine Zeile.
```py starter
old = ["card", "bill"]
new = old
new.append("parcel")
print(old)
print(new)
```
```py solution
old = ["card", "bill"]
new = old.copy()
new.append("parcel")
print(old)
print(new)
```
## extra | Which values can change? | Welche Werte können sich ändern?
[en] There are two kinds of values:

- **immutable:** `int`, `float`, `bool`, `str`, `tuple`. Two tags on them are harmless, because nobody can change the value.
- **mutable:** `list`, `dict`, `set` and most of your own objects. Here you have to know who else has a tag on it.

`id()` gives the number of an object. The same number means the same object.
[de] Es gibt zwei Arten von Werten:

- **unveränderlich:** `int`, `float`, `bool`, `str`, `tuple`. Zwei Schilder daran sind harmlos, denn niemand kann den Wert ändern.
- **veränderlich:** `list`, `dict`, `set` und die meisten eigenen Objekte. Hier musst du wissen, wer noch ein Schild daran hat.

`id()` liefert die Nummer eines Objekts. Dieselbe Nummer heißt dasselbe Objekt.
```py run
a = [1]
b = a
print(id(a) == id(b))
b = b + [2]
print(id(a) == id(b), a)
```
[en] `b + [2]` builds a new list, and `b` moves over to it. `b += [2]`, on the other hand, would have changed the old one.
[de] `b + [2]` baut eine neue Liste, und `b` zieht dorthin um. `b += [2]` hätte dagegen die alte verändert.
