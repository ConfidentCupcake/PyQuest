# define
## why
[en] "Make some tea" is a short sentence for many steps. You do not explain them every time, because everybody knows the name. A function gives such a name to a piece of your program.
[de] "Mach Tee" ist ein kurzer Satz für viele Schritte. Du erklärst sie nicht jedes Mal, denn alle kennen den Namen. Eine Funktion gibt einem Stück deines Programms so einen Namen.
## lines
```py
def line():
    print("-" * 12)

line()
print("Library")
line()
```
[en]
- `def` stores the block under the name `line`. Nothing is printed yet.
- The body. It runs only when somebody calls the function: here twice.
- The first call. Python jumps up into the body and then comes back here.
- The program goes on where it was.
- The second call. The same body runs again.
[de]
- `def` merkt sich den Block unter dem Namen `line`. Noch wird nichts ausgegeben.
- Der Rumpf. Er läuft nur, wenn jemand die Funktion aufruft: hier zweimal.
- Der erste Aufruf. Python springt nach oben in den Rumpf und kommt dann hierher zurück.
- Das Programm geht dort weiter, wo es war.
- Der zweite Aufruf. Derselbe Rumpf läuft noch einmal.
## mistakes
[en] **The brackets are missing.** Without them you only name the function, but do not call it.
[de] **Die Klammern fehlen.** Ohne sie nennst du die Funktion nur, rufst sie aber nicht auf.
```py run
def greet():
    print("Hi")

greet
print("no greeting came")
```
---
[en] **Called too early.** Python reads from top to bottom, so the definition has to come first.
[de] **Zu früh aufgerufen.** Python liest von oben nach unten, also muss die Definition vorher kommen.
```py error
greet()

def greet():
    print("Hi")
```
## turn
[en] Write a function `bark` that prints `Woof!`, and call it three times.
[de] Schreib eine Funktion `bark`, die `Woof!` ausgibt, und rufe sie dreimal auf.
```py starter

```
```py solution needs=def+bark
def bark():
    print("Woof!")

bark()
bark()
bark()
```
## extra | Functions are values | Funktionen sind Werte
[en] After `def`, the name of the function is a variable like any other. You can give the function a second name or put it into a list.
[de] Nach `def` ist der Name der Funktion eine Variable wie jede andere. Du kannst der Funktion einen zweiten Namen geben oder sie in eine Liste legen.
```py run
def hi():
    print("Hi")

def bye():
    print("Bye")

for action in [hi, bye, hi]:
    action()
```
[en] That is why the brackets matter so much: `hi` is the function itself, `hi()` runs it. In the guild hall you will do a lot with this.
[de] Darum sind die Klammern so wichtig: `hi` ist die Funktion selbst, `hi()` führt sie aus. Im Zunfthaus machst du damit noch viel.

# values
## why
[en] A vending machine takes money and gives you a drink. A function works the same way: something goes in, something comes out. This makes it a useful tool instead of a fixed speech.
[de] Ein Automat nimmt Geld und gibt dir ein Getränk. Eine Funktion arbeitet genauso: Etwas geht hinein, etwas kommt heraus. So wird aus einer festen Ansage ein nützliches Werkzeug.
## lines
```py
def area(width, height):
    result = width * height
    return result

small = area(2, 3)
large = area(small, 10)
print(small, large)
```
[en]
- Two parameters. They get their values from the call: first 2 and 3, later 6 and 10.
- This variable only exists inside the function.
- The value goes back to the place of the call, and the function ends.
- The call is replaced by its result 6, and that is stored.
- A result can go straight into the next call.
- Both results.
[de]
- Zwei Parameter. Ihre Werte kommen aus dem Aufruf: erst 2 und 3, später 6 und 10.
- Diese Variable gibt es nur in der Funktion.
- Der Wert geht an die Stelle des Aufrufs zurück, und die Funktion endet.
- Der Aufruf wird durch sein Ergebnis 6 ersetzt, und das wird gespeichert.
- Ein Ergebnis kann gleich in den nächsten Aufruf.
- Beide Ergebnisse.
## mistakes
[en] **The return is forgotten.** The function calculates, but nobody gets the result.
[de] **Das return ist vergessen.** Die Funktion rechnet, aber niemand bekommt das Ergebnis.
```py run
def double(number):
    number * 2

print(double(4))
```
[en] `None` in the output almost always means: a `return` is missing somewhere.
[de] `None` in der Ausgabe heißt fast immer: Irgendwo fehlt ein `return`.
---
[en] **The wrong number of values.** The message even names the parameter that got nothing.
[de] **Die falsche Anzahl von Werten.** Die Meldung nennt sogar den Parameter, der leer ausging.
```py error
def area(width, height):
    return width * height

print(area(5))
```
## turn
[en] Write a function `half` that returns half of a number (use `/`). The two calls are ready.
[de] Schreib eine Funktion `half`, die die Hälfte einer Zahl zurückgibt (mit `/`). Die zwei Aufrufe stehen schon da.
```py starter


print(half(10))
print(half(3) + 1)
```
```py solution needs=def+half,return
def half(number):
    return number / 2

print(half(10))
print(half(3) + 1)
```
## extra | Inside stays inside | Drinnen bleibt drinnen
[en] Variables that are created in a function disappear when it ends. Outside, nobody knows them.
[de] Variablen, die in einer Funktion entstehen, verschwinden mit ihrem Ende. Draußen kennt sie niemand.
```py error
def work():
    secret = 42
    return secret + 1

print(work())
print(secret)
```
[en] That is an advantage: you can use the name `total` in ten functions, and they never get in each other's way. Everything a function needs comes in through its parameters, and everything it gives goes out through `return`.
[de] Das ist ein Vorteil: Du kannst den Namen `total` in zehn Funktionen benutzen, und sie kommen sich nie in die Quere. Alles, was eine Funktion braucht, kommt durch die Parameter hinein, und alles, was sie liefert, geht durch `return` hinaus.

# plan
## why
[en] "Write Hangman" sounds like a mountain. "Show the word with gaps" sounds like ten minutes. Whoever cuts a big problem into small ones has already solved half of it.
[de] "Schreib Galgenmännchen" klingt wie ein Berg. "Zeig das Wort mit Lücken" klingt nach zehn Minuten. Wer ein großes Problem in kleine zerlegt, hat es schon halb gelöst.
## lines
```py
def is_won(word, guessed):
    for letter in word:
        if letter not in guessed:
            return False
    return True

print(is_won("bee", ["b"]))
print(is_won("bee", ["e", "b"]))
```
[en]
- One small question of the plan: is the word complete?
- Look at each letter of the word.
- Has this one not been guessed yet?
- Then the answer is clear, and the function ends at once.
- Only reached if no letter was missing. Mind the indentation: it belongs behind the loop.
- The `e` is missing.
- All letters are there. The order does not matter.
[de]
- Eine kleine Frage aus dem Plan: Ist das Wort vollständig?
- Sieh dir jeden Buchstaben des Wortes an.
- Wurde dieser noch nicht geraten?
- Dann steht die Antwort fest, und die Funktion endet sofort.
- Wird nur erreicht, wenn kein Buchstabe fehlte. Achte auf die Einrückung: Es gehört hinter die Schleife.
- Das `e` fehlt.
- Alle Buchstaben sind da. Die Reihenfolge ist egal.
## mistakes
[en] **Starting to type without a plan.** After 50 lines, nothing fits together. Write the steps down in words first. They can stay as comments:
[de] **Ohne Plan lostippen.** Nach 50 Zeilen passt nichts zusammen. Schreib die Schritte zuerst in Worten auf. Sie dürfen als Kommentare stehen bleiben:
```py show
# choose a word
# as long as there are lives:
#     show the word
#     ask for a letter
# say who won
```
---
[en] **Everything in one go.** Write one function, call it with two or three examples, and only then go on. If something breaks, you know where.
[de] **Alles auf einmal.** Schreib eine Funktion, rufe sie mit zwei, drei Beispielen auf, und mach erst dann weiter. Wenn etwas kaputtgeht, weißt du, wo.
```py run
def lives_left(wrong):
    return 6 - len(wrong)

print(lives_left([]), lives_left(["x", "y"]))
```
## turn
[en] One step of the plan is missing: a function `wrong_letters` that returns a list of all guessed letters that are **not** in the word.
[de] Ein Schritt des Plans fehlt noch: eine Funktion `wrong_letters`, die alle geratenen Buchstaben als Liste zurückgibt, die **nicht** im Wort sind.
```py starter
def wrong_letters(word, guessed):
    wrong = []

    return wrong

print(wrong_letters("bee", ["b", "x", "q"]))
print(wrong_letters("sun", ["s"]))
```
```py solution
def wrong_letters(word, guessed):
    wrong = []
    for letter in guessed:
        if letter not in word:
            wrong.append(letter)
    return wrong

print(wrong_letters("bee", ["b", "x", "q"]))
print(wrong_letters("sun", ["s"]))
```
## extra | Top-down and bottom-up | Von oben und von unten
[en] There are two ways to build a program.

- **From the top:** first write the main part and call functions that do not exist yet. Then write them one by one.
- **From the bottom:** first write the small tools and test them. Then put them together.
[de] Es gibt zwei Wege, ein Programm zu bauen.

- **Von oben:** Schreib zuerst den Hauptteil und rufe Funktionen auf, die es noch gar nicht gibt. Dann schreibst du eine nach der anderen.
- **Von unten:** Schreib zuerst die kleinen Werkzeuge und teste sie. Dann setzt du sie zusammen.
```py run
def ask_letter():
    return "e"   # later: a real question

def main():
    letter = ask_letter()
    print("You guessed", letter)

main()
```
[en] A function that only pretends, like `ask_letter` here, is called a **stub**. With stubs, the whole program runs from the first day.
[de] Eine Funktion, die nur so tut als ob, wie hier `ask_letter`, heißt **Stub**. Mit Stubs läuft das ganze Programm vom ersten Tag an.

# main
## why
[en] You have written a great function and want to use it in another program. But as soon as you import your file, the old game starts! One small `if` prevents that.
[de] Du hast eine tolle Funktion geschrieben und willst sie in einem anderen Programm nutzen. Doch sobald du deine Datei importierst, startet das alte Spiel! Ein kleines `if` verhindert das.
## lines
```py
def area(a, b):
    return a * b

print(__name__)
if __name__ == "__main__":
    print(area(3, 4))
```
[en]
- The tool that other files may want to use.
- It gives back the area.
- Python fills this variable by itself. If you start the file, it contains `"__main__"`.
- So this is true only for the file that was started. When imported, `__name__` is the name of the file.
- The program itself. An import skips it.
[de]
- Das Werkzeug, das andere Dateien vielleicht nutzen wollen.
- Es liefert die Fläche.
- Diese Variable füllt Python selbst. Startest du die Datei, steht `"__main__"` darin.
- Das stimmt also nur für die gestartete Datei. Beim Importieren ist `__name__` der Name der Datei.
- Das eigentliche Programm. Ein Import überspringt es.
## mistakes
[en] **One underscore too few.** There are two before and two behind the word.
[de] **Ein Unterstrich zu wenig.** Es sind je zwei vor und nach dem Wort.
```py error
if _name_ == "__main__":
    print("start")
```
---
[en] **main is defined, but never called.** Then the program does nothing, without any message.
[de] **main ist definiert, wird aber nie aufgerufen.** Dann tut das Programm nichts, ganz ohne Meldung.
```py run
def main():
    print("Welcome!")

if __name__ == "__main__":
    main   # the brackets are missing
```
## turn
[en] This file greets as soon as somebody imports it. Move the last line into the special `if`, so that it runs only when the file is started. Then add `print("ready")` without indentation.
[de] Diese Datei grüßt schon, wenn sie jemand importiert. Setz die letzte Zeile in das besondere `if`, damit sie nur läuft, wenn die Datei gestartet wird. Ergänze danach `print("ready")` ohne Einrückung.
```py starter
def greet(name):
    print("Hello", name)

greet("Mia")
```
```py solution needs=__name__,__main__
def greet(name):
    print("Hello", name)

if __name__ == "__main__":
    greet("Mia")
print("ready")
```
## extra | Imported only once | Nur einmal importiert
[en] When you import a module, Python runs its file from top to bottom and remembers the result. A second `import` of the same module does not run it again.

You may also find a folder called `__pycache__` next to your files. Python keeps the translated bytecode of imported modules there, so that they start faster next time. You can delete it at any time, Python simply makes it again.
[de] Wenn du ein Modul importierst, führt Python seine Datei von oben nach unten aus und merkt sich das Ergebnis. Ein zweites `import` desselben Moduls führt sie nicht noch einmal aus.

Vielleicht findest du neben deinen Dateien auch einen Ordner `__pycache__`. Dort bewahrt Python den übersetzten Bytecode importierter Module auf, damit sie beim nächsten Mal schneller starten. Du kannst ihn jederzeit löschen, Python legt ihn einfach neu an.
```py run
import sys
import math
print("math" in sys.modules)
```

# readable
## why
[en] In three weeks you will open your program again and wonder: what did I mean by `x2`? The most frequent reader of your code is yourself, later. Be kind to that person.
[de] In drei Wochen öffnest du dein Programm wieder und fragst dich: Was meinte ich mit `x2`? Am häufigsten liest deinen Code du selbst, nur später. Sei nett zu dieser Person.
## lines
```py
MAX_BOOKS = 5

def may_borrow(borrowed):
    """Tell whether somebody may borrow another book."""
    return borrowed < MAX_BOOKS

print(may_borrow(4), may_borrow(5))
```
[en]
- A constant in capital letters. If the rule changes, you change only this line.
- The name asks a question that can be answered with yes or no.
- The docstring says **what** the function does. `help()` shows it.
- A comparison already is `True` or `False`. No `if` is needed.
- The border is tested: 4 books are fine, 5 are not.
[de]
- Eine Konstante in Großbuchstaben. Ändert sich die Regel, änderst du nur diese Zeile.
- Der Name stellt eine Frage, auf die man mit Ja oder Nein antworten kann.
- Der Docstring sagt, **was** die Funktion tut. `help()` zeigt ihn.
- Ein Vergleich ist schon `True` oder `False`. Ein `if` ist nicht nötig.
- Die Grenze wird getestet: 4 Bücher gehen, 5 nicht.
## mistakes
[en] **Comments that repeat the code.** They tell nothing new, and one day they are wrong.
[de] **Kommentare, die den Code wiederholen.** Sie sagen nichts Neues, und eines Tages stimmen sie nicht mehr.
```py show
x = x + 1        # add 1 to x
page = page + 1  # the title page has no number
```
[en] The second comment tells **why**. That is what comments are for.
[de] Der zweite Kommentar sagt, **warum**. Dafür sind Kommentare da.
---
[en] **Numbers without a name.** Nobody knows what 86400 means here:
[de] **Zahlen ohne Namen.** Niemand weiß, was 86400 hier bedeutet:
```py run
print(3 * 86400)

SECONDS_PER_DAY = 24 * 60 * 60
print(3 * SECONDS_PER_DAY)
```
## turn
[en] Make this readable: rename the function to `total_price` and its parameters to `price` and `count`. The last line already uses the new name.
[de] Mach das lesbar: Benenne die Funktion in `total_price` um und ihre Parameter in `price` und `count`. Die letzte Zeile nutzt den neuen Namen schon.
```py starter
def f(a, b):
    return a * b

print(total_price(price=3, count=4))
```
```py solution needs=def+total_price
def total_price(price, count):
    return price * count

print(total_price(price=3, count=4))
```
## extra | Tools that tidy up | Werkzeuge, die aufräumen
[en] Nobody has to count spaces by hand. A **formatter** such as `ruff format` or `black` rewrites your file in the usual style without changing what it does. A **linter** such as `ruff check` finds suspicious places: a variable that is never used, or an import that is missing.

In a team this ends all quarrels about style: everybody uses the same tool. You will install and use such tools in the town hall.
[de] Niemand muss Leerzeichen von Hand zählen. Ein **Formatter** wie `ruff format` oder `black` schreibt deine Datei im üblichen Stil um, ohne zu ändern, was sie tut. Ein **Linter** wie `ruff check` findet verdächtige Stellen: eine Variable, die nie benutzt wird, oder ein fehlendes import.

Im Team beendet das jeden Streit über Stil: Alle nutzen dasselbe Werkzeug. Solche Werkzeuge installierst und benutzt du im Rathaus.

# debug2
## why
[en] A water pipe leaks in the cellar, but the broken valve is on the third floor. With functions it is the same: the program crashes in one place, and the cause lies in another.
[de] Im Keller tropft Wasser, aber das kaputte Ventil ist im dritten Stock. Mit Funktionen ist es genauso: Das Programm stürzt an einer Stelle ab, und die Ursache liegt an einer anderen.
## lines
```py
def share(money, people):
    return money / people

def party(guests):
    return share(60, len(guests) - 1)

print(party(["Ann", "Ben", "Cem"]))
```
[en]
- `share` is at the bottom of the chain. It only does what it is told.
- With one person less it still works. But with a single guest, `people` would be 0 and this line would crash.
- `party` is the caller.
- Here is the real mistake: `- 1` does not belong here. A traceback would name this line above the last one.
- It prints 30.0, but 60 for three people should be 20.0. Wrong results are found the same way: follow the values back.
[de]
- `share` steht am Ende der Kette. Es tut nur, was man ihm sagt.
- Mit einer Person weniger klappt es noch. Aber bei einem einzigen Gast wäre `people` 0, und diese Zeile stürzte ab.
- `party` ist der Aufrufer.
- Hier steckt der wahre Fehler: `- 1` gehört hier nicht hin. Ein Traceback nennt diese Zeile über der letzten.
- Es gibt 30.0 aus, aber 60 für drei Leute müssten 20.0 sein. Falsche Ergebnisse findest du genauso: Verfolge die Werte zurück.
## mistakes
[en] **Reading only the last line.** It says **what** happened. The lines above say **how you got there**. Run this and find the caller:
[de] **Nur die letzte Zeile lesen.** Sie sagt, **was** passiert ist. Die Zeilen darüber sagen, **wie es dazu kam**. Starte das und finde den Aufrufer:
```py error
def first(items):
    return items[0]

def show(title, items):
    print(title, first(items))

show("Books", ["Momo"])
show("Films", [])
```
[en] The list was already empty in the last line of the program. Repair it there, or decide in `show` what should happen with an empty list.
[de] Die Liste war schon in der letzten Zeile des Programms leer. Behebe es dort, oder entscheide in `show`, was bei einer leeren Liste passieren soll.
## turn
[en] `average` crashes for an empty list. Repair the caller `report`: for an empty list it should print `Ben no marks`.
[de] `average` stürzt bei einer leeren Liste ab. Verbessere den Aufrufer `report`: Bei einer leeren Liste soll er `Ben no marks` ausgeben.
```py starter
def average(marks):
    return sum(marks) / len(marks)

def report(name, marks):
    print(name, average(marks))

report("Ann", [1, 2])
report("Ben", [])
```
```py solution
def average(marks):
    return sum(marks) / len(marks)

def report(name, marks):
    if marks:
        print(name, average(marks))
    else:
        print(name, "no marks")

report("Ann", [1, 2])
report("Ben", [])
```
## extra | Halving the search | Die Suche halbieren
[en] A program with 100 steps gives a wrong result. Where is the mistake? Do not check step 1, 2, 3. Look in the middle, at step 50:

- Are the values still right there? Then the mistake is in the second half.
- Are they already wrong? Then it is in the first half.

After 7 looks you have found the step, because 100 can only be halved about 7 times. This is called **binary search**, and it works with programs, broken cables and dictionaries.
[de] Ein Programm mit 100 Schritten liefert ein falsches Ergebnis. Wo ist der Fehler? Prüfe nicht Schritt 1, 2, 3. Sieh in der Mitte nach, bei Schritt 50:

- Stimmen die Werte dort noch? Dann steckt der Fehler in der zweiten Hälfte.
- Sind sie schon falsch? Dann in der ersten.

Nach 7 Blicken hast du den Schritt, denn 100 lässt sich nur etwa 7-mal halbieren. Das heißt **binäre Suche** und klappt mit Programmen, kaputten Kabeln und Wörterbüchern.
