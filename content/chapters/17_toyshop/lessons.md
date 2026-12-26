# dunder | Special methods | Besondere Methoden
[en]
What does `a + b` do? Python calls `a.__add__(b)`. Every operator and many built-in functions have such a method. If your class has it, your objects join in.
[de]
Was macht `a + b`? Python ruft `a.__add__(b)` auf. Jeder Operator und viele eingebaute Funktionen haben so eine Methode. Hat deine Klasse sie, machen deine Objekte mit.
```py run
class Blocks:
    def __init__(self, count):
        self.count = count

    def __add__(self, other):
        return Blocks(self.count + other.count)

    def __len__(self):
        return self.count

    def __repr__(self):
        return f"Blocks({self.count})"

tower = Blocks(3) + Blocks(4)
print(tower, len(tower))
```
---
[en]
What if somebody adds something that does not fit? Return the special value `NotImplemented`. Python then raises a proper `TypeError`.
[de]
Und wenn jemand etwas Unpassendes addiert? Gib den besonderen Wert `NotImplemented` zurück. Python löst dann einen ordentlichen `TypeError` aus.
```py error
class Blocks:
    def __init__(self, count):
        self.count = count

    def __add__(self, other):
        if not isinstance(other, Blocks):
            return NotImplemented
        return Blocks(self.count + other.count)

Blocks(3) + "tower"
```

# compare | Equal and smaller | Gleich und kleiner
[en]
Without `__eq__`, two objects are only equal if they are the **same** object. With `__lt__` (less than), `sorted`, `min` and `max` work too.
[de]
Ohne `__eq__` sind zwei Objekte nur gleich, wenn sie **dasselbe** Objekt sind. Mit `__lt__` (less than, kleiner als) funktionieren auch `sorted`, `min` und `max`.
```py predict
class Bear:
    def __init__(self, size):
        self.size = size

    def __eq__(self, other):
        return self.size == other.size

    def __lt__(self, other):
        return self.size < other.size

bears = [Bear(30), Bear(10), Bear(20)]
print(Bear(5) == Bear(5), min(bears).size)
```
[en]
`functools.total_ordering` adds `<=`, `>` and `>=` to a class that has `__eq__` and `__lt__`.
[de]
`functools.total_ordering` ergänzt `<=`, `>` und `>=`, wenn eine Klasse `__eq__` und `__lt__` hat.
---
[en]
Sets and dictionaries first sort objects by their **hash**, a number. So equal objects must have the same hash. A class with `__eq__` but without `__hash__` cannot go into a set at all:
[de]
Mengen und Dictionaries ordnen Objekte zuerst nach ihrem **Hash**, einer Zahl. Gleiche Objekte müssen also denselben Hash haben. Eine Klasse mit `__eq__`, aber ohne `__hash__` kann gar nicht in eine Menge:
```py run
class Marble:
    def __init__(self, color):
        self.color = color

    def __eq__(self, other):
        return self.color == other.color

    def __hash__(self):
        return hash(self.color)

print(len({Marble("red"), Marble("red"), Marble("blue")}))
```
[en]
Build the hash from exactly the values that `__eq__` compares, and never change them afterwards.
[de]
Bau den Hash genau aus den Werten, die `__eq__` vergleicht, und ändere sie danach nie mehr.

# container | Your own container | Ein eigener Behälter
[en]
`__iter__` makes a `for` loop possible. A generator is the easiest way. `__contains__` answers `in`.
[de]
`__iter__` macht eine `for`-Schleife möglich. Am einfachsten geht das mit einem Generator. `__contains__` beantwortet `in`.
```py run
class ToyBox:
    def __init__(self, *toys):
        self.toys = toys

    def __iter__(self):
        for toy in self.toys:
            yield toy.title()

    def __contains__(self, toy):
        return toy.lower() in self.toys

box = ToyBox("car", "ball")
print(list(box), "BALL" in box)
```

# property | Calculated attributes | Berechnete Attribute
[en]
`@property` lets a method look like an attribute: no brackets in the call. Without a setter it can only be read.
[de]
Mit `@property` sieht eine Methode wie ein Attribut aus: Beim Lesen braucht es keine Klammern. Ohne Setter kann man sie nur lesen.
```py error
class Box:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    @property
    def area(self):
        return self.width * self.height

box = Box(4, 5)
print(box.area)
box.area = 7
```

# factory | classmethod and staticmethod | classmethod und staticmethod
[en]
A `@classmethod` gets the **class** as its first argument. It is often a second way to create an object. A `@staticmethod` gets neither object nor class: a normal function that simply lives in the class.
[de]
Eine `@classmethod` bekommt als erstes Argument die **Klasse**. Oft ist sie ein zweiter Weg, ein Objekt zu erzeugen. Eine `@staticmethod` bekommt weder Objekt noch Klasse: eine normale Funktion, die nur in der Klasse wohnt.
```py run
class Train:
    def __init__(self, wagons):
        self.wagons = wagons

    @classmethod
    def from_text(cls, text):
        return cls(text.split("-"))

    @staticmethod
    def is_valid(text):
        return "--" not in text

print(Train.from_text("engine-coal-mail").wagons)
print(Train.is_valid("engine--mail"))
```

# interfaces | Interfaces | Schnittstellen
[en]
Python usually does not ask "what are you?", but "can you do it?". That is **duck typing**. A `Protocol` writes such an ability down, and a type checker verifies it.
[de]
Python fragt meistens nicht "Was bist du?", sondern "Kannst du das?". Das ist **Duck Typing**. Ein `Protocol` schreibt so eine Fähigkeit auf, und ein Typprüfer kontrolliert sie.
```py run
from typing import Protocol

class Noisy(Protocol):
    def sound(self) -> str: ...

class Duck:
    def sound(self) -> str:
        return "quack"

def play(toy: Noisy) -> None:
    print(toy.sound())

play(Duck())
```
[en]
`Duck` does not have to mention `Noisy` anywhere. In a terminal, `python -m pip install mypy` and `mypy toys.py` check all type hints.
[de]
`Duck` muss `Noisy` nirgends erwähnen. Im Terminal prüfen `python -m pip install mypy` und `mypy toys.py` alle Typhinweise.
---
[en]
An **abstract base class** is stricter: a child has to fill in every abstract method, otherwise no object can be created.
[de]
Eine **abstrakte Basisklasse** ist strenger: Ein Kind muss jede abstrakte Methode ausfüllen, sonst lässt sich kein Objekt erzeugen.
```py error
from abc import ABC, abstractmethod

class Toy(ABC):
    @abstractmethod
    def play(self):
        ...

class Robot(Toy):
    pass

Robot()
```

# sum | sum() and your objects | sum() und deine Objekte
[en]
`sum()` starts with the number `0`. For your own objects, `0 + toy` usually fails, so give it a starting value of your own.
[de]
`sum()` beginnt mit der Zahl `0`. Bei eigenen Objekten scheitert `0 + objekt` meistens. Gib deshalb einen eigenen Startwert an.
```py run
class Blocks:
    def __init__(self, count):
        self.count = count

    def __add__(self, other):
        if not isinstance(other, Blocks):
            return NotImplemented
        return Blocks(self.count + other.count)

towers = [Blocks(2), Blocks(5)]
try:
    sum(towers)
except TypeError as error:
    print("TypeError:", error)
print(sum(towers, start=Blocks(0)).count)
```
