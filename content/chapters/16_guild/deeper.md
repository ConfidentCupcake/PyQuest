# values
## why
[en] A craftsman does not only work with tools, he also passes them on, hangs them on hooks and puts labels on them. In Python, functions are tools of this kind: you can hold them in your hand without using them.
[de] In einer Werkstatt wird Werkzeug nicht nur benutzt, sondern auch weitergereicht, an Haken gehängt und beschriftet. In Python sind Funktionen solches Werkzeug: Du kannst sie in der Hand halten, ohne sie zu benutzen.
## lines
```py
def saw(text):
    return text[:-1]

def paint(text):
    return text + "!"

steps = [saw, paint, str.upper]
wood = "plank"
for step in steps:
    wood = step(wood)
print(wood, steps[0].__name__)
```
[en]
- The first tool.
- It cuts off the last character.
- The second one.
- It adds something.
- Three functions in a list, no brackets, so none of them runs. Methods of `str` work as well.
- The piece of work.
- `step` is a different function in each round.
- Only here, with brackets, is it called.
- Sawn, painted, and in capitals. A function knows its own name.
[de]
- Das erste Werkzeug.
- Es schneidet das letzte Zeichen ab.
- Das zweite.
- Es fügt etwas hinzu.
- Drei Funktionen in einer Liste, ohne Klammern, also läuft keine. Auch Methoden von `str` gehen.
- Das Werkstück.
- `step` ist in jeder Runde eine andere Funktion.
- Erst hier, mit Klammern, wird sie aufgerufen.
- Gesägt, bemalt und in Großbuchstaben. Eine Funktion kennt ihren eigenen Namen.
## mistakes
[en] **Brackets too early.** Then the dictionary contains results and no functions.
[de] **Klammern zu früh.** Dann enthält das Dictionary Ergebnisse und keine Funktionen.
```py error
def hello():
    return "hello"

menu = {"h": hello()}
print(menu["h"]())
```
[en] "'str' object is not callable" means: you put brackets behind a text.
[de] "'str' object is not callable" heißt: Du hast Klammern hinter einen Text gesetzt.
## turn
[en] `apply_twice(function, value)` calls the function with the value, and then again with the result. Write it.
[de] `apply_twice(function, value)` ruft die Funktion mit dem Wert auf und dann noch einmal mit dem Ergebnis. Schreib sie.
```py starter
def add_ten(n):
    return n + 10


print(apply_twice(add_ten, 1))
print(apply_twice(str.strip, "  x  "))
```
```py solution needs=def+apply_twice
def add_ten(n):
    return n + 10

def apply_twice(function, value):
    return function(function(value))

print(apply_twice(add_ten, 1))
print(apply_twice(str.strip, "  x  "))
```
## extra | A menu without if | Ein Menü ohne if
[en] A dictionary of functions replaces long chains of `if` and `elif`. For a new command, you only add one line.
[de] Ein Dictionary aus Funktionen ersetzt lange Ketten aus `if` und `elif`. Für einen neuen Befehl brauchst du nur eine Zeile mehr.
```py run
import operator

SIGNS = {"+": operator.add, "-": operator.sub, "*": operator.mul}

def calculate(text):
    left, sign, right = text.split()
    return SIGNS[sign](int(left), int(right))

print(calculate("6 * 7"), calculate("10 - 4"))
```
[en] The module `operator` contains all signs as functions. And if you want to give a function some of its values in advance, `functools.partial` does it:
[de] Das Modul `operator` enthält alle Rechenzeichen als Funktionen. Und willst du einer Funktion einige Werte schon vorab mitgeben, hilft `functools.partial`:
```py run
from functools import partial

binary = partial(int, base=2)
print(binary("1010"), binary("11"))
```

# closures
## why
[en] An apprentice leaves the workshop, but takes a rucksack along. Whatever the master put in there is still available later. A closure is a function with such a rucksack.
[de] Ein Lehrling verlässt die Werkstatt, nimmt aber einen Rucksack mit. Was darin eingepackt wurde, hat er auch später noch dabei. Eine Closure ist eine Funktion mit so einem Rucksack.
## lines
```py
def make_label(word):
    count = 0
    def label():
        nonlocal count
        count += 1
        return f"{word}-{count}"
    return label

box = make_label("BOX")
bag = make_label("BAG")
print(box(), box(), bag())
```
[en]
- The outer function builds a function.
- A variable of the outer one. Each call of `make_label` gets its own.
- The inner function is only defined here.
- Do not create a new `count`, but take the one from outside.
- And change it.
- It uses two variables that are not its own.
- Without brackets: the function itself is handed out, with its rucksack.
- `word` is `BOX` in this one.
- A second rucksack with a `count` of its own.
- `box` counts to 2, `bag` starts at 1.
[de]
- Die äußere Funktion baut eine Funktion.
- Eine Variable der äußeren. Jeder Aufruf von `make_label` bekommt eine eigene.
- Die innere Funktion wird hier nur definiert.
- Kein neues `count` anlegen, sondern das von außen nehmen.
- Und es ändern.
- Sie benutzt zwei Variablen, die ihr nicht gehören.
- Ohne Klammern: Die Funktion selbst wird herausgegeben, samt Rucksack.
- In dieser hier ist `word` gleich `BOX`.
- Ein zweiter Rucksack mit eigenem `count`.
- `box` zählt bis 2, `bag` beginnt bei 1.
## mistakes
[en] **nonlocal is missing.** Because of the assignment, Python thinks that `count` is local, and it has no value yet.
[de] **nonlocal fehlt.** Wegen der Zuweisung hält Python `count` für lokal, und es hat noch keinen Wert.
```py error
def counter():
    count = 0
    def press():
        count += 1
        return count
    return press

counter()()
```
[en] For **reading**, you need no `nonlocal`. The same goes for changing a list with `append`.
[de] Zum **Lesen** brauchst du kein `nonlocal`. Dasselbe gilt, wenn du eine Liste mit `append` änderst.
## turn
[en] Write `make_greeter(word)`. It returns a function that takes a name and gives, for example, `Moin Ann`.
[de] Schreib `make_greeter(word)`. Es gibt eine Funktion zurück, die einen Namen nimmt und zum Beispiel `Moin Ann` liefert.
```py starter


moin = make_greeter("Moin")
ahoy = make_greeter("Ahoy")
print(moin("Ann"))
print(ahoy("Ben"))
```
```py solution needs=def+make_greeter
def make_greeter(word):
    def greet(name):
        return f"{word} {name}"
    return greet

moin = make_greeter("Moin")
ahoy = make_greeter("Ahoy")
print(moin("Ann"))
print(ahoy("Ben"))
```
## extra | Closure or class? | Closure oder Klasse?
[en] Both keep a state. A closure is a small object with a single method, and the class is the detailed version:
[de] Beide behalten einen Zustand. Eine Closure ist ein kleines Objekt mit einer einzigen Methode, und die Klasse ist die ausführliche Fassung:
```py run
class Counter:
    def __init__(self):
        self.count = 0

    def __call__(self):
        self.count += 1
        return self.count

press = Counter()
print(press(), press())
```
[en] With `__call__`, an object can be called like a function. Take the closure for one small job. As soon as there are two methods, or you want to look at the state from outside, take the class.

And if you are curious what is in the rucksack: `function.__closure__`.
[de] Mit `__call__` lässt sich ein Objekt wie eine Funktion aufrufen. Nimm die Closure für eine kleine Aufgabe. Sobald es zwei Methoden gibt oder du den Zustand von außen ansehen willst, nimm die Klasse.

Und falls du wissen willst, was im Rucksack steckt: `function.__closure__`.

# star
## why
[en] `print` takes one value, five or none at all. How did somebody write a function like that without knowing how many will come? With a star that catches everything.
[de] `print` nimmt einen Wert, fünf oder gar keinen. Wie schreibt man so eine Funktion, ohne zu wissen, wie viele kommen? Mit einem Stern, der alles auffängt.
## lines
```py
def order(table, *dishes, tip=0, **wishes):
    print(table, dishes, tip, wishes)

order(4)
order(4, "soup", "bread")
order(4, "soup", tip=2, salt="no")
menu = ["tea", "cake"]
order(7, *menu)
first, *rest = [1, 2, 3]
print(first, rest)
```
[en]
- One fixed parameter, then a net for the rest, one that has to be given by name, and a net for unknown names.
- `dishes` is a tuple, `wishes` a dictionary.
- The nets may stay empty.
- Two values land in the first net.
- `tip` is known. `salt` is not, so it goes into the second net.
- A list from somewhere else.
- The star unpacks it: as if you had written `order(7, "tea", "cake")`.
- When unpacking, a star also collects the rest, here as a list.
- First value and rest.
[de]
- Ein fester Parameter, dann ein Netz für den Rest, einer, der nur mit Namen geht, und ein Netz für unbekannte Namen.
- `dishes` ist ein Tupel, `wishes` ein Dictionary.
- Die Netze dürfen leer bleiben.
- Zwei Werte landen im ersten Netz.
- `tip` ist bekannt. `salt` nicht, also kommt es ins zweite Netz.
- Eine Liste von anderswo.
- Der Stern packt sie aus: als hättest du `order(7, "tea", "cake")` geschrieben.
- Auch beim Auspacken sammelt ein Stern den Rest, hier als Liste.
- Erster Wert und Rest.
## mistakes
[en] **The star is forgotten in the call.** Then the whole list is a single argument.
[de] **Der Stern fehlt im Aufruf.** Dann ist die ganze Liste ein einziges Argument.
```py run
def count(*things):
    return len(things)

menu = ["tea", "cake"]
print(count(menu), count(*menu))
```
---
[en] **Given twice.** `width` gets a value by its place and another one by its name.
[de] **Doppelt angegeben.** `width` bekommt einen Wert über den Platz und einen zweiten über den Namen.
```py error
def box(width, height=1):
    return width * height

print(box(3, **{"width": 5}))
```
## turn
[en] Write `total(*prices, discount=0)`: the sum of all prices minus the discount.
[de] Schreib `total(*prices, discount=0)`: die Summe aller Preise minus Rabatt.
```py starter


print(total(5, 10, 20))
print(total(5, 10, discount=3))
print(total())
```
```py solution needs=*prices
def total(*prices, discount=0):
    return sum(prices) - discount

print(total(5, 10, 20))
print(total(5, 10, discount=3))
print(total())
```
## extra | Stars everywhere | Überall Sterne
[en] The stars also help when building new lists and dictionaries. The original stays unchanged, and with double keys the last one wins.
[de] Die Sterne helfen auch beim Bauen neuer Listen und Dictionaries. Das Original bleibt unverändert, und bei doppelten Schlüsseln gewinnt der letzte.
```py run
normal = {"color": "brown", "size": 10}
special = {**normal, "color": "red"}
print(special, normal["color"])
print([*range(3), *"ab"])

rows = [[1, 2, 3], [4, 5, 6]]
print(list(zip(*rows)))
```
[en] The last line is a famous trick: it turns a table by 90 degrees, so rows become columns.

There is also a sign for the opposite of `*`: parameters in front of a `/` can **only** be given by place. You see it in the help for `len(obj, /)`.
[de] Die letzte Zeile ist ein berühmter Trick: Sie dreht eine Tabelle um 90 Grad, aus Zeilen werden Spalten.

Auch für das Gegenteil von `*` gibt es ein Zeichen: Parameter vor einem `/` gehen **nur** über den Platz. Du siehst es in der Hilfe zu `len(obj, /)`.

# decorators
## why
[en] You want to know how long twelve different functions take. Are you going to write the stopwatch into each of them, and take it out again later? Better to build one case with a stopwatch and put every function in it.
[de] Du willst wissen, wie lange zwölf verschiedene Funktionen brauchen. Schreibst du die Stoppuhr in jede hinein und später wieder heraus? Besser baust du eine Hülle mit Stoppuhr und steckst jede Funktion hinein.
## lines
```py
from functools import wraps

def log(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        result = function(*args, **kwargs)
        print(function.__name__, args, "->", result)
        return result
    return wrapper

@log
def add(a, b):
    return a + b

print(add(2, 3) * 10)
```
[en]
- Helps us to keep the name.
- A decorator is a function that takes a function.
- Name and docstring of the original go to the wrapper.
- It accepts everything, so the decorator fits every function.
- Call the original with exactly the same arguments.
- The extra: report what happened.
- Pass the result on! Otherwise `add` would suddenly give `None`.
- The wrapper replaces the original.
- Means: `add = log(add)`. This happens once, when the function is defined.
- An ordinary function that knows nothing about it.
- Its body stays short and clean.
- In fact the wrapper is called here. It reports, and then 5 is multiplied by 10.
[de]
- Hilft uns, den Namen zu behalten.
- Ein Dekorator ist eine Funktion, die eine Funktion nimmt.
- Name und Docstring des Originals gehen an die Hülle.
- Sie nimmt alles an, darum passt der Dekorator auf jede Funktion.
- Das Original mit genau denselben Argumenten aufrufen.
- Das Extra: melden, was passiert ist.
- Das Ergebnis weitergeben! Sonst lieferte `add` plötzlich `None`.
- Die Hülle ersetzt das Original.
- Heißt: `add = log(add)`. Das passiert einmal, wenn die Funktion definiert wird.
- Eine gewöhnliche Funktion, die nichts davon weiß.
- Ihr Rumpf bleibt kurz und sauber.
- In Wahrheit wird hier die Hülle aufgerufen. Sie meldet, und dann wird 5 mit 10 multipliziert.
## mistakes
[en] **Returning the result instead of the wrapper.** The decorator then calls the function at once, and `hello` becomes a text.
[de] **Das Ergebnis statt der Hülle zurückgeben.** Der Dekorator ruft die Funktion dann sofort auf, und aus `hello` wird ein Text.
```py error
def loud(function):
    return function().upper()

@loud
def hello():
    return "hello"

print(hello())
```
---
[en] **Brackets are missing or superfluous.** `@log` for a decorator without settings, `@repeat(3)` for one with settings. With `@repeat` alone, your function would land in the parameter `times`.
[de] **Klammern fehlen oder sind zu viel.** `@log` bei einem Dekorator ohne Einstellungen, `@repeat(3)` bei einem mit. Bei `@repeat` allein landete deine Funktion im Parameter `times`.
## turn
[en] Write the decorator `double`: it returns twice the result of the function.
[de] Schreib den Dekorator `double`: Er liefert das Doppelte des Ergebnisses der Funktion.
```py starter


@double
def add(a, b):
    return a + b

@double
def price(*, base):
    return base

print(add(2, 3), price(base=7))
```
```py solution needs=def+double,**kwargs
def double(function):
    def wrapper(*args, **kwargs):
        return 2 * function(*args, **kwargs)
    return wrapper

@double
def add(a, b):
    return a + b

@double
def price(*, base):
    return base

print(add(2, 3), price(base=7))
```
## extra | Decorators for signing up | Dekoratoren zum Anmelden
[en] A decorator need not wrap anything. It can simply write the function down in a list. That is how websites with Flask know which function belongs to which address, and how pytest knows its fixtures.
[de] Ein Dekorator muss nichts umhüllen. Er kann die Funktion auch einfach in eine Liste eintragen. So wissen Websites mit Flask, welche Funktion zu welcher Adresse gehört, und so kennt pytest seine Fixtures.
```py run
COMMANDS = {}

def command(name):
    def register(function):
        COMMANDS[name] = function
        return function
    return register

@command("hi")
def say_hi():
    return "Hello!"

@command("bye")
def say_bye():
    return "See you!"

print(sorted(COMMANDS), COMMANDS["bye"]())
```
[en] Several decorators in a stack are applied from the bottom up: the lowest one is closest to the function.
[de] Mehrere Dekoratoren übereinander wirken von unten nach oben: Der unterste sitzt am nächsten an der Funktion.

# context
## why
[en] Whoever opens a door should close it again, even if the house is on fire. In programs, the doors are files, connections and locks. `with` makes sure that nobody forgets.
[de] Wer eine Tür öffnet, sollte sie wieder schließen, sogar wenn es brennt. In Programmen sind die Türen Dateien, Verbindungen und Sperren. `with` sorgt dafür, dass niemand es vergisst.
## lines
```py
from contextlib import contextmanager

@contextmanager
def workshop(name):
    print("lights on in", name)
    try:
        yield name.upper()
    finally:
        print("lights off")

with workshop("guild") as place:
    print("working in", place)
print("done")
```
[en]
- The tool that turns a generator into something for `with`.
- This decorator does the work with `__enter__` and `__exit__`.
- A normal generator with one single `yield`.
- Before the `yield`: opening.
- So that tidying up also happens after an error.
- Here the block of the `with` runs. What you hand out here arrives behind `as`.
- In every case.
- After the `yield`: closing.
- The function begins, up to its `yield`.
- Now the block is at work, the function pauses.
- The block is over, the lights are off already.
[de]
- Das Werkzeug, das aus einem Generator etwas für `with` macht.
- Dieser Dekorator erledigt die Arbeit mit `__enter__` und `__exit__`.
- Ein normaler Generator mit einem einzigen `yield`.
- Vor dem `yield`: aufschließen.
- Damit auch nach einem Fehler aufgeräumt wird.
- Hier läuft der Block des `with`. Was du hier herausgibst, kommt hinter `as` an.
- In jedem Fall.
- Nach dem `yield`: abschließen.
- Die Funktion beginnt, bis zu ihrem `yield`.
- Jetzt arbeitet der Block, die Funktion macht Pause.
- Der Block ist zu Ende, das Licht ist schon aus.
## mistakes
[en] **No try and finally.** If there is an error in the block, the part after the `yield` is never reached, and the light burns all night.
[de] **Ohne try und finally.** Gibt es im Block einen Fehler, wird der Teil nach dem `yield` nie erreicht, und das Licht brennt die ganze Nacht.
```py run
from contextlib import contextmanager

@contextmanager
def workshop():
    print("on")
    yield
    print("off")

try:
    with workshop():
        1 / 0
except ZeroDivisionError:
    print("where is the 'off'?")
```
---
[en] **__enter__ returns nothing.** Then `None` stands behind `as`. Usually, `return self` belongs there.
[de] **__enter__ gibt nichts zurück.** Dann steht hinter `as` nur `None`. Meistens gehört dort `return self` hin.
## turn
[en] Write the class `Tag`, so that the output is `<b>`, `hello`, `</b>`, each in its own line.
[de] Schreib die Klasse `Tag`, damit `<b>`, `hello`, `</b>` herauskommt, jeweils in einer eigenen Zeile.
```py starter
class Tag:
    def __init__(self, name):
        self.name = name


with Tag("b"):
    print("hello")
```
```py solution needs=__enter__,__exit__
class Tag:
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        print(f"<{self.name}>")
        return self

    def __exit__(self, kind, error, trace):
        print(f"</{self.name}>")

with Tag("b"):
    print("hello")
```
## extra | Useful ones from the box | Nützliche aus der Schachtel
[en] `contextlib` and other modules bring some along. `suppress` ignores an error that you expect, and `redirect_stdout` catches everything that is printed:
[de] `contextlib` und andere Module bringen einige mit. `suppress` übergeht einen Fehler, den du erwartest, und `redirect_stdout` fängt alles auf, was ausgegeben wird:
```py run
import io
import tempfile
from contextlib import redirect_stdout, suppress
from pathlib import Path

with suppress(FileNotFoundError):
    Path("not_there.txt").unlink()

out = io.StringIO()
with redirect_stdout(out):
    print("caught")
print(repr(out.getvalue()))

with tempfile.TemporaryDirectory() as folder:
    Path(folder, "a.txt").write_text("x", encoding="utf-8")
print(Path(folder).exists())
```
[en] The temporary folder was deleted by itself at the end. Such folders are perfect for trying things out.
[de] Der temporäre Ordner wurde am Ende von allein gelöscht. Solche Ordner sind perfekt zum Ausprobieren.
