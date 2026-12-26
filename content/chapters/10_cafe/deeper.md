# objects
## why
[en] A café has twenty cups, each with its own size and its own content. With loose variables that becomes a mess. An object keeps together what belongs together: the data of one cup.
[de] Ein Café hat zwanzig Tassen, jede mit eigener Größe und eigenem Inhalt. Mit losen Variablen wird das ein Durcheinander. Ein Objekt hält zusammen, was zusammengehört: die Daten einer Tasse.
## lines
```py
class Guest:
    def __init__(self, name):
        self.name = name
        self.bill = 0

ann = Guest("Ann")
ben = Guest("Ben")
ann.bill += 250
print(ann.name, ann.bill)
print(ben.name, ben.bill)
```
[en]
- The plan. No guest exists yet.
- Runs at every `Guest(...)`. `self` is the guest that is being created.
- The value from the call becomes an attribute of this guest.
- Every guest starts with an empty bill.
- The first object. `"Ann"` goes to `name`.
- A second one from the same plan.
- Change only Ann's bill.
- Ann owes 2.50.
- Ben's bill is untouched, because it belongs to another object.
[de]
- Der Bauplan. Noch gibt es keinen Gast.
- Läuft bei jedem `Guest(...)`. `self` ist der Gast, der gerade entsteht.
- Der Wert aus dem Aufruf wird ein Attribut dieses Gastes.
- Jeder Gast beginnt mit leerer Rechnung.
- Das erste Objekt. `"Ann"` geht an `name`.
- Ein zweites nach demselben Plan.
- Ändere nur Anns Rechnung.
- Ann muss 2.50 zahlen.
- Bens Rechnung ist unberührt, denn sie gehört zu einem anderen Objekt.
## mistakes
[en] **self. is forgotten.** Then `name` is only a local variable and gone after `__init__`.
[de] **self. ist vergessen.** Dann ist `name` nur eine lokale Variable und nach `__init__` verschwunden.
```py error
class Guest:
    def __init__(self, name):
        name = name

print(Guest("Ann").name)
```
---
[en] **A typing mistake in __init__.** There are two underscores on each side. Otherwise Python never calls it.
[de] **Ein Tippfehler in __init__.** Auf jeder Seite stehen zwei Unterstriche. Sonst ruft Python es nie auf.
```py error
class Guest:
    def _init_(self, name):
        self.name = name

Guest("Ann")
```
## turn
[en] Write a class `Cake` with the attributes `kind` and `pieces`. A new cake always has 12 pieces.
[de] Schreib eine Klasse `Cake` mit den Attributen `kind` und `pieces`. Ein neuer Kuchen hat immer 12 Stücke.
```py starter


cake = Cake("apple")
cake.pieces -= 1
print(cake.kind, cake.pieces)
```
```py solution needs=class+Cake,self
class Cake:
    def __init__(self, kind):
        self.kind = kind
        self.pieces = 12

cake = Cake("apple")
cake.pieces -= 1
print(cake.kind, cake.pieces)
```
## extra | Everything is an object | Alles ist ein Objekt
[en] In Python, every value is an object, even a number and a function. All of them have a class, and `type()` names it.
[de] In Python ist jeder Wert ein Objekt, sogar eine Zahl und eine Funktion. Alle haben eine Klasse, und `type()` nennt sie.
```py run
print((5).bit_length())
print("hi".__class__, len.__class__)

class Cup:
    pass

cup = Cup()
cup.color = "blue"
print(vars(cup))
```
[en] `vars()` shows the secret: the attributes of an object are stored in a dictionary. That is why you can add a new one at any time, even by a typing mistake. So create all attributes in `__init__`, and everybody knows what there is.
[de] `vars()` verrät das Geheimnis: Die Attribute eines Objekts liegen in einem Dictionary. Darum kannst du jederzeit ein neues anlegen, auch durch einen Tippfehler. Leg also alle Attribute in `__init__` an, dann wissen alle, was es gibt.

# methods
## why
[en] Nobody pours 300 ml into a 200 ml cup, or the table gets wet. If everybody may write into `content`, that will happen one day. A method is the lid: it knows the rules of its object.
[de] Niemand gießt 300 ml in eine Tasse für 200 ml, sonst wird der Tisch nass. Wenn alle direkt in `content` schreiben dürfen, passiert genau das irgendwann. Eine Methode ist der Deckel: Sie kennt die Regeln ihres Objekts.
## lines
```py
class Till:
    def __init__(self):
        self.cents = 0

    def pay(self, amount):
        if amount > 0:
            self.cents += amount
        return self.cents

till = Till()
till.pay(300)
print(till.pay(-50), till.pay(20))
```
[en]
- A cash register.
- It needs no other values.
- It starts empty.
- `self` comes first, then the real parameters.
- The rule of the till: only positive amounts.
- The method changes the attribute of its own object.
- A method can return something as well.
- One till.
- In the call you write only `amount`. Python fills in `self`.
- -50 is ignored, so there are still 300. Then 20 more.
[de]
- Eine Kasse.
- Sie braucht keine weiteren Werte.
- Am Anfang ist sie leer.
- Erst `self`, dann die eigentlichen Parameter.
- Die Regel der Kasse: nur positive Beträge.
- Die Methode ändert das Attribut ihres eigenen Objekts.
- Auch eine Methode kann etwas zurückgeben.
- Eine Kasse.
- Im Aufruf schreibst du nur `amount`. `self` ergänzt Python.
- -50 wird ignoriert, also sind es noch 300. Dann kommen 20 dazu.
## mistakes
[en] **self is missing in the definition.** The message sounds strange: you gave nothing, but Python counts one argument. That one is the object itself.
[de] **self fehlt in der Definition.** Die Meldung klingt seltsam: Du hast nichts übergeben, aber Python zählt ein Argument. Das ist das Objekt selbst.
```py error
class Bell:
    def ring():
        print("ding")

Bell().ring()
```
---
[en] **The brackets are missing in the call.** Then you see the method, but it does not run.
[de] **Die Klammern fehlen im Aufruf.** Dann siehst du die Methode, aber sie läuft nicht.
```py run
class Bell:
    def ring(self):
        return "ding"

bell = Bell()
print(bell.ring() == "ding", bell.ring == "ding")
```
## turn
[en] Give `Cup` a method `drink(amount)`. It takes the amount away, but the content never goes below 0.
[de] Gib `Cup` eine Methode `drink(amount)`. Sie zieht die Menge ab, aber der Inhalt wird nie kleiner als 0.
```py starter
class Cup:
    def __init__(self, content):
        self.content = content


cup = Cup(200)
cup.drink(50)
print(cup.content)
cup.drink(500)
print(cup.content)
```
```py solution needs=def+drink
class Cup:
    def __init__(self, content):
        self.content = content

    def drink(self, amount):
        self.content = max(0, self.content - amount)

cup = Cup(200)
cup.drink(50)
print(cup.content)
cup.drink(500)
print(cup.content)
```
## extra | Methods in a chain | Methoden in einer Kette
[en] If a method returns `self`, you can call the next one right behind it. You know this from texts.
[de] Gibt eine Methode `self` zurück, kannst du gleich die nächste dahinter aufrufen. Das kennst du von Texten.
```py run
class Order:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)
        return self

print(Order().add("tea").add("cake").items)
```
[en] `self` is only a habit, by the way. Python would accept any name. But everybody writes `self`, and you should, too.
[de] `self` ist übrigens nur eine Gewohnheit. Python nähme jeden Namen. Aber alle schreiben `self`, und das solltest du auch.

# shared
## why
[en] The opening hours are the same for all tables: one sign at the door is enough. But each table needs its own bill. The question is always: does this belong to one, or to all?
[de] Die Öffnungszeiten gelten für alle Tische: Ein Schild an der Tür genügt. Aber jeder Tisch braucht seine eigene Rechnung. Die Frage ist immer: Gehört das zu einem oder zu allen?
## lines
```py
class Table:
    seats = 4

    def __init__(self):
        self.guests = []

a = Table()
b = Table()
a.guests.append("Ann")
b.seats = 6
print(a.guests, b.guests)
print(a.seats, b.seats, Table.seats)
```
[en]
- The plan for all tables.
- Belongs to the class: exists once and is shared.
- Runs for each table.
- Belongs to the object: a new list for each one.
- The first table.
- The second one.
- Only in the list of `a`.
- This creates an attribute of `b`'s own. The one of the class stays as it is.
- Two separate lists.
- `a` has no own `seats`, so Python looks in the class. `b` has its own.
[de]
- Der Plan für alle Tische.
- Gehört zur Klasse: Es gibt das einmal, und alle teilen es.
- Läuft für jeden Tisch.
- Gehört zum Objekt: für jeden eine neue Liste.
- Der erste Tisch.
- Der zweite.
- Nur in die Liste von `a`.
- Das legt ein eigenes Attribut für `b` an. Das der Klasse bleibt, wie es ist.
- Zwei getrennte Listen.
- `a` hat kein eigenes `seats`, also schaut Python in der Klasse nach. `b` hat ein eigenes.
## mistakes
[en] **A counter through self.** `self.count += 1` reads the value of the class, but stores the new one in the object.
[de] **Ein Zähler über self.** `self.count += 1` liest den Wert der Klasse, speichert den neuen aber im Objekt.
```py run
class Guest:
    count = 0

    def __init__(self):
        self.count += 1

a, b = Guest(), Guest()
print(a.count, b.count, Guest.count)
```
[en] To count all guests, write `Guest.count += 1`.
[de] Um alle Gäste zu zählen, schreib `Guest.count += 1`.
## turn
[en] Both baskets show the same things. Move the list, so that every basket gets its own.
[de] Beide Körbe zeigen dasselbe. Verschiebe die Liste, damit jeder Korb seine eigene bekommt.
```py starter
class Basket:
    items = []

    def add(self, item):
        self.items.append(item)

a, b = Basket(), Basket()
a.add("bun")
print(a.items, b.items)
```
```py solution needs=__init__
class Basket:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)

a, b = Basket(), Basket()
a.add("bun")
print(a.items, b.items)
```
## extra | Methods for the class | Methoden für die Klasse
[en] Sometimes a method belongs to the whole class. With `@classmethod` it gets the class instead of an object, usually to build objects in another way.
[de] Manchmal gehört eine Methode zur ganzen Klasse. Mit `@classmethod` bekommt sie die Klasse statt eines Objekts, meist um Objekte auf einem anderen Weg zu bauen.
```py run
class Drink:
    def __init__(self, name, price):
        self.name, self.price = name, price

    @classmethod
    def from_text(cls, text):
        name, price = text.split(":")
        return cls(name, int(price))

tea = Drink.from_text("Tea:180")
print(tea.name, tea.price)
```
[en] You know such methods already: `date.fromisoformat("2026-12-24")` in the archive is one of them.
[de] Solche Methoden wirst du bald benutzen: `date.fromisoformat("2026-12-24")` im Archiv ist eine davon.

# text
## why
[en] `<Drink object at 0x7f3a>` helps nobody, neither the guest nor you when searching for a mistake. An object should be able to introduce itself.
[de] `<Drink object at 0x7f3a>` hilft niemandem, weder dem Gast noch dir bei der Fehlersuche. Ein Objekt sollte sich selbst vorstellen können.
## lines
```py
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __str__(self):
        return f"{self.cents / 100:.2f} €"

    def __repr__(self):
        return f"Money({self.cents})"

price = Money(250)
print(price)
print(f"Please pay {price}")
print([price])
```
[en]
- An amount of money.
- It is created with cents.
- And it stores whole cents.
- For people. Python calls this at `print` and in f-strings.
- It has to **return** the text, not print it.
- For programmers.
- The best form is the one with which you could build the object again.
- 2 euros 50.
- `print` asks for `__str__`.
- The f-string does so, too.
- Inside a list, Python shows `__repr__`.
[de]
- Ein Geldbetrag.
- Er entsteht aus Cent.
- Und speichert ganze Cent.
- Für Menschen. Python ruft das bei `print` und in f-Strings auf.
- Es muss den Text **zurückgeben**, nicht ausgeben.
- Fürs Programmieren.
- Am besten so, dass man das Objekt damit wieder bauen könnte.
- 2 Euro 50.
- `print` fragt nach `__str__`.
- Der f-String auch.
- In einer Liste zeigt Python `__repr__`.
## mistakes
[en] **print in __str__.** The method then returns nothing, and Python complains.
[de] **print in __str__.** Dann gibt die Methode nichts zurück, und Python beschwert sich.
```py error
class Money:
    def __str__(self):
        print("2.50")

print(Money())
```
[en] "returned non-string" means: a text was expected, but `None` came.
[de] "returned non-string" heißt: Erwartet wurde ein Text, aber es kam `None`.
## turn
[en] Give `Table` a `__str__`, so that the program prints `Table 3 (4 seats)`.
[de] Gib `Table` ein `__str__`, damit das Programm `Table 3 (4 seats)` ausgibt.
```py starter
class Table:
    def __init__(self, number, seats):
        self.number = number
        self.seats = seats


print(Table(3, 4))
```
```py solution needs=__str__
class Table:
    def __init__(self, number, seats):
        self.number = number
        self.seats = seats

    def __str__(self):
        return f"Table {self.number} ({self.seats} seats)"

print(Table(3, 4))
```
## extra | More double underscores | Noch mehr doppelte Unterstriche
[en] Python calls many methods by itself. `+`, `==`, `len()` and `in` are all asked for in this way. So your own objects can behave like built-in ones.
[de] Viele Methoden ruft Python selbst auf. `+`, `==`, `len()` und `in` werden alle so abgefragt. Darum können sich deine eigenen Objekte wie eingebaute verhalten.
```py run
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __add__(self, other):
        return Money(self.cents + other.cents)

    def __eq__(self, other):
        return self.cents == other.cents

print((Money(100) + Money(50)).cents)
print(Money(100) == Money(100))
```
[en] They are called **dunder** methods, from "double underscore". The toy shop in the Harbour is full of them.
[de] Sie heißen **Dunder**-Methoden, von "double underscore". Der Spielzeugladen im Hafen ist voll davon.

# dataclass
## why
[en] Name, name, name: in `__init__` you write every attribute three times. Then come `__repr__` and `==`. That is copying work, and Python can take it off your hands.
[de] Name, Name, Name: In `__init__` schreibst du jedes Attribut dreimal. Dann kommen noch `__repr__` und `==`. Das ist Abschreibarbeit, und Python kann sie dir abnehmen.
## lines
```py
from dataclasses import dataclass

@dataclass
class Cake:
    kind: str
    pieces: int = 12

a = Cake("apple")
b = Cake("apple", 12)
print(a)
print(a == b, a is b)
```
[en]
- The tool comes from the standard library.
- It is put on top of the class and completes it.
- Only the names of the attributes are needed now.
- A required value. The type hint is a must here.
- A default value. Attributes with one stand at the end.
- `__init__` was written for you.
- The same content, given completely.
- A readable `__repr__` came along, too.
- `==` compares the contents. `is` still asks whether it is the same object.
[de]
- Das Werkzeug kommt aus der Standardbibliothek.
- Es sitzt über der Klasse und vervollständigt sie.
- Jetzt braucht es nur noch die Namen der Attribute.
- Ein Pflichtwert. Der Type Hint muss hier sein.
- Ein Standardwert. Attribute mit Standardwert stehen am Ende.
- `__init__` wurde für dich geschrieben.
- Derselbe Inhalt, vollständig angegeben.
- Ein lesbares `__repr__` gab es dazu.
- `==` vergleicht den Inhalt. `is` fragt immer noch, ob es dasselbe Objekt ist.
## mistakes
[en] **A list as a default value.** Data classes know the trap and forbid it at once.
[de] **Eine Liste als Standardwert.** Datenklassen kennen die Falle und verbieten sie sofort.
```py error
from dataclasses import dataclass

@dataclass
class Order:
    items: list = []
```
[en] The message even tells you the solution: `field(default_factory=list)`.
[de] Die Meldung nennt sogar die Lösung: `field(default_factory=list)`.
---
[en] **An attribute without a type hint.** Then it is an ordinary attribute of the class and does not belong to `__init__`.
[de] **Ein Attribut ohne Type Hint.** Dann ist es ein gewöhnliches Attribut der Klasse und gehört nicht zu `__init__`.
```py run
from dataclasses import dataclass

@dataclass
class Cake:
    kind: str
    pieces = 12

print(Cake("apple"))
```
## turn
[en] Turn `Guest` into a data class with `name` (text) and `cents` (whole number, normally 0).
[de] Mach aus `Guest` eine Datenklasse mit `name` (Text) und `cents` (ganze Zahl, normalerweise 0).
```py starter
from dataclasses import dataclass


print(Guest("Ann"))
print(Guest("Ben", 250) == Guest("Ben", 250))
```
```py solution needs=@dataclass
from dataclasses import dataclass

@dataclass
class Guest:
    name: str
    cents: int = 0

print(Guest("Ann"))
print(Guest("Ben", 250) == Guest("Ben", 250))
```
## extra | Frozen and sortable | Eingefroren und sortierbar
[en] `@dataclass` has switches. `frozen=True` makes objects unchangeable, and then they can be keys in a dictionary. `order=True` adds `<` and `>`, so that `sorted` works.
[de] `@dataclass` hat Schalter. `frozen=True` macht Objekte unveränderlich, und dann dürfen sie Schlüssel in einem Dictionary sein. `order=True` ergänzt `<` und `>`, damit `sorted` klappt.
```py run
from dataclasses import dataclass, replace

@dataclass(frozen=True, order=True)
class Seat:
    row: int
    number: int

guests = {Seat(1, 2): "Ann"}
print(guests[Seat(1, 2)])
print(sorted([Seat(2, 1), Seat(1, 9)]))
print(replace(Seat(1, 2), number=7))
```

# together
## why
[en] A coffee machine is no single block. It has a tank, a grinder and a pump, and each part does its own small job. Good programs are built the same way.
[de] Eine Kaffeemaschine ist kein einzelner Klotz. Sie hat einen Tank, ein Mahlwerk und eine Pumpe, und jedes Teil erledigt seine kleine Aufgabe. Gute Programme sind genauso gebaut.
## lines
```py
class Shelf:
    def __init__(self, cups):
        self.cups = cups

    def take(self):
        self.cups -= 1
        return "cup"

class Bar:
    def __init__(self):
        self.shelf = Shelf(2)

    def serve(self, drink):
        return f"{drink} in a {self.shelf.take()}"

bar = Bar()
print(bar.serve("tea"), bar.shelf.cups)
```
[en]
- The small part: a shelf with cups.
- How many are on it?
- It counts them itself.
- One cup, please.
- The shelf changes its own number. Nobody else has to care about that.
- And it hands out a cup.
- The big thing.
- It gets its parts when it is created.
- The bar **has a** shelf: an object as an attribute.
- The bar serves drinks.
- It asks the shelf to do its job: `self.shelf.take()`.
- One bar, and with it a shelf.
- From left to right: the bar, its shelf, the cups on it.
[de]
- Das kleine Teil: ein Regal mit Tassen.
- Wie viele stehen darauf?
- Es zählt sie selbst.
- Eine Tasse, bitte.
- Das Regal ändert seine eigene Zahl. Sonst muss sich niemand darum kümmern.
- Und es gibt eine Tasse heraus.
- Das große Ding.
- Es bekommt seine Teile, wenn es entsteht.
- Die Bar **hat ein** Regal: ein Objekt als Attribut.
- Die Bar serviert Getränke.
- Sie bittet das Regal um seine Arbeit: `self.shelf.take()`.
- Eine Bar und damit auch ein Regal.
- Von links nach rechts: die Bar, ihr Regal, die Tassen darauf.
## mistakes
[en] **One part is skipped.** The bar has no cups, only its shelf has.
[de] **Ein Teil wird übersprungen.** Die Bar hat keine Tassen, nur ihr Regal hat welche.
```py error
class Shelf:
    def __init__(self):
        self.cups = 2

class Bar:
    def __init__(self):
        self.shelf = Shelf()

print(Bar().cups)
```
---
[en] **Reaching through everything.** `cafe.bar.shelf.cups -= 1` works, but then many places know how the shelf works inside. If you change it, everything breaks. Better: `cafe.bar.serve("tea")`.
[de] **Durch alles hindurchgreifen.** `cafe.bar.shelf.cups -= 1` klappt, aber dann wissen viele Stellen, wie das Regal innen arbeitet. Änderst du es, geht alles kaputt. Besser: `cafe.bar.serve("tea")`.
## turn
[en] A `Door` has a `Lock`. Write the method `open` of `Door`: it returns `"open"` if the lock accepts the code, otherwise `"closed"`.
[de] Eine `Door` hat ein `Lock`. Schreib die Methode `open` von `Door`: Sie gibt `"open"` zurück, wenn das Schloss den Code annimmt, sonst `"closed"`.
```py starter
class Lock:
    def accepts(self, code):
        return code == 42

class Door:
    def __init__(self):
        self.lock = Lock()


print(Door().open(42), Door().open(1))
```
```py solution needs=self.lock.accepts
class Lock:
    def accepts(self, code):
        return code == 42

class Door:
    def __init__(self):
        self.lock = Lock()

    def open(self, code):
        if self.lock.accepts(code):
            return "open"
        return "closed"

print(Door().open(42), Door().open(1))
```
## extra | Exchangeable parts | Austauschbare Teile
[en] If the parts are handed in from outside, you can exchange them. For a test you put in a fake one that always behaves the same.
[de] Werden die Teile von außen hineingegeben, kannst du sie austauschen. Für einen Test setzt du ein falsches ein, das sich immer gleich verhält.
```py run
import random

class Dice:
    def roll(self):
        return random.randint(1, 6)

class LoadedDice:
    def roll(self):
        return 6

class Game:
    def __init__(self, dice):
        self.dice = dice

    def play(self):
        return "win" if self.dice.roll() == 6 else "again"

print(Game(LoadedDice()).play())
```
[en] The game does not care which dice it gets, as long as it has a method `roll`. This is called **dependency injection**, a big word for a simple idea.
[de] Dem Spiel ist egal, welchen Würfel es bekommt, solange er eine Methode `roll` hat. Das heißt **Dependency Injection**, ein großes Wort für eine einfache Idee.

# inherit
## why
[en] A cappuccino is a coffee with something extra. Nobody writes the whole recipe again: "like coffee, but with milk foam" is enough. That is what inheritance says.
[de] Ein Cappuccino ist ein Kaffee mit etwas Besonderem. Niemand schreibt das ganze Rezept neu: "wie Kaffee, aber mit Milchschaum" genügt. Genau das sagt Vererbung.
## lines
```py
class Coffee:
    price = 200

    def label(self):
        return f"{type(self).__name__}: {self.price}"

class Cappuccino(Coffee):
    price = 280

    def label(self):
        return super().label() + " (with foam)"

print(Coffee().label())
print(Cappuccino().label())
```
[en]
- The parent class.
- The normal price.
- It describes itself.
- `type(self)` is the real class of the object.
- The child gets everything from `Coffee`.
- And replaces the price.
- It also replaces the method.
- `super()` calls the version of the parent and adds something. In there, `self.price` is already 280.
- The parent does not notice its child at all.
- The child, with its own price and the extra text.
[de]
- Die Elternklasse.
- Der normale Preis.
- Er beschreibt sich selbst.
- `type(self)` ist die wirkliche Klasse des Objekts.
- Das Kind bekommt alles von `Coffee`.
- Und ersetzt den Preis.
- Auch die Methode ersetzt es.
- `super()` ruft die Fassung der Eltern auf und ergänzt etwas. Dort ist `self.price` schon 280.
- Die Eltern merken von ihrem Kind gar nichts.
- Das Kind, mit eigenem Preis und dem Zusatz.
## mistakes
[en] **super().__init__ is forgotten.** An `__init__` of its own replaces that of the parent, and then attributes are missing.
[de] **super().__init__ ist vergessen.** Ein eigenes `__init__` ersetzt das der Eltern, und dann fehlen Attribute.
```py error
class Drink:
    def __init__(self, name):
        self.name = name

class Tea(Drink):
    def __init__(self, name, minutes):
        self.minutes = minutes

print(Tea("Mint", 5).name)
```
[en] The first line in `Tea.__init__` should be `super().__init__(name)`.
[de] Die erste Zeile in `Tea.__init__` sollte `super().__init__(name)` sein.
## turn
[en] Write a class `Dog` that inherits from `Animal` and replaces only `sound`, so that the output is `Rex says Woof`.
[de] Schreib eine Klasse `Dog`, die von `Animal` erbt und nur `sound` ersetzt, damit `Rex says Woof` herauskommt.
```py starter
class Animal:
    def __init__(self, name):
        self.name = name

    def sound(self):
        return "..."

    def speak(self):
        return f"{self.name} says {self.sound()}"


print(Dog("Rex").speak())
```
```py solution needs=class+Dog(Animal)
class Animal:
    def __init__(self, name):
        self.name = name

    def sound(self):
        return "..."

    def speak(self):
        return f"{self.name} says {self.sound()}"

class Dog(Animal):
    def sound(self):
        return "Woof"

print(Dog("Rex").speak())
```
## extra | Is a or has a? | Ist ein oder hat ein?
[en] Say the sentence aloud. "A dog **is an** animal": inheritance. "A car **is an** engine": wrong! A car **has an** engine, so the engine is an attribute.

`isinstance` also says yes for all parents. Your own errors use this: `except Exception` catches all of its children.
[de] Sag den Satz laut. "Ein Hund **ist ein** Tier": Vererbung. "Ein Auto **ist ein** Motor": falsch! Ein Auto **hat einen** Motor, also ist der Motor ein Attribut.

`isinstance` sagt auch bei allen Eltern Ja. Deine eigenen Fehler nutzen das: `except Exception` fängt alle ihre Kinder.
```py run
class Animal: ...
class Dog(Animal): ...

print(isinstance(Dog(), Animal), isinstance(Animal(), Dog))
print([c.__name__ for c in ZeroDivisionError.__mro__])
```
[en] `__mro__` shows the family tree in the order in which Python searches it.
[de] `__mro__` zeigt den Stammbaum in der Reihenfolge, in der Python ihn absucht.

# raise
## why
[en] The milk is empty. The machine could quietly serve black coffee, but then the guest is annoyed and nobody knows why. Better it raises an alarm at once and says what is missing.
[de] Die Milch ist leer. Die Maschine könnte still schwarzen Kaffee ausgeben, aber dann ärgert sich der Gast, und niemand weiß, warum. Besser, sie schlägt sofort Alarm und sagt, was fehlt.
## lines
```py
class NoMilk(Exception):
    """The milk is used up."""

def latte(milk):
    if milk < 100:
        raise NoMilk(f"only {milk} ml left")
    return "latte"

try:
    print(latte(200))
    print(latte(30))
except NoMilk as problem:
    print("Sorry:", problem)
```
[en]
- An error of your own. The name already tells what happened.
- A docstring is enough as a body.
- A normal function.
- Check first, before anything is done.
- The alarm. The function stops here at once, and the text explains the reason.
- Only reached with enough milk.
- Whoever calls decides what should happen in case of an alarm.
- Here everything goes well.
- Here the alarm comes, and `print` is never reached.
- It catches exactly this error. `problem` is the error object.
- `print` shows its text.
[de]
- Ein eigener Fehler. Schon der Name sagt, was passiert ist.
- Ein Docstring genügt als Rumpf.
- Eine normale Funktion.
- Erst prüfen, bevor etwas geschieht.
- Der Alarm. Die Funktion hält hier sofort an, und der Text nennt den Grund.
- Wird nur mit genug Milch erreicht.
- Wer aufruft, entscheidet, was bei einem Alarm passieren soll.
- Hier geht alles gut.
- Hier kommt der Alarm, und `print` wird nie erreicht.
- Fängt genau diesen Fehler. `problem` ist das Fehlerobjekt.
- `print` zeigt seinen Text.
## mistakes
[en] **return instead of raise.** The error is then only an ordinary value, and the program happily goes on.
[de] **return statt raise.** Dann ist der Fehler nur ein gewöhnlicher Wert, und das Programm läuft fröhlich weiter.
```py run
def latte(milk):
    if milk < 100:
        return ValueError("no milk")
    return "latte"

print("Here is your", latte(30))
```
---
[en] **Raising a text.** Only classes that inherit from `Exception` can be raised.
[de] **Einen Text auslösen.** Nur Klassen, die von `Exception` erben, lassen sich auslösen.
```py error
raise "no milk"
```
## turn
[en] `set_price` must not accept negative prices. For those, raise a `ValueError` with the text `too low`.
[de] `set_price` darf keine negativen Preise annehmen. Löse dafür einen `ValueError` mit dem Text `too low` aus.
```py starter
def set_price(cents):

    return cents

print(set_price(150))
try:
    print(set_price(-5))
except ValueError as problem:
    print("Error:", problem)
```
```py solution needs=raise
def set_price(cents):
    if cents < 0:
        raise ValueError("too low")
    return cents

print(set_price(150))
try:
    print(set_price(-5))
except ValueError as problem:
    print("Error:", problem)
```
## extra | Fail early | Früh scheitern
[en] A wrong price that is noticed at once is a small problem. If it is stored and only found weeks later in a bill, it is a big one. So check values where they enter your program, and raise there.

If you catch an error and raise a better one, connect them with `from`. The traceback then shows both.
[de] Ein falscher Preis, der sofort auffällt, ist ein kleines Problem. Wird er gespeichert und erst Wochen später in einer Rechnung entdeckt, ist er ein großes. Prüfe Werte also dort, wo sie in dein Programm kommen, und schlag dort Alarm.

Wenn du einen Fehler fängst und einen besseren auslöst, verbinde beide mit `from`. Der Traceback zeigt dann beide.
```py error
def read_price(text):
    try:
        return int(text)
    except ValueError as error:
        raise ValueError(f"{text!r} is no price") from error

read_price("free")
```

# enum
## why
[en] "small", "Small", "samll": with texts, every typing mistake creates a new size that nobody knows. If there are only three sizes, the program should know that there are only three.
[de] "small", "Small", "samll": Bei Texten erzeugt jeder Tippfehler eine neue Größe, die niemand kennt. Wenn es nur drei Größen gibt, sollte das Programm wissen, dass es nur drei sind.
## lines
```py
from enum import Enum

class Status(Enum):
    ORDERED = "ordered"
    READY = "ready"

order = Status.ORDERED
print(order)
if order is Status.ORDERED:
    order = Status("ready")
print(order.name, [s.name for s in Status])
```
[en]
- From the standard library.
- A class with fixed choices.
- A name in capitals and a value behind it.
- The second and last choice.
- You choose with a dot, and your editor suggests the names.
- It shows the class and the name.
- Every choice exists exactly once, so `is` is right here.
- The other way round: from the value to the choice. Handy for data from a file.
- An Enum can be looped over, for example for a menu.
[de]
- Aus der Standardbibliothek.
- Eine Klasse mit festen Möglichkeiten.
- Ein Name in Großbuchstaben und dahinter ein Wert.
- Die zweite und letzte Möglichkeit.
- Du wählst mit einem Punkt, und dein Editor schlägt die Namen vor.
- Zeigt die Klasse und den Namen.
- Jede Möglichkeit gibt es genau einmal, also ist `is` hier richtig.
- Andersherum: vom Wert zur Möglichkeit. Praktisch bei Daten aus einer Datei.
- Über ein Enum kann man laufen, zum Beispiel für ein Menü.
## mistakes
[en] **Comparing with the value.** The choice and its value are two different things.
[de] **Mit dem Wert vergleichen.** Die Möglichkeit und ihr Wert sind zwei verschiedene Dinge.
```py run
from enum import Enum

class Status(Enum):
    READY = "ready"

print(Status.READY == "ready")
print(Status.READY.value == "ready")
```
---
[en] **A typing mistake.** Here it is noticed at once, and that is the whole point.
[de] **Ein Tippfehler.** Hier fällt er sofort auf, und genau darum geht es.
```py error
from enum import Enum

class Status(Enum):
    READY = "ready"

print(Status.REDY)
```
## turn
[en] Write an Enum `Size` with `SMALL = 200`, `MEDIUM = 300` and `LARGE = 400`. The loop below prints it.
[de] Schreib ein Enum `Size` mit `SMALL = 200`, `MEDIUM = 300` und `LARGE = 400`. Die Schleife darunter gibt es aus.
```py starter
from enum import Enum


for size in Size:
    print(size.name, size.value)
```
```py solution needs=(Enum)
from enum import Enum

class Size(Enum):
    SMALL = 200
    MEDIUM = 300
    LARGE = 400

for size in Size:
    print(size.name, size.value)
```
## extra | Numbers by themselves | Nummern von allein
[en] If the value does not matter, let `auto()` choose it. And with `StrEnum`, a choice is a real text at the same time, so the comparison with `"ready"` works.
[de] Wenn der Wert egal ist, lass `auto()` ihn wählen. Und mit `StrEnum` ist eine Möglichkeit zugleich ein echter Text, dann klappt der Vergleich mit `"ready"`.
```py run
from enum import Enum, StrEnum, auto

class Color(Enum):
    RED = auto()
    BLUE = auto()

class Status(StrEnum):
    READY = auto()

print(Color.BLUE.value, Status.READY == "ready")
```

# modules
## why
[en] A book with one single chapter of 900 pages is hard to use. The same is true of a file with 900 lines. If every topic has its own file, you find everything faster, and two people can work at the same time.
[de] Ein Buch mit einem einzigen Kapitel von 900 Seiten ist mühsam. Für eine Datei mit 900 Zeilen gilt dasselbe. Hat jedes Thema seine eigene Datei, findest du alles schneller, und zwei Leute können gleichzeitig arbeiten.
## lines
```py show
# prices.py
TEA = 180

def show(cents):
    return f"{cents / 100:.2f}"

# main.py
import prices
from prices import show

print(show(prices.TEA))
```
[en]
- The first file.
- It contains the prices
- and everything that has to do with prices.
- It knows nothing about the rest of the program.
- The second file, in the same folder.
- The name of the module is the file name without `.py`.
- Or fetch a single name, then you do not need the dot.
- Both ways next to each other. Start `main.py`, and it fetches the other file by itself.
[de]
- Die erste Datei.
- Sie enthält die Preise
- und alles, was mit Preisen zu tun hat.
- Vom Rest des Programms weiß sie nichts.
- Die zweite Datei, im selben Ordner.
- Der Name des Moduls ist der Dateiname ohne `.py`.
- Oder hol einen einzelnen Namen, dann brauchst du den Punkt nicht.
- Beide Wege nebeneinander. Starte `main.py`, und die andere Datei wird von selbst geholt.
## mistakes
[en] **.py in the import.** Python then looks for a module `py` inside `prices`.
[de] **.py im import.** Python sucht dann ein Modul `py` in `prices`.
```py error
import math.py
```
---
[en] **Two files import each other.** The first waits for the second, the second for the first. The message contains "partially initialized module" or "circular import".
[de] **Zwei Dateien importieren sich gegenseitig.** Die erste wartet auf die zweite und die zweite auf die erste. In der Meldung steht "partially initialized module" oder "circular import".
```py show
# menu.py                    # kitchen.py
from kitchen import cook     from menu import DISHES
```
[en] Put `DISHES` into a third file, `dishes.py`, which imports nothing. Then both can use it.
[de] Leg `DISHES` in eine dritte Datei, `dishes.py`, die nichts importiert. Dann können beide sie nutzen.
## turn
[en] Money is counted in cents and shown in euros. Write `show(cents)` that turns 260 into `2.60` and 5 into `0.05`.
[de] Geld wird in Cent gezählt und in Euro gezeigt. Schreib `show(cents)`, das aus 260 `2.60` macht und aus 5 `0.05`.
```py starter


print(show(260))
print(show(5))
```
```py solution needs=def+show
def show(cents):
    return f"{cents / 100:.2f}"

print(show(260))
print(show(5))
```
## extra | How to split a program | Wie man ein Programm aufteilt
[en] Split by **topic**, not by kind. "All classes here, all functions there" does not help anybody. For the café it could be:

- `drinks.py`: the drinks and their recipes
- `machine.py`: the machine with its tanks
- `main.py`: the menu that asks and prints

The arrows of the imports should all point in one direction: `main` knows `machine`, `machine` knows `drinks`, and `drinks` knows nobody.

PyQuest itself is built like that. In the folder `pyquest/games` there are all the rules, and no file in it knows that there is a screen.
[de] Teile nach **Thema** auf, nicht nach Art. "Alle Klassen hier, alle Funktionen dort" hilft niemandem. Beim Café könnte es so sein:

- `drinks.py`: die Getränke und ihre Rezepte
- `machine.py`: die Maschine mit ihren Tanks
- `main.py`: das Menü, das fragt und ausgibt

Die Pfeile der imports sollten alle in eine Richtung zeigen: `main` kennt `machine`, `machine` kennt `drinks`, und `drinks` kennt niemanden.

PyQuest selbst ist so gebaut. Im Ordner `pyquest/games` stehen alle Regeln, und keine Datei darin weiß, dass es einen Bildschirm gibt.
