# objects | Objects and classes | Objekte und Klassen | 1
[en]
You have used objects all along: a list has data (its elements) and abilities (`append`, `sort`). Now you build your own kind.

A **class** is the plan. An **object** is a thing built from the plan.
[de]
Objekte benutzt du schon die ganze Zeit: Eine Liste hat Daten (ihre Elemente) und Fähigkeiten (`append`, `sort`). Jetzt baust du deine eigene Art.

Eine **Klasse** ist der Bauplan. Ein **Objekt** ist ein Ding, das danach gebaut wurde.
```py run
class Cup:
    def __init__(self, size):
        self.size = size
        self.content = 0

small = Cup(200)
large = Cup(400)
print(small.size, large.size, small.content)
```
---
[en]
`__init__` runs when an object is created. `self` is the new object, and `self.size` is an **attribute**: a variable that belongs to this object.

`Cup(200)` creates the object and passes 200 on to `size`.
[de]
`__init__` läuft, wenn ein Objekt entsteht. `self` ist das neue Objekt, und `self.size` ist ein **Attribut**: eine Variable, die zu diesem Objekt gehört.

`Cup(200)` erzeugt das Objekt und gibt 200 an `size` weiter.
```py predict
class Cup:
    def __init__(self, size):
        self.size = size

a = Cup(200)
b = Cup(400)
a.size = 250
print(a.size, b.size)
```

# methods | Methods | Methoden | 1
[en]
A **method** is a function inside a class. The first parameter is always `self`. In the call you leave it out: `cup.fill(50)` means `Cup.fill(cup, 50)`.
[de]
Eine **Methode** ist eine Funktion in einer Klasse. Der erste Parameter ist immer `self`. Beim Aufruf lässt du ihn weg: `cup.fill(50)` bedeutet `Cup.fill(cup, 50)`.
```py predict
class Cup:
    def __init__(self, size):
        self.size = size
        self.content = 0

    def fill(self, amount):
        self.content = min(self.size, self.content + amount)

cup = Cup(200)
cup.fill(150)
cup.fill(100)
print(cup.content)
```

# shared | Class or object? | Klasse oder Objekt? | 1
[en]
An attribute directly in the class exists **once** and is shared by all objects. That is good for constants, and a trap for lists:
[de]
Ein Attribut direkt in der Klasse gibt es **einmal**, alle Objekte teilen es. Das ist gut für Konstanten und eine Falle bei Listen:
```py predict
class Order:
    items = []

a = Order()
b = Order()
a.items.append("tea")
print(b.items)
```
[en]
Create lists in `__init__` with `self.items = []`, then every object has its own.
[de]
Leg Listen in `__init__` mit `self.items = []` an, dann hat jedes Objekt seine eigene.

# text | Showing objects | Objekte anzeigen | 1
[en]
`print(cup)` shows something like `<Cup object at 0x7f…>`. `__str__` returns a nice text for users, `__repr__` an exact one for programmers. Methods with double underscores are called by Python itself.
[de]
`print(cup)` zeigt so etwas wie `<Cup object at 0x7f…>`. `__str__` liefert einen schönen Text für Benutzer, `__repr__` einen genauen für Programmierer. Methoden mit doppelten Unterstrichen ruft Python selbst auf.
```py run
class Drink:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __str__(self):
        return f"{self.name} for {self.price / 100:.2f}"

    def __repr__(self):
        return f"Drink({self.name!r}, {self.price})"

tea = Drink("Tea", 180)
print(tea)
print([tea])
```
---
[en]
A name that starts with **one** underscore, such as `self._stock`, is a message to other people: this belongs to the inside, please use the methods instead. Python does not forbid access.
[de]
Ein Name mit **einem** Unterstrich am Anfang, wie `self._stock`, ist eine Nachricht an andere: Das gehört zum Inneren, bitte nimm die Methoden. Verboten wird der Zugriff von Python nicht.

# dataclass | Data classes | Datenklassen | 1
[en]
Many classes mostly hold data. `@dataclass` writes `__init__`, `__repr__` and the comparison `==` for you.
[de]
Viele Klassen halten vor allem Daten. `@dataclass` schreibt dir `__init__`, `__repr__` und den Vergleich `==`.
```py run
from dataclasses import dataclass, field

@dataclass
class Drink:
    name: str
    price: int
    extras: list = field(default_factory=list)

tea = Drink("Tea", 180)
print(tea)
print(tea == Drink("Tea", 180))
```
[en]
For lists, `field(default_factory=list)` makes a new one for every object. That avoids the trap you already know.
[de]
Bei Listen macht `field(default_factory=list)` für jedes Objekt eine neue. Das vermeidet die Falle, die du schon kennst.

# together | Objects inside objects | Objekte in Objekten | 2
[en]
Big things consist of parts. A machine **has a** tank: the tank is an attribute of the machine, and the machine asks the tank to do its job.
[de]
Große Dinge bestehen aus Teilen. Eine Maschine **hat einen** Tank: Der Tank ist ein Attribut der Maschine, und die Maschine bittet den Tank, seine Arbeit zu tun.
```py run
class Tank:
    def __init__(self, amount):
        self.amount = amount

    def take(self, amount):
        if amount > self.amount:
            return False
        self.amount -= amount
        return True

class Machine:
    def __init__(self):
        self.water = Tank(300)

    def brew(self):
        return "coffee" if self.water.take(200) else "no water"

machine = Machine()
print(machine.brew(), "|", machine.brew())
```

# inherit | Inheritance | Vererbung | 2
[en]
Sometimes a thing **is a** special version of another: a milk drink is a drink. The child class gets everything from its parent, adds something, or replaces a method. `super()` calls the parent's version.
[de]
Manchmal **ist** ein Ding eine besondere Art eines anderen: Ein Milchgetränk ist ein Getränk. Die Kindklasse bekommt alles von der Elternklasse, ergänzt etwas oder ersetzt eine Methode. `super()` ruft die Version der Elternklasse auf.
```py predict
class Drink:
    def __init__(self, name):
        self.name = name

    def recipe(self):
        return "water"

class MilkDrink(Drink):
    def recipe(self):
        return super().recipe() + " + milk"

print(Drink("Tea").recipe(), "/", MilkDrink("Latte").recipe())
```
[en]
When in doubt, prefer "has a" to "is a". Deep family trees of classes are hard to change.
[de]
Im Zweifel nimm lieber "hat ein" als "ist ein". Tiefe Stammbäume von Klassen lassen sich schwer ändern.

# raise | Your own errors | Eigene Fehler | 2
[en]
`raise` reports a problem and stops the function at once. The caller decides with `try` what to do. Your own error is a small class that inherits from `Exception`.
[de]
`raise` meldet ein Problem und beendet die Funktion sofort. Der Aufrufer entscheidet mit `try`, was zu tun ist. Dein eigener Fehler ist eine kleine Klasse, die von `Exception` erbt.
```py run
class OutOfStock(Exception):
    """Something is used up."""

def take(stock, amount):
    if amount > stock:
        raise OutOfStock(f"{amount} needed, {stock} left")
    return stock - amount

print(take(100, 30))
try:
    take(20, 30)
except OutOfStock as problem:
    print("Refill please:", problem)
```
[en]
Compared with returning `False`, an error cannot be overlooked by accident.
[de]
Anders als ein zurückgegebenes `False` kann man einen Fehler nicht aus Versehen übersehen.

# enum | Fixed choices: Enum | Feste Auswahl: Enum | 2
[en]
If only a few values are allowed, an `Enum` gives each one a name. A typo becomes an error at once, instead of a wrong text somewhere.
[de]
Sind nur wenige Werte erlaubt, gibt ein `Enum` jedem einen Namen. Ein Tippfehler wird sofort zum Fehler, statt irgendwo ein falscher Text zu sein.
```py run
from enum import Enum

class Size(Enum):
    SMALL = 200
    LARGE = 400

order = Size.SMALL
print(order.name, order.value)
print(order is Size.SMALL)
```

# modules | Several files | Mehrere Dateien | 2
[en]
Split bigger programs into files. Each file is a module that others import:
[de]
Teile größere Programme in Dateien auf. Jede Datei ist ein Modul, das andere importieren:
```py show
# drinks.py
class Drink:
    ...

# machine.py
from drinks import Drink
```
[en]
A folder with modules is a **package**: `from cafe.drinks import Drink`. An `__init__.py` in the folder (it may be empty) marks it as one.

Two files must not import each other: then neither can finish loading. Put the shared part into a third file.
[de]
Ein Ordner mit Modulen ist ein **Paket** (package): `from cafe.drinks import Drink`. Eine `__init__.py` im Ordner (sie darf leer sein) markiert ihn als solches.

Zwei Dateien dürfen sich nicht gegenseitig importieren: Dann wird keine fertig geladen. Leg den gemeinsamen Teil in eine dritte Datei.
---
[en]
One more tip for the café: count money in whole **cents**, as an `int`. You remember `0.1 + 0.2`.
[de]
Noch ein Tipp fürs Café: Zähle Geld in ganzen **Cent**, als `int`. Du erinnerst dich an `0.1 + 0.2`.
```py run
price = 260
print(f"{price / 100:.2f} €")
```
