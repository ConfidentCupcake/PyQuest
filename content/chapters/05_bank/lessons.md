# for | The for loop | Die for-Schleife | 1
[en]
A **loop** repeats its indented block. `for` takes the elements of a list one after another; the variable holds the current one.
[de]
Eine **Schleife** wiederholt ihren eingerückten Block. `for` nimmt die Elemente einer Liste nacheinander; die Variable hält das aktuelle.
```py predict
for coin in [1, 2, 5]:
    print(coin * 10, end=" ")
```
---
[en]
A text gives its letters one by one.
[de]
Ein Text liefert seine Buchstaben einzeln.
```py predict
for letter in "key":
    print(letter, end="-")
```
---
[en]
Remember the dice duel? Now it takes two lines instead of three `append`s, and it would also work for 100 dice.
[de]
Erinnerst du dich an das Würfelduell? Jetzt sind es zwei Zeilen statt drei `append`s, und mit 100 Würfeln ginge es genauso.
```py run
from random import randint
rolls = []
for _ in range(3):
    rolls.append(randint(1, 6))
print(rolls, sum(rolls))
```
[en]
`_` is a normal name. It tells the reader: I do not need this variable.
[de]
`_` ist ein normaler Name. Er sagt beim Lesen: Diese Variable brauche ich nicht.

# range | Counting with range | Zählen mit range | 1
[en]
`range(n)` counts from 0 up to, but not including, n. `range(start, stop, step)` works like a slice.
[de]
`range(n)` zählt von 0 bis vor n. `range(start, stop, step)` funktioniert wie ein Slice.
```py predict
for n in range(4):
    print(n, end=" ")
```
---
```py predict
print(list(range(2, 11, 3)))
```
[en]
`list()` shows all numbers at once. Backwards works too: `range(3, 0, -1)` gives 3, 2, 1.
[de]
`list()` zeigt alle Zahlen auf einmal. Rückwärts geht auch: `range(3, 0, -1)` liefert 3, 2, 1.

# while | The while loop | Die while-Schleife | 1
[en]
`while` repeats **as long as** its condition is true. Use it when you do not know how often in advance.
[de]
`while` wiederholt, **solange** die Bedingung wahr ist. Nimm es, wenn du vorher nicht weißt, wie oft.
```py predict
money = 20
days = 0
while money > 0:
    money -= 6
    days += 1
print(days)
```
---
[en]
If the condition never becomes false, the loop never ends. In the project screen, stop such a program with **F5**; in a terminal, press **Ctrl+C**.
[de]
Wird die Bedingung nie falsch, endet die Schleife nie. Auf dem Projekt-Bildschirm hältst du so ein Programm mit **F5** an, im Terminal mit **Strg+C**.
```py show
n = 1
while n > 0:
    n += 1      # n never becomes 0
```
[en]
Rule of thumb: `for` when you know what to go through, `while` when you wait for something.
[de]
Faustregel: `for`, wenn du weißt, was du durchgehst; `while`, wenn du auf etwas wartest.

# break | break and continue | break und continue | 1
[en]
`break` leaves the loop at once. `continue` skips the rest of this round.
[de]
`break` verlässt die Schleife sofort. `continue` überspringt den Rest dieser Runde.
```py predict
for n in range(10):
    if n == 2:
        continue
    if n == 5:
        break
    print(n, end=" ")
```

# collect | Collecting results | Ergebnisse sammeln | 1
[en]
A very common pattern: start with an empty result **before** the loop, and add to it in every round.
[de]
Ein sehr häufiges Muster: Beginne **vor** der Schleife mit einem leeren Ergebnis und ergänze es in jeder Runde.
```py predict
total = 0
for price in [5, 3, 4]:
    total += price
print(total)
```
---
[en]
The same pattern counts, finds the longest word, or builds a text.
[de]
Dasselbe Muster zählt, findet das längste Wort oder baut einen Text.
```py run
words = ["gold", "silver", "tin"]
count = 0
longest = ""
for word in words:
    if len(word) > 3:
        count += 1
    if len(word) > len(longest):
        longest = word
print(count, longest)
```

# nested | Loops inside loops | Schleifen in Schleifen | 2
[en]
For every round of the outer loop, the inner loop runs completely. That is how rows and columns work.
[de]
In jeder Runde der äußeren Schleife läuft die innere ganz durch. So entstehen Zeilen und Spalten.
```py run
for row in range(1, 4):
    for column in range(1, 5):
        print(f"{row * column:>4}", end="")
    print()
```
---
[en]
Formats line up tables: `:<10` puts text on the left of 10 places, `:>8.2f` puts a number on the right of 8 places.
[de]
Formate richten Tabellen aus: `:<10` setzt Text links in 10 Stellen, `:>8.2f` setzt eine Zahl rechts in 8 Stellen.
```py run
names = ["Tea", "Chocolate"]
prices = [2.5, 13]
for i in range(2):
    print(f"{names[i]:<10}{prices[i]:>8.2f}")
```

# helpers | enumerate, zip and friends | enumerate, zip und Freunde | 2
[en]
`enumerate()` gives you the number and the element. `zip()` walks through two lists at the same time.
[de]
`enumerate()` gibt dir Nummer und Element. `zip()` geht zwei Listen gleichzeitig durch.
```py run
for number, name in enumerate(["Ann", "Ben"], start=1):
    print(number, name)
for name, points in zip(["Ann", "Ben"], [7, 9]):
    print(name, "has", points)
```
---
[en]
Many loops are already built in: `sum`, `min`, `max`, `any` (is at least one true?) and `all` (are all true?).
[de]
Viele Schleifen sind schon eingebaut: `sum`, `min`, `max`, `any` (ist mindestens eins wahr?) und `all` (sind alle wahr?).
```py predict
numbers = [4, 0, 9]
print(sum(numbers), max(numbers), any(numbers), all(numbers))
```

# sorting | Sorting, and a trap | Sortieren und eine Falle | 2
[en]
`sorted(items)` gives you a **new** list. `items.sort()` changes the list itself and returns `None`.
[de]
`sorted(items)` gibt dir eine **neue** Liste. `items.sort()` ändert die Liste selbst und liefert `None`.
```py predict
items = [3, 1, 2]
result = items.sort()
print(items, result)
```
---
[en]
Never remove elements from the list you are looping over: the rest moves up, and the loop skips one.
[de]
Entferne nie Elemente aus der Liste, die du gerade durchläufst: Der Rest rückt nach, und die Schleife überspringt eins.
```py run
numbers = [2, 4, 6, 7]
for n in numbers:
    if n % 2 == 0:
        numbers.remove(n)
print(numbers, "- 4 was skipped!")

numbers = [2, 4, 6, 7]
odd = []
for n in numbers:
    if n % 2 == 1:
        odd.append(n)
print(odd)
```

# validate | Asking until it fits | Fragen, bis es passt | 2
[en]
`try` runs lines that may fail. If the error after `except` happens, its block runs instead of a crash. Together with `while True` you ask until the answer is good:
[de]
`try` führt Zeilen aus, die scheitern dürfen. Tritt der Fehler nach `except` auf, läuft dessen Block, statt dass das Programm abstürzt. Mit `while True` fragst du, bis die Antwort passt:
```py run input=abc,7
while True:
    try:
        number = int(input("A number? "))
        break
    except ValueError:
        print("That is not a number.")
print("Thank you:", number)
```

# secrets | Chance and secrets | Zufall und Geheimnisse | 2
[en]
`random.choice(items)` picks one element, `random.shuffle(items)` mixes a list in place.
[de]
`random.choice(items)` wählt ein Element, `random.shuffle(items)` mischt eine Liste an Ort und Stelle.
```py run
import random
cards = ["A", "K", "Q", "J"]
random.shuffle(cards)
print(cards, random.choice(cards))
```
---
[en]
But `random` is only for games: its numbers follow a formula and can be predicted. With the same **seed** they are always the same:
[de]
Aber `random` ist nur für Spiele: Seine Zahlen folgen einer Formel und lassen sich vorhersagen. Mit demselben **Seed** sind sie immer gleich:
```py run
import random
random.seed(1)
first = random.randint(1, 1000)
random.seed(1)
print(first == random.randint(1, 1000))
```
---
[en]
For passwords, use the module `secrets`. `secrets.choice()` picks unpredictably, and `secrets.SystemRandom().shuffle()` mixes. The module `string` has the characters ready.
[de]
Für Passwörter nimm das Modul `secrets`. `secrets.choice()` wählt unvorhersehbar, `secrets.SystemRandom().shuffle()` mischt. Das Modul `string` hält die Zeichen bereit.
```py run
import secrets
import string
print(string.ascii_letters)
print(string.digits, secrets.choice(string.digits))
```
