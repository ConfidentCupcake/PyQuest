# dunder
## why
[en] Two boxes of bricks tipped together make a bigger box. Every child understands that at once. If your class knows `+`, your code reads just as naturally: `red + blue`.
[de] Zwei Kisten Bausteine zusammengekippt ergeben eine größere Kiste. Das versteht jedes Kind sofort. Kennt deine Klasse `+`, liest sich dein Code genauso natürlich: `red + blue`.
## lines
```py
class Score:
    def __init__(self, points):
        self.points = points

    def __add__(self, other):
        return Score(self.points + other.points)

    def __bool__(self):
        return self.points > 0

    def __repr__(self):
        return f"Score({self.points})"

both = Score(3) + Score(4)
print(both, bool(Score(0)))
```
[en]
- A score that can be added.
- It is created with a number.
- And remembers it.
- `a + b` means: `a.__add__(b)`. So `self` is the left side.
- A **new** object. The two old ones stay as they are.
- Asked for by `if score:` and `bool(score)`.
- A score of 0 counts as "nothing".
- For the output, so that we can see something.
- Best in the form in which it could be created again.
- Here `__add__` runs with `self` = 3 and `other` = 4.
- `print` asks for the text, `bool` for yes or no.
[de]
- Ein Punktestand, den man addieren kann.
- Er entsteht aus einer Zahl.
- Und merkt sie sich.
- `a + b` heißt: `a.__add__(b)`. `self` ist also die linke Seite.
- Ein **neues** Objekt. Die beiden alten bleiben, wie sie sind.
- Wird von `if score:` und `bool(score)` gefragt.
- Ein Punktestand von 0 zählt als "nichts".
- Für die Ausgabe, damit wir etwas sehen.
- Am besten so, dass man es damit wieder erzeugen könnte.
- Hier läuft `__add__` mit `self` = 3 und `other` = 4.
- `print` fragt nach dem Text, `bool` nach Ja oder Nein.
## mistakes
[en] **Changing instead of creating.** If `__add__` changes `self`, then `a + b` alters `a`. Nobody expects that: after `3 + 4`, the 3 is still a 3.
[de] **Ändern statt neu bauen.** Ändert `__add__` das `self`, dann verändert `a + b` das `a`. Das erwartet niemand: Nach `3 + 4` ist die 3 immer noch eine 3.
```py run
class Box:
    def __init__(self, n):
        self.n = n

    def __add__(self, other):
        self.n += other.n
        return self

a = Box(1)
total = a + Box(5)
print(total.n, a.n)
```
## turn
[en] Teach `Money` to multiply: `Money(250) * 3` should give `Money(750)`.
[de] Bring `Money` das Malnehmen bei: `Money(250) * 3` soll `Money(750)` ergeben.
```py starter
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __repr__(self):
        return f"Money({self.cents})"


price = Money(250)
print(price * 3, price)
```
```py solution needs=__mul__
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __repr__(self):
        return f"Money({self.cents})"

    def __mul__(self, times):
        return Money(self.cents * times)

price = Money(250)
print(price * 3, price)
```
## extra | The other way round | Andersherum
[en] `Money(250) * 3` works, but `3 * Money(250)`? Python first asks the 3, and it does not know `Money`. Then it asks the right side for `__rmul__`. For each sign there is such a version with an `r`.
[de] `Money(250) * 3` klappt, aber `3 * Money(250)`? Python fragt zuerst die 3, und die kennt `Money` nicht. Dann fragt es die rechte Seite nach `__rmul__`. Für jedes Zeichen gibt es so eine Fassung mit `r`.
```py run
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __mul__(self, times):
        return Money(self.cents * times)

    __rmul__ = __mul__

print((3 * Money(250)).cents)
```
[en] A piece of advice: only use signs whose meaning is obvious. `path / "file"` works because it looks like a path. `customer + bill` is a riddle, and a method with a good name is better.
[de] Ein Rat: Benutze nur Zeichen, deren Bedeutung sofort klar ist. `pfad / "datei"` klappt gut, weil es wie ein Pfad aussieht. `kunde + rechnung` ist ein Rätsel, und eine Methode mit gutem Namen ist besser.

# compare
## why
[en] Are two teddy bears equal? The same one? The same size? The same colour? Python cannot know what counts for you. You decide it, in `__eq__`.
[de] Sind zwei Teddys gleich? Derselbe? Gleich groß? Gleiche Farbe? Python kann nicht wissen, was für dich zählt. Du legst es fest, in `__eq__`.
## lines
```py
class Card:
    def __init__(self, name, value):
        self.name, self.value = name, value

    def __eq__(self, other):
        return self.value == other.value

    def __lt__(self, other):
        return self.value < other.value

hand = [Card("king", 4), Card("ace", 11), Card("jack", 2)]
print([card.name for card in sorted(hand)])
print(max(hand).name, Card("a", 4) == Card("b", 4))
```
[en]
- A playing card.
- With a name and a value.
- Both are stored.
- `==` asks this method.
- Here, only the value counts, not the name.
- "less than": the sign `<`.
- With this one method, sorting works.
- Three cards in no order.
- `sorted` only ever asks: is this one smaller than that one?
- `max` uses the same question. And two cards of the same value are "equal" for us.
[de]
- Eine Spielkarte.
- Mit Namen und Wert.
- Beides wird gespeichert.
- `==` fragt diese Methode.
- Hier zählt nur der Wert, nicht der Name.
- "less than": das Zeichen `<`.
- Mit dieser einen Methode klappt das Sortieren.
- Drei Karten durcheinander.
- `sorted` fragt immer nur: Ist diese hier kleiner als jene?
- `max` nutzt dieselbe Frage. Und zwei Karten mit gleichem Wert sind für uns "gleich".
## mistakes
[en] **No hash any more.** As soon as a class has its own `__eq__`, Python takes its hash away.
[de] **Kein Hash mehr.** Sobald eine Klasse ein eigenes `__eq__` hat, nimmt Python ihr den Hash weg.
```py error
class Marble:
    def __init__(self, color):
        self.color = color

    def __eq__(self, other):
        return self.color == other.color

print({Marble("red")})
```
---
[en] **Comparing with something foreign.** `Marble("red") == 5` crashes with an `AttributeError`, because 5 has no colour. Check first and return `NotImplemented`, then the answer is simply `False`.
[de] **Mit etwas Fremdem vergleichen.** `Marble("red") == 5` stürzt mit einem `AttributeError` ab, denn 5 hat keine Farbe. Prüfe zuerst und gib `NotImplemented` zurück, dann ist die Antwort einfach `False`.
```py show
def __eq__(self, other):
    if not isinstance(other, Marble):
        return NotImplemented
    return self.color == other.color
```
## turn
[en] Sort the toys by price. Give `Toy` the method that `sorted` needs.
[de] Sortiere das Spielzeug nach Preis. Gib `Toy` die Methode, die `sorted` braucht.
```py starter
class Toy:
    def __init__(self, name, price):
        self.name = name
        self.price = price


toys = [Toy("train", 90), Toy("ball", 5), Toy("kite", 20)]
for toy in sorted(toys):
    print(toy.name)
```
```py solution needs=__lt__
class Toy:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __lt__(self, other):
        return self.price < other.price

toys = [Toy("train", 90), Toy("ball", 5), Toy("kite", 20)]
for toy in sorted(toys):
    print(toy.name)
```
## extra | How a hash is used | Wozu der Hash dient
[en] A set has drawers. The hash tells it which drawer an object belongs in, and only in there does it compare with `==`. So two rules follow:

- Equal objects need the same hash, otherwise they are searched for in different drawers.
- The hash must not change, otherwise the object lies in the wrong drawer and is never found again.
[de] Ein Set hat Schubladen. Der Hash sagt, in welche ein Objekt gehört, und nur darin wird mit `==` verglichen. Daraus folgen zwei Regeln:

- Gleiche Objekte brauchen denselben Hash, sonst sucht man sie in verschiedenen Schubladen.
- Der Hash darf sich nicht ändern, sonst liegt das Objekt in der falschen Schublade und wird nie wiedergefunden.
```py run
class Marble:
    def __init__(self, color):
        self.color = color

    def __eq__(self, other):
        return self.color == other.color

    def __hash__(self):
        return hash(self.color)

marble = Marble("red")
bag = {marble}
marble.color = "blue"
print(marble in bag, len(bag))
```
[en] It is in there and still cannot be found! `@dataclass(frozen=True)` protects you from that.
[de] Sie liegt darin und ist trotzdem nicht zu finden! `@dataclass(frozen=True)` schützt dich davor.

# container
## why
[en] A toy box should behave like a box: you want to look through it, count what is in it, and ask whether the red car is there. If your class answers these three questions, everybody can use it at once.
[de] Eine Spielzeugkiste soll sich wie eine Kiste verhalten: Du willst sie durchsehen, zählen, was darin ist, und fragen, ob das rote Auto dabei ist. Beantwortet deine Klasse diese drei Fragen, kann jeder sie sofort benutzen.
## lines
```py
class Shelf:
    def __init__(self, *toys):
        self.toys = list(toys)

    def __len__(self):
        return len(self.toys)

    def __getitem__(self, place):
        return self.toys[place]

    def __iter__(self):
        yield from sorted(self.toys)

shelf = Shelf("train", "ball", "kite")
print(len(shelf), shelf[0], shelf[-1])
print(list(shelf), "ball" in shelf)
```
[en]
- A shelf with toys.
- Any number of them.
- We keep them in an ordinary list.
- `len(shelf)` asks here.
- We simply pass the question on to the list.
- `shelf[0]` asks here, `place` is what stands in the brackets.
- The list can also do -1 and slices, so our shelf can, too.
- `for`, `list` and `sorted` ask here.
- A generator is enough. We decide the order ourselves: by the alphabet.
- Three toys.
- The number, and first and last in the order in which they were put in.
- In the loop they are sorted. `in` works as well: without `__contains__`, Python looks through everything.
[de]
- Ein Regal mit Spielzeug.
- Beliebig viel davon.
- Wir verwahren es in einer gewöhnlichen Liste.
- `len(shelf)` fragt hier.
- Wir reichen die Frage einfach an die Liste weiter.
- `shelf[0]` fragt hier, `place` ist das, was in den Klammern steht.
- Die Liste kann auch -1 und Slices, also kann unser Regal das auch.
- `for`, `list` und `sorted` fragen hier.
- Ein Generator genügt. Die Reihenfolge bestimmen wir selbst: nach dem Alphabet.
- Drei Spielzeuge.
- Die Anzahl und das erste und letzte in der Reihenfolge des Einräumens.
- In der Schleife sind sie sortiert. Auch `in` klappt: Ohne `__contains__` sieht Python alles durch.
## mistakes
[en] **__iter__ returns a list.** It has to be an iterator. Either write `yield`, or `return iter(self.toys)`.
[de] **__iter__ gibt eine Liste zurück.** Es muss ein Iterator sein. Schreib entweder `yield` oder `return iter(self.toys)`.
```py error
class Shelf:
    def __iter__(self):
        return ["ball", "kite"]

for toy in Shelf():
    print(toy)
```
## turn
[en] Make `Countdown` usable in a `for` loop: `Countdown(3)` gives 3, 2, 1.
[de] Mach `Countdown` in einer `for`-Schleife benutzbar: `Countdown(3)` liefert 3, 2, 1.
```py starter
class Countdown:
    def __init__(self, start):
        self.start = start


count = Countdown(3)
print(list(count))
print(list(count))
```
```py solution needs=__iter__
class Countdown:
    def __init__(self, start):
        self.start = start

    def __iter__(self):
        yield from range(self.start, 0, -1)

count = Countdown(3)
print(list(count))
print(list(count))
```
## extra | An empty shelf is false | Ein leeres Regal ist falsch
[en] If a class has `__len__` but no `__bool__`, then an empty object counts as false. That is practical, but also a trap: `if shelf:` does not ask whether there **is** a shelf, but whether something is on it.
[de] Hat eine Klasse `__len__`, aber kein `__bool__`, zählt ein leeres Objekt als falsch. Das ist praktisch, aber auch eine Falle: `if shelf:` fragt nicht, ob es ein Regal **gibt**, sondern ob etwas darauf steht.
```py run
class Shelf:
    def __init__(self, *toys):
        self.toys = toys

    def __len__(self):
        return len(self.toys)

def describe(shelf=None):
    if shelf:
        return "something on it"
    if shelf is not None:
        return "a shelf, but empty"
    return "no shelf"

print(describe(Shelf("ball")))
print(describe(Shelf()), "|", describe())
```

# property
## why
[en] The area of a box follows from its width and height. If you store it as well, sooner or later the numbers do not fit together. Better to work it out fresh each time, but without anybody noticing.
[de] Die Fläche einer Kiste ergibt sich aus Breite und Höhe. Speicherst du sie zusätzlich, passen die Zahlen früher oder später nicht mehr zusammen. Besser rechnet man sie jedes Mal frisch aus, ohne dass es jemand merkt.
## lines
```py
class Toy:
    def __init__(self, price):
        self.price = price

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        self._price = max(0, value)

car = Toy(-5)
car.price += 30
print(car.price)
```
[en]
- A toy with a price that is never negative.
- It is created as usual.
- This is not a simple attribute any more: the setter below is called here.
- From here on, `price` is a property.
- Called when somebody **reads** `car.price`.
- The real value lies in `_price`. The underscore says: private.
- The second half, for **writing**.
- `value` is what stands on the right of the `=`.
- The rule is in one single place, and nobody gets past it.
- Even in `__init__`, -5 becomes 0.
- Reading (0), adding 30, writing: both halves are used.
- It looks as simple as ever.
[de]
- Ein Spielzeug mit einem Preis, der nie negativ ist.
- Es entsteht wie gewohnt.
- Das ist kein einfaches Attribut mehr: Hier wird der Setter weiter unten aufgerufen.
- Ab hier ist `price` eine Property.
- Wird aufgerufen, wenn jemand `car.price` **liest**.
- Der echte Wert liegt in `_price`. Der Unterstrich sagt: privat.
- Die zweite Hälfte, fürs **Schreiben**.
- `value` ist das, was rechts vom `=` steht.
- Die Regel steht an einer einzigen Stelle, und niemand kommt daran vorbei.
- Schon in `__init__` wird aus -5 eine 0.
- Lesen (0), 30 dazu, schreiben: Beide Hälften werden benutzt.
- Es sieht so einfach aus wie immer.
## mistakes
[en] **The same name inside.** The property reads itself, again and again.
[de] **Innen derselbe Name.** Die Property liest sich selbst, immer wieder.
```py error
class Toy:
    @property
    def price(self):
        return self.price

print(Toy().price)
```
[en] Inside you need another name: `self._price`.
[de] Innen brauchst du einen anderen Namen: `self._price`.
---
[en] **Brackets behind it.** `box.area()` first reads the number 20, and then tries to call it: "'int' object is not callable".
[de] **Klammern dahinter.** `box.area()` liest erst die Zahl 20 und will sie dann aufrufen: "'int' object is not callable".
## turn
[en] Give `Train` a property `length`: 10 for the engine plus 5 for each wagon.
[de] Gib `Train` eine Property `length`: 10 für die Lok plus 5 für jeden Wagen.
```py starter
class Train:
    def __init__(self, wagons):
        self.wagons = wagons


train = Train(4)
print(train.length)
train.wagons = 1
print(train.length)
```
```py solution needs=@property
class Train:
    def __init__(self, wagons):
        self.wagons = wagons

    @property
    def length(self):
        return 10 + 5 * self.wagons

train = Train(4)
print(train.length)
train.wagons = 1
print(train.length)
```
## extra | First simple, then clever | Erst einfach, dann schlau
[en] In some languages you write methods such as `get_price` and `set_price` for everything, just in case. In Python you begin with an ordinary attribute. If a rule is needed later, turn it into a property, and no other line in the program has to change.

If the calculation is expensive, `cached_property` remembers the result:
[de] In manchen Sprachen schreibt man vorsorglich für alles Methoden wie `get_price` und `set_price`. In Python beginnst du mit einem gewöhnlichen Attribut. Braucht es später eine Regel, machst du eine Property daraus, und keine andere Zeile im Programm muss sich ändern.

Ist die Berechnung teuer, merkt sich `cached_property` das Ergebnis:
```py run
from functools import cached_property

class Puzzle:
    @cached_property
    def solution(self):
        print("thinking...")
        return 42

puzzle = Puzzle()
print(puzzle.solution, puzzle.solution)
```
[en] It thought only once. But then the result does not notice if something changes.
[de] Nachgedacht hat es nur einmal. Dafür bemerkt das Ergebnis dann nicht, wenn sich etwas ändert.

# factory
## why
[en] You can build a train from wagons, from a text or from a saved file. All three ways should end in the same finished train. Every way gets its own door with a clear name.
[de] Einen Zug kannst du aus Wagen bauen, aus einem Text oder aus einer gespeicherten Datei. Alle drei Wege sollen beim selben fertigen Zug enden. Jeder Weg bekommt seine eigene Tür mit einem klaren Namen.
## lines
```py
class Clock:
    def __init__(self, minutes):
        self.minutes = minutes

    @classmethod
    def from_text(cls, text):
        hours, minutes = text.split(":")
        return cls(int(hours) * 60 + int(minutes))

    @staticmethod
    def is_valid(text):
        return text.count(":") == 1

if Clock.is_valid("1:30"):
    print(Clock.from_text("1:30").minutes)
```
[en]
- A clock that counts in minutes.
- The main door is simple.
- It only stores.
- The next method belongs to the class.
- `cls` is the class itself, here `Clock`. Python fills it in.
- The effort of reading the text is in here.
- `cls(...)` calls the main door.
- The next one needs neither the object nor the class.
- So there is no `self` and no `cls`.
- It could also stand outside, but thematically it belongs here.
- Called on the class, no object is needed.
- A new object by the side door.
[de]
- Eine Uhr, die in Minuten zählt.
- Die Haupttür ist einfach.
- Sie speichert nur.
- Die nächste Methode gehört zur Klasse.
- `cls` ist die Klasse selbst, hier `Clock`. Python ergänzt sie.
- Die Mühe mit dem Lesen des Textes steckt hier.
- `cls(...)` geht durch die Haupttür.
- Die nächste braucht weder das Objekt noch die Klasse.
- Darum gibt es kein `self` und kein `cls`.
- Sie könnte auch draußen stehen, gehört aber vom Thema her hierher.
- Aufruf an der Klasse, ein Objekt ist nicht nötig.
- Ein neues Objekt durch die Nebentür.
## mistakes
[en] **The name of the class instead of cls.** Then a child class gets objects of its parent.
[de] **Der Klassenname statt cls.** Dann bekommt eine Kindklasse Objekte ihrer Eltern.
```py run
class Toy:
    @classmethod
    def make(cls):
        return Toy()

    @classmethod
    def build(cls):
        return cls()

class Robot(Toy): ...

print(type(Robot.make()).__name__, type(Robot.build()).__name__)
```
## turn
[en] Give `Point` a second door: `Point.from_text("3,4")` creates the point with x = 3 and y = 4.
[de] Gib `Point` eine zweite Tür: `Point.from_text("3,4")` erzeugt den Punkt mit x = 3 und y = 4.
```py starter
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


point = Point.from_text("3,4")
print(point.x + point.y)
```
```py solution needs=@classmethod
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    @classmethod
    def from_text(cls, text):
        x, y = text.split(",")
        return cls(int(x), int(y))

point = Point.from_text("3,4")
print(point.x + point.y)
```
## extra | Which kind of method? | Welche Art von Methode?
[en] Ask yourself what the method needs:

- something of **one object**: a normal method with `self`
- only the **class**, usually to build an object: `@classmethod`
- **neither** of them: a function outside the class, or `@staticmethod`

In Python itself you find many side doors: `dict.fromkeys`, `date.today`, `date.fromisoformat`, `int.from_bytes`, `Path.home`, `Path.cwd`.
[de] Frag dich, was die Methode braucht:

- etwas von **einem Objekt**: eine normale Methode mit `self`
- nur die **Klasse**, meist um ein Objekt zu bauen: `@classmethod`
- **nichts** von beidem: eine Funktion außerhalb der Klasse oder `@staticmethod`

In Python selbst findest du viele Nebentüren: `dict.fromkeys`, `date.today`, `date.fromisoformat`, `int.from_bytes`, `Path.home`, `Path.cwd`.
```py run
from datetime import date

class Holiday(date):
    def label(self):
        return f"holiday on {self:%d.%m.}"

print(Holiday.fromisoformat("2026-12-25").label())
```
[en] `fromisoformat` uses `cls`, and so it builds a `Holiday` here and not a plain `date`.
[de] `fromisoformat` benutzt `cls`, darum baut es hier einen `Holiday` und kein einfaches `date`.

# interfaces
## why
[en] A socket does not ask whether a lamp or a radio is coming. It only asks: does the plug fit? An interface is the shape of the plug. Whatever has it may join in.
[de] Eine Steckdose fragt nicht, ob eine Lampe oder ein Radio kommt. Sie fragt nur: Passt der Stecker? Ein Interface ist die Form des Steckers. Was sie hat, darf mitmachen.
## lines
```py
from abc import ABC, abstractmethod

class Toy(ABC):
    @abstractmethod
    def play(self):
        ...

    def demo(self):
        return f"Look: {self.play()}"

class Drum(Toy):
    def play(self):
        return "boom"

print(Drum().demo())
```
[en]
- The tools for abstract classes.
- From now on, no object can be made of `Toy` itself.
- A gap that every child has to fill.
- Only the name and the parameters are fixed.
- Three dots: nothing here.
- An abstract class may also have finished methods.
- They can rely on every child having `play`.
- A child.
- It fills the gap, so objects are allowed.
- With its own sound.
- `demo` comes from the parent, `play` from the child.
[de]
- Die Werkzeuge für abstrakte Klassen.
- Ab jetzt lässt sich von `Toy` selbst kein Objekt bauen.
- Eine Lücke, die jedes Kind füllen muss.
- Nur Name und Parameter stehen fest.
- Drei Punkte: Hier ist nichts.
- Eine abstrakte Klasse darf auch fertige Methoden haben.
- Sie können sich darauf verlassen, dass jedes Kind `play` hat.
- Ein Kind.
- Es füllt die Lücke, also sind Objekte erlaubt.
- Mit seinem eigenen Klang.
- `demo` kommt von den Eltern, `play` vom Kind.
## mistakes
[en] **Expecting Python to check a Protocol.** Type hints are not checked when the program runs. Only a tool such as mypy reports the mistake.
[de] **Glauben, Python prüfe ein Protocol.** Type Hints werden beim Ausführen nicht geprüft. Erst ein Werkzeug wie mypy meldet den Fehler.
```py run
from typing import Protocol

class Noisy(Protocol):
    def sound(self) -> str: ...

def play(toy: Noisy) -> None:
    print("playing with", toy)

play(42)
```
---
[en] **Asking for the type too often.** `if isinstance(toy, Duck) ... elif isinstance(toy, Car) ...` has to be extended for each new toy. If every toy has its own `sound()`, one line is enough: `toy.sound()`.
[de] **Zu oft nach dem Typ fragen.** `if isinstance(toy, Duck) ... elif isinstance(toy, Car) ...` muss bei jedem neuen Spielzeug wachsen. Hat jedes Spielzeug sein eigenes `sound()`, genügt eine Zeile: `toy.sound()`.
## turn
[en] `orchestra` works with everything that has a method `sound`. Write a class `Bell` that fits in and says `ding`.
[de] `orchestra` arbeitet mit allem, was eine Methode `sound` hat. Schreib eine Klasse `Bell`, die dazu passt und `ding` sagt.
```py starter
class Drum:
    def sound(self):
        return "boom"


def orchestra(players):
    return " ".join(player.sound() for player in players)

print(orchestra([Drum(), Bell(), Drum()]))
```
```py solution needs=class+Bell
class Drum:
    def sound(self):
        return "boom"

class Bell:
    def sound(self):
        return "ding"

def orchestra(players):
    return " ".join(player.sound() for player in players)

print(orchestra([Drum(), Bell(), Drum()]))
```
## extra | Protocol or ABC? | Protocol oder ABC?
[en] - **Protocol:** you describe what you **need**. The classes do not have to know about it, even those of other people.
- **ABC:** you want a real family, with common finished methods and a check when an object is created.

Python has a lot of such interfaces itself. The module `collections.abc` names them, and `isinstance` can ask for them:
[de] - **Protocol:** Du beschreibst, was du **brauchst**. Die Klassen müssen davon nichts wissen, auch nicht die von anderen Leuten.
- **ABC:** Du willst eine echte Familie mit gemeinsamen fertigen Methoden und einer Prüfung beim Erzeugen.

Python hat selbst viele solcher Interfaces. Das Modul `collections.abc` nennt sie beim Namen, und `isinstance` kann danach fragen:
```py run
from collections.abc import Callable, Iterable, Sized

class Shelf:
    def __len__(self):
        return 3

print(isinstance(Shelf(), Sized), isinstance(Shelf(), Iterable))
print(isinstance(print, Callable), isinstance("abc", Iterable))
```

# sum
## why
[en] You have taught your objects `+`, and now `sum()` fails. That looks unfair, but it has a simple reason, and once you know it, you understand many other functions better as well.
[de] Du hast deinen Objekten `+` beigebracht, und jetzt scheitert `sum()`. Das wirkt unfair, hat aber einen einfachen Grund, und wenn du ihn kennst, verstehst du auch viele andere Funktionen besser.
## lines
```py
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __add__(self, other):
        return Money(self.cents + other.cents)

def my_sum(items, start):
    total = start
    for item in items:
        total = total + item
    return total

purse = [Money(5), Money(20)]
print(my_sum(purse, Money(0)).cents)
```
[en]
- An amount of money.
- With cents.
- They are stored.
- It can be added.
- The result is money again.
- This is how `sum` works inside.
- This is the point: what do we begin with? Python's `sum` takes 0.
- One element after the other.
- In the first round: start value plus first element.
- The result.
- Two coins.
- An empty purse as the start, and everything fits together.
[de]
- Ein Geldbetrag.
- Mit Cent.
- Sie werden gespeichert.
- Man kann ihn addieren.
- Das Ergebnis ist wieder Geld.
- So arbeitet `sum` innen.
- Das ist der Punkt: Womit fangen wir an? Pythons `sum` nimmt 0.
- Ein Element nach dem anderen.
- In der ersten Runde: Startwert plus erstes Element.
- Das Ergebnis.
- Zwei Münzen.
- Ein leeres Portemonnaie als Start, und alles passt zusammen.
## mistakes
[en] **Joining texts with sum.** Even with a start value, Python refuses, because `join` is much faster.
[de] **Texte mit sum verbinden.** Selbst mit Startwert lehnt Python ab, weil `join` viel schneller ist.
```py error
print(sum(["a", "b"], start=""))
```
---
[en] **Joining lists with sum.** It works, but each round copies the whole list again. With long lists that gets very slow. Better: a comprehension or `itertools.chain`.
[de] **Listen mit sum verbinden.** Es geht, aber jede Runde kopiert die ganze Liste neu. Bei langen Listen wird das sehr langsam. Besser: eine Comprehension oder `itertools.chain`.
```py run
from itertools import chain
rows = [[1, 2], [3], [4, 5]]
print(sum(rows, start=[]))
print(list(chain.from_iterable(rows)))
```
## turn
[en] Print the total of all points with `sum` and a suitable start value.
[de] Gib mit `sum` und einem passenden Startwert die Gesamtzahl aller Punkte aus.
```py starter
class Score:
    def __init__(self, points):
        self.points = points

    def __add__(self, other):
        return Score(self.points + other.points)

games = [Score(3), Score(10), Score(4)]

```
```py solution needs=sum(
class Score:
    def __init__(self, points):
        self.points = points

    def __add__(self, other):
        return Score(self.points + other.points)

games = [Score(3), Score(10), Score(4)]
print(sum(games, start=Score(0)).points)
```
## extra | The general tool: reduce | Das allgemeine Werkzeug: reduce
[en] "Take a start value and combine it with one element after the other" works with any rule, not only with `+`. The general form is called `reduce`.
[de] "Nimm einen Startwert und verbinde ihn mit einem Element nach dem anderen" geht mit jeder Regel, nicht nur mit `+`. Die allgemeine Form heißt `reduce`.
```py run
import math
from functools import reduce

numbers = [2, 3, 7]
print(reduce(lambda total, n: total * n, numbers, 1))
print(math.prod(numbers))
print(reduce(lambda a, b: a if len(a) >= len(b) else b, ["car", "train", "kite"]))
```
[en] For everyday things, there is usually something ready-made that is easier to read: `sum`, `max`, `math.prod`, `any`. And with `__radd__`, your objects can also cope with the 0 at the beginning.
[de] Für Alltägliches gibt es meist etwas Fertiges, das leichter zu lesen ist: `sum`, `max`, `math.prod`, `any`. Und mit `__radd__` kommen deine Objekte auch mit der 0 am Anfang zurecht.
```py run
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __add__(self, other):
        return Money(self.cents + other.cents)

    def __radd__(self, other):
        return self if other == 0 else NotImplemented

print(sum([Money(5), Money(20)]).cents)
```
