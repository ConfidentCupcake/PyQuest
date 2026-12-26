# scope | Where names live | Wo Namen wohnen | 1
[en]
A variable that you create inside a function is **local**: it exists only during the call.
[de]
Eine Variable, die du in einer Funktion anlegst, ist **lokal**: Es gibt sie nur während des Aufrufs.
```py error
def look():
    star = "Sirius"
    print(star)

look()
print(star)
```
---
[en]
A name outside of all functions is **global**. Functions can read it. But assigning creates a new local one with the same name:
[de]
Ein Name außerhalb aller Funktionen ist **global**. Funktionen können ihn lesen. Eine Zuweisung aber legt einen neuen lokalen mit demselben Namen an:
```py predict
stars = 5

def count():
    stars = 100

count()
print(stars)
```
---
[en]
Python looks for a name in this order: local, the function around it, global, built-in. `if`, `for` and `while` do **not** make a new scope:
[de]
Python sucht einen Namen in dieser Reihenfolge: lokal, umgebende Funktion, global, eingebaut. `if`, `for` und `while` machen **keinen** neuen Bereich:
```py predict
for number in range(3):
    last = number
print(last)
```

# stack | The call stack | Der Aufrufstapel | 1
[en]
Every call gets its own **frame** with its own local variables. Frames are stacked: the newest is on top, and only that one runs. When it returns, it disappears.
[de]
Jeder Aufruf bekommt seinen eigenen **Rahmen** mit eigenen lokalen Variablen. Rahmen werden gestapelt: Der neueste liegt oben, und nur er läuft. Kehrt er zurück, verschwindet er.
```py run
def inner(n):
    n = n + 1
    print("inner:", n)

def outer(n):
    inner(n)
    print("outer:", n)

outer(1)
```
[en]
Both have a variable `n`, but in two different frames.
[de]
Beide haben eine Variable `n`, aber in zwei verschiedenen Rahmen.

# recursion | Recursion | Rekursion | 1
[en]
A function may call **itself**. That works because each call has its own frame. It needs two parts:

- the **base case**: the answer is known at once
- the **recursive case**: make the problem a little smaller and call yourself
[de]
Eine Funktion darf **sich selbst** aufrufen. Das klappt, weil jeder Aufruf seinen eigenen Rahmen hat. Sie braucht zwei Teile:

- den **Basisfall**: Die Antwort steht sofort fest
- den **rekursiven Fall**: Mach das Problem etwas kleiner und ruf dich selbst auf
```py predict
def total(n):
    if n == 0:
        return 0
    return n + total(n - 1)

print(total(4))
```
[en]
`total(4)` waits for `total(3)`, that one for `total(2)`, and so on. At 0 the answers come back: 0, 1, 3, 6, 10.
[de]
`total(4)` wartet auf `total(3)`, das auf `total(2)` und so weiter. Bei 0 kommen die Antworten zurück: 0, 1, 3, 6, 10.
---
[en]
Without a base case the tower grows until Python stops it:
[de]
Ohne Basisfall wächst der Turm, bis Python ihn stoppt:
```py run
def forever(n):
    return forever(n + 1)

try:
    forever(1)
except RecursionError as error:
    print("RecursionError:", error)
```

# nested | When recursion is the right tool | Wann Rekursion gut passt | 1
[en]
For counting, a loop is simpler. Recursion shines when data contains **the same kind of data** again: folders in folders, or lists in lists.

`isinstance(item, list)` asks whether a value is a list.
[de]
Zum Zählen ist eine Schleife einfacher. Rekursion glänzt, wenn Daten **wieder dieselbe Art Daten** enthalten: Ordner in Ordnern oder Listen in Listen.

`isinstance(item, list)` fragt, ob ein Wert eine Liste ist.
```py run
def count(items):
    """How many values are in a nested list?"""
    result = 0
    for item in items:
        if isinstance(item, list):
            result += count(item)
        else:
            result += 1
    return result

print(count([1, [2, 3], [4, [5]]]))
```

# asserts | Testing with assert | Testen mit assert | 2
[en]
`assert` checks a condition. If it is true, nothing happens. If not, you get an `AssertionError`.
[de]
`assert` prüft eine Bedingung. Stimmt sie, passiert nichts. Wenn nicht, gibt es einen `AssertionError`.
```py error
def is_even(n):
    return n % 2 == 1

assert is_even(4), "4 should be even"
```
---
[en]
Good test cases are chosen, not random:

- the **normal** case
- the **edges**: 0, 1, the first, the last, an empty list
- **special** values: negative, very large, exactly on a border

Most mistakes hide at the edges.
[de]
Gute Testfälle sind ausgesucht, nicht zufällig:

- der **normale** Fall
- die **Ränder**: 0, 1, der erste, der letzte, eine leere Liste
- **besondere** Werte: negativ, sehr groß, genau auf einer Grenze

Die meisten Fehler verstecken sich an den Rändern.

# pytest | Tests with pytest | Tests mit pytest | 2
[en]
**pytest** finds and runs tests for you. A test is a function whose name starts with `test_`, in a file whose name starts with `test_`.
[de]
**pytest** findet Tests und führt sie aus. Ein Test ist eine Funktion, deren Name mit `test_` beginnt, in einer Datei, deren Name mit `test_` beginnt.
```py show
# test_stars.py
from stars import is_even

def test_normal():
    assert is_even(4)

def test_edge():
    assert is_even(0)
    assert not is_even(1)
```
[en]
Install it once with `python -m pip install pytest`, then start `python -m pytest` in the folder.
[de]
Installiere es einmal mit `python -m pip install pytest` und starte dann `python -m pytest` im Ordner.
---
[en]
When a test fails, pytest shows the values:
[de]
Schlägt ein Test fehl, zeigt pytest die Werte:
```py show
    def test_normal():
>       assert average([2, 4]) == 3
E       assert 6 == 3
E        +  where 6 = average([2, 4])
```
[en]
Write the tests **before** the function. Then you know exactly what you want, and when you are done.
[de]
Schreib die Tests **vor** der Funktion. Dann weißt du genau, was du willst und wann du fertig bist.

# global | Constants and global state | Konstanten und globaler Zustand | 2
[en]
Constants in capitals at the top of the file are good global names: everybody reads them, nobody changes them.
[de]
Konstanten in Großbuchstaben oben in der Datei sind gute globale Namen: Alle lesen sie, niemand ändert sie.
```py run
MAX_TRIES = 3

def tries_left(used):
    return MAX_TRIES - used

print(tries_left(1))
```
---
[en]
`global` lets a function change a global name. It works, but then every function may change everything, and mistakes are hard to find.
[de]
Mit `global` kann eine Funktion einen globalen Namen ändern. Das klappt, aber dann darf jede Funktion alles ändern, und Fehler sind schwer zu finden.
```py predict
points = 0

def score():
    global points
    points += 10

score()
score()
print(points)
```
---
[en]
Better: values go **in** as arguments and come **out** with `return`. Such a function can be tested on its own.
[de]
Besser: Werte gehen als Argumente **hinein** und kommen mit `return` **heraus**. So eine Funktion lässt sich einzeln testen.
```py run
def score(points):
    return points + 10

points = score(score(0))
print(points)
```
