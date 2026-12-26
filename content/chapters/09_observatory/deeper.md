# scope
## why
[en] In your family everybody knows who "Max" is. At school, "Max" may be somebody else. Names only have a meaning in their own place, and with functions it is the same.
[de] In deiner Familie wissen alle, wer "Max" ist. In der Schule ist "Max" vielleicht jemand anders. Namen gelten nur an ihrem Ort, und bei Funktionen ist es genauso.
## lines
```py
star = "Sun"

def night():
    star = "Sirius"
    planet = "Mars"
    print(star, planet)

night()
print(star)
```
[en]
- A global name, at the edge of the file.
- The function is only defined.
- The assignment creates a **new**, local `star`. The global one is just hidden for a moment.
- Also local.
- Python looks inside the function first and finds both names there.
- Now the body runs. At its end, both local names disappear.
- Out here there is only one `star`, and nobody has touched it.
[de]
- Ein globaler Name, ganz außen in der Datei.
- Die Funktion wird nur definiert.
- Die Zuweisung legt ein **neues**, lokales `star` an. Das globale ist nur für einen Moment verdeckt.
- Auch lokal.
- Python sucht zuerst in der Funktion und findet dort beide Namen.
- Jetzt läuft der Rumpf. An seinem Ende verschwinden beide lokalen Namen.
- Hier draußen gibt es nur ein `star`, und niemand hat es angefasst.
## mistakes
[en] **Reading and assigning in the same function.** Because `count` gets a value somewhere in the function, it is local everywhere in it.
[de] **In derselben Funktion lesen und zuweisen.** Weil `count` irgendwo in der Funktion einen Wert bekommt, ist es dort überall lokal.
```py error
count = 0

def step():
    count = count + 1

step()
```
[en] `UnboundLocalError` means: this local name has no value yet. Pass the value in and return the new one.
[de] `UnboundLocalError` heißt: Dieser lokale Name hat noch keinen Wert. Gib den Wert hinein und den neuen mit `return` zurück.
## turn
[en] The program should print 8, but the function throws its result away. Add a `return` and store the result in `total`.
[de] Das Programm soll 8 ausgeben, aber die Funktion wirft ihr Ergebnis weg. Ergänze ein `return` und speichere das Ergebnis in `total`.
```py starter
total = 5

def add(value, more):
    result = value + more

add(total, 3)
print(total)
```
```py solution needs=return
total = 5

def add(value, more):
    result = value + more
    return result

total = add(total, 3)
print(total)
```
## extra | L-E-G-B | L-E-G-B
[en] The search order has a nickname, LEGB:

- **L**ocal: inside the function
- **E**nclosing: in the function around it
- **G**lobal: in the file
- **B**uilt-in: what Python brings along, such as `print` and `len`

As the built-in names come last, you can hide them by accident:
[de] Die Suchreihenfolge hat einen Spitznamen, LEGB:

- **L**ocal: in der Funktion
- **E**nclosing: in der Funktion darum herum
- **G**lobal: in der Datei
- **B**uilt-in: was Python mitbringt, etwa `print` und `len`

Weil die eingebauten Namen zuletzt kommen, kannst du sie versehentlich verdecken:
```py error
max = 10
print(max(3, 8))
```
[en] `max` is now the number 10, and you cannot call a number. Rename your variable, and the built-in one is back.
[de] `max` ist jetzt die Zahl 10, und eine Zahl kann man nicht aufrufen. Benenne deine Variable um, und das eingebaute ist wieder da.

# stack
## why
[en] You are reading a book, the phone rings, and during the call somebody knocks at the door. You deal with the door, then finish the call, then go on reading. Python handles function calls exactly like that.
[de] Du liest ein Buch, das Telefon klingelt, und während des Gesprächs klopft es an der Tür. Du kümmerst dich um die Tür, beendest das Gespräch und liest dann weiter. Genau so geht Python mit Funktionsaufrufen um.
## lines
```py
def square(n):
    return n * n

def add_squares(a, b):
    first = square(a)
    second = square(b)
    return first + second

print(add_squares(2, 3))
```
[en]
- The function at the top of the stack. It gets its own frame twice.
- It returns, and its frame disappears. Below, `add_squares` goes on.
- Its frame lies under that of `square` and waits.
- Pause here, run `square(2)`, come back with 4.
- Pause again, with 3. This is a new frame, the old one is long gone.
- 4 + 9. Now this frame disappears as well.
- The main program was at the bottom all the time.
[de]
- Die Funktion oben auf dem Stapel. Sie bekommt zweimal einen eigenen Frame.
- Sie kehrt zurück, und ihr Frame verschwindet. Darunter macht `add_squares` weiter.
- Ihr Frame liegt unter dem von `square` und wartet.
- Hier Pause, `square(2)` ausführen, mit 4 zurückkommen.
- Wieder Pause, mit 3. Das ist ein neuer Frame, der alte ist längst weg.
- 4 + 9. Jetzt verschwindet auch dieser Frame.
- Das Hauptprogramm lag die ganze Zeit ganz unten.
## mistakes
[en] **Reading the traceback the wrong way round.** The main program stands at the top, the newest frame at the bottom. "Most recent call last" says exactly that.
[de] **Den Traceback falsch herum lesen.** Oben steht das Hauptprogramm, unten der neueste Frame. Genau das heißt "most recent call last".
```py error
def lens(n):
    return 10 / n

def telescope(n):
    return lens(n - 1)

telescope(1)
```
[en] The crash is in `lens`, but `n` became 0 in `telescope`. Each pair of lines in the traceback is one frame of the stack.
[de] Der Absturz ist in `lens`, aber 0 wurde `n` in `telescope`. Jeder Eintrag im Traceback ist ein Frame des Stapels.
## turn
[en] `inside` must only be printed **between** `begin` and `end`. Add one call at the right place.
[de] `inside` soll **zwischen** `begin` und `end` ausgegeben werden. Ergänze einen Aufruf an der richtigen Stelle.
```py starter
def inner():
    print("inside")

def outer():
    print("begin")

    print("end")

outer()
```
```py solution
def inner():
    print("inside")

def outer():
    print("begin")
    inner()
    print("end")

outer()
```
## extra | Looking at the stack | Den Stapel ansehen
[en] A program can look at its own stack. `traceback.print_stack()` shows it without any error. In a big program this answers the question: who called me?
[de] Ein Programm kann seinen eigenen Stapel ansehen. `traceback.print_stack()` zeigt ihn ganz ohne Fehler. In einem großen Programm beantwortet das die Frage: Wer hat mich aufgerufen?
```py run
import inspect

def inner():
    names = [frame.function for frame in inspect.stack()]
    print(names)

def outer():
    inner()

outer()
```
[en] The list begins with the newest frame. The website **Stack Overflow** is named after what happens when the stack becomes too high. You will see that in the next lesson.
[de] Die Liste beginnt mit dem neuesten Frame. Die Website **Stack Overflow** ist nach dem benannt, was passiert, wenn der Stapel zu hoch wird. Das siehst du in der nächsten Lektion.

# recursion
## why
[en] How many people stand in front of you in a long queue? Ask the person in front: "How many are before you?" They ask the next one. The first says "none", and on the way back everybody adds 1.
[de] Wie viele Leute stehen in einer langen Schlange vor dir? Frag die Person vor dir: "Wie viele sind vor dir?" Die fragt die nächste. Ganz vorn heißt es "niemand", und auf dem Rückweg zählt jeder 1 dazu.
## lines
```py
def countdown(n):
    if n == 0:
        print("Go!")
        return
    print(n)
    countdown(n - 1)

countdown(2)
```
[en]
- Three calls, each with its own `n`: 2, 1 and 0.
- The base case. Without it the program would never stop.
- Reached at the third call.
- An empty `return` just ends the function.
- For 2 and 1, print the number first.
- The same function with a smaller problem. Every call comes nearer to 0.
- The first call gets everything going.
[de]
- Drei Aufrufe, jeder mit eigenem `n`: 2, 1 und 0.
- Der Basisfall. Ohne ihn hörte das Programm nie auf.
- Wird beim dritten Aufruf erreicht.
- Ein leeres `return` beendet die Funktion einfach.
- Bei 2 und 1 wird erst die Zahl ausgegeben.
- Dieselbe Funktion mit einem kleineren Problem. Jeder Aufruf kommt der 0 näher.
- Der erste Aufruf bringt alles ins Rollen.
## mistakes
[en] **The base case is jumped over.** From 3 it goes to 1 and then to -1. It is never exactly 0.
[de] **Der Basisfall wird übersprungen.** Von 3 geht es zu 1 und dann zu -1. Genau 0 kommt nie.
```py run
def down(n):
    if n == 0:
        return "done"
    return down(n - 2)

try:
    print(down(3))
except RecursionError:
    print("too deep")
```
[en] Safer: `if n <= 0:`
[de] Sicherer: `if n <= 0:`
---
[en] **The return before the recursive call is missing.** Then the answer gets lost on its way back.
[de] **Das return vor dem rekursiven Aufruf fehlt.** Dann geht die Antwort auf dem Rückweg verloren.
```py run
def last(items):
    if len(items) == 1:
        return items[0]
    last(items[1:])

print(last([1, 2, 3]))
```
## turn
[en] Write `power(base, n)` with recursion: `power(b, 0)` is 1, otherwise it is `b * power(b, n - 1)`. Do not use `**`.
[de] Schreib `power(base, n)` mit Rekursion: `power(b, 0)` ist 1, sonst ist es `b * power(b, n - 1)`. Nimm nicht `**`.
```py starter
def power(base, n):


print(power(2, 5))
print(power(7, 0))
```
```py solution needs=if
def power(base, n):
    if n == 0:
        return 1
    return base * power(base, n - 1)

print(power(2, 5))
print(power(7, 0))
```
## extra | Doing the same work twice | Dieselbe Arbeit doppelt
[en] In the Fibonacci numbers, each number is the sum of the two before it. As recursion it is beautifully short and terribly slow: the same values are worked out again and again.
[de] Bei den Fibonacci-Zahlen ist jede Zahl die Summe der zwei davor. Als Rekursion ist das wunderbar kurz und furchtbar langsam: Dieselben Werte werden immer wieder ausgerechnet.
```py run
calls = [0]

def fib(n):
    calls[0] += 1
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print(fib(20), "with", calls[0], "calls")
```
[en] The cure is a memory: whoever writes down the answers never has to work one out twice. At the racetrack you will learn how to do that in one line.
[de] Das Heilmittel ist ein Gedächtnis: Wer sich die Antworten notiert, muss keine zweimal ausrechnen. Auf der Rennstrecke lernst du, wie das in einer Zeile geht.

# nested
## why
[en] A folder contains files and other folders, and these contain files and folders again. Nobody knows how deep it goes. Two or three loops are not enough, but one function that calls itself is.
[de] Ein Ordner enthält Dateien und andere Ordner, und die enthalten wieder Dateien und Ordner. Niemand weiß, wie tief das geht. Zwei oder drei Schleifen reichen nicht, aber eine Funktion, die sich selbst aufruft, schon.
## lines
```py
def total(items):
    result = 0
    for item in items:
        if isinstance(item, list):
            result += total(item)
        else:
            result += item
    return result

print(total([1, [2, [3]], 4]))
```
[en]
- Three calls: for the whole list, for the inner one, and for `[3]`.
- Each call has its own `result`.
- Go through this level.
- Is this element a box of its own?
- Then let the same function work out its sum. This is the trust that recursion needs.
- Otherwise it is a number.
- Simply add it.
- The sum of this level goes back to the level above. The base case is hidden: a list without lists in it calls nothing.
- 1 + 2 + 3 + 4.
[de]
- Drei Aufrufe: für die ganze Liste, für die innere und für `[3]`.
- Jeder Aufruf hat sein eigenes `result`.
- Geh diese Ebene durch.
- Ist dieses Element selbst eine Kiste?
- Dann lass dieselbe Funktion ihre Summe ausrechnen. Dieses Vertrauen braucht Rekursion.
- Sonst ist es eine Zahl.
- Einfach addieren.
- Die Summe dieser Ebene geht an die Ebene darüber. Der Basisfall ist versteckt: Eine Liste ohne innere Listen ruft nichts auf.
- 1 + 2 + 3 + 4.
## mistakes
[en] **The result of the inner call is ignored.**
[de] **Das Ergebnis des inneren Aufrufs wird ignoriert.**
```py run
def count(items):
    result = 0
    for item in items:
        if isinstance(item, list):
            count(item)
        else:
            result += 1
    return result

print(count([1, [2, 3], 4]))
```
[en] 2 instead of 4: the inner list was counted, but nobody took the number. It has to be `result += count(item)`.
[de] 2 statt 4: Die innere Liste wurde gezählt, aber niemand hat die Zahl genommen. Es muss `result += count(item)` heißen.
## turn
[en] Write `flat(items)`: it returns a new list without nesting. `[1, [2, [3]]]` becomes `[1, 2, 3]`. Tip: `result += other_list` adds all elements of a list.
[de] Schreib `flat(items)`: Es gibt eine neue Liste ohne Verschachtelung zurück. Aus `[1, [2, [3]]]` wird `[1, 2, 3]`. Tipp: `result += andere_liste` fügt alle Elemente einer Liste an.
```py starter
def flat(items):
    result = []

    return result

print(flat([1, [2, [3]]]))
print(flat([[], ["a"], "b"]))
```
```py solution needs=isinstance
def flat(items):
    result = []
    for item in items:
        if isinstance(item, list):
            result += flat(item)
        else:
            result.append(item)
    return result

print(flat([1, [2, [3]]]))
print(flat([[], ["a"], "b"]))
```
## extra | Without recursion | Ohne Rekursion
[en] Everything that recursion can do, a loop with your own stack can do, too. You put the open work on a list and take it off again, until nothing is left.
[de] Alles, was Rekursion kann, kann auch eine Schleife mit einem eigenen Stapel. Du legst offene Arbeit auf eine Liste und nimmst sie wieder herunter, bis nichts mehr da ist.
```py run
def count(items):
    todo, result = [items], 0
    while todo:
        for item in todo.pop():
            if isinstance(item, list):
                todo.append(item)
            else:
                result += 1
    return result

print(count([1, [2, [3, [4]]]]))
```
[en] This version cannot run into a `RecursionError`, however deep the data is. For normal folders and texts, recursion is easier to read.
[de] Diese Fassung kann in keinen `RecursionError` laufen, egal wie tief die Daten sind. Für normale Ordner und Texte ist Rekursion leichter zu lesen.

# asserts
## why
[en] You repair one thing, and another breaks without your noticing. If you write down once what has to be true, the computer can check all of it after every change, in a second.
[de] Du reparierst eine Sache, und eine andere geht unbemerkt kaputt. Wenn du einmal aufschreibst, was stimmen muss, kann der Computer nach jeder Änderung alles prüfen, in einer Sekunde.
## lines
```py
def grade(points):
    if points >= 90:
        return 1
    return 2 if points >= 50 else 3

assert grade(95) == 1
assert grade(90) == 1
assert grade(89) == 2
print("all fine")
```
[en]
- The function that is to be tested. It gets called three times.
- The first border.
- For 95 and 90.
- For 89. The second border at 50 is not tested here yet!
- The normal case.
- Exactly on the border: does it still count?
- Just below it.
- `assert` is silent if everything is right. So this line is only reached without a mistake.
[de]
- Die Funktion, die getestet wird. Sie wird dreimal aufgerufen.
- Die erste Grenze.
- Für 95 und 90.
- Für 89. Die zweite Grenze bei 50 ist hier noch nicht getestet!
- Der normale Fall.
- Genau auf der Grenze: Zählt das noch dazu?
- Knapp darunter.
- `assert` schweigt, wenn alles stimmt. Diese Zeile wird also nur ohne Fehler erreicht.
## mistakes
[en] **Brackets around both parts.** This is a tuple with two elements, it is not empty, and therefore the check is always true.
[de] **Klammern um beide Teile.** Das ist ein Tupel mit zwei Elementen, es ist nicht leer, und darum ist die Prüfung immer wahr.
```py run
assert (1 == 2, "this should fail")
print("nothing happened!")
```
[en] Newer Python versions print a warning here. Write it without brackets: `assert 1 == 2, "text"`.
[de] Neuere Python-Versionen warnen hier. Schreib es ohne Klammern: `assert 1 == 2, "text"`.
---
[en] **Testing the function with itself.** `assert double(4) == double(4)` never finds a mistake. Write the answer that you worked out in your head.
[de] **Die Funktion mit sich selbst testen.** `assert double(4) == double(4)` findet nie einen Fehler. Schreib die Antwort hin, die du im Kopf ausgerechnet hast.
## turn
[en] The function has a mistake at the border: 12-year-olds should be allowed. The tests show it. Repair the function, not the tests.
[de] Die Funktion hat einen Fehler an der Grenze: Wer 12 ist, soll dürfen. Die Tests zeigen es. Verbessere die Funktion, nicht die Tests.
```py starter
def may_ride(age):
    return age > 12

assert not may_ride(11)
assert may_ride(12)
assert may_ride(13)
print("all fine")
```
```py solution needs=>=
def may_ride(age):
    return age >= 12

assert not may_ride(11)
assert may_ride(12)
assert may_ride(13)
print("all fine")
```
## extra | assert is not for users | assert ist nichts für Benutzer
[en] `assert` finds mistakes of the **programmer**. Do not use it to check what people type: if Python is started with `python -O`, all asserts are skipped.

For wrong input, use `if` with a message, or `raise ValueError(...)`, which you will learn in the café.
[de] `assert` findet Fehler beim **Programmieren**. Prüfe damit nicht, was Leute eintippen: Startet man Python mit `python -O`, werden alle asserts übersprungen.

Bei falschen Eingaben nimm `if` mit einer Meldung oder `raise ValueError(...)`, das lernst du im Café.
```py run
def average(numbers):
    assert numbers, "call this only with numbers"
    return sum(numbers) / len(numbers)

print(average([2, 4]))
```
[en] In such places it is useful: it documents what the function relies on.
[de] An solchen Stellen ist es nützlich: Es hält fest, worauf sich die Funktion verlässt.

# pytest
## why
[en] With ten asserts in a row, the first failure hides the other nine. And who remembers to run them? pytest finds all tests by itself, runs each one separately and shows you the values when something is wrong.
[de] Bei zehn asserts hintereinander verdeckt der erste Fehler die anderen neun. Und wer denkt daran, sie zu starten? pytest findet alle Tests selbst, führt jeden einzeln aus und zeigt dir die Werte, wenn etwas nicht stimmt.
## lines
```py show
from stars import brightest

def test_finds_the_brightest():
    stars = {"Sirius": -1.5, "Vega": 0.0}
    assert brightest(stars) == "Sirius"

def test_no_stars():
    assert brightest({}) is None
```
[en]
- The test file imports the function from your program `stars.py`.
- The name begins with `test_`, so pytest finds it. The rest says what is being tested.
- First prepare what you need.
- Then one call and one expectation: the smallest number is the brightest star.
- A second test of its own. It runs even if the first one fails.
- The edge case: what should happen with nothing at all? The test decides it.
[de]
- Die Testdatei importiert die Funktion aus deinem Programm `stars.py`.
- Der Name beginnt mit `test_`, darum findet pytest ihn. Der Rest sagt, was getestet wird.
- Erst vorbereiten, was du brauchst.
- Dann ein Aufruf und eine Erwartung: Die kleinste Zahl ist der hellste Stern.
- Ein zweiter, eigener Test. Er läuft auch, wenn der erste scheitert.
- Der Randfall: Was soll bei gar nichts passieren? Der Test legt es fest.
## mistakes
[en] **pytest says "no tests ran".** Then a name is wrong. The file must be called `test_....py`, and the function must begin with `test_` as well.
[de] **pytest sagt "no tests ran".** Dann stimmt ein Name nicht. Die Datei muss `test_....py` heißen, und auch die Funktion muss mit `test_` beginnen.
```py show
# stars_check.py        <- not found
def check_even():     # <- not found either
    assert is_even(4)
```
---
[en] **A test without assert.** It always passes, whatever the function returns.
[de] **Ein Test ohne assert.** Er besteht immer, egal was die Funktion liefert.
```py run
def is_even(n):
    return n % 2 == 1

def test_even():
    is_even(4) == True

test_even()
print("passed, although is_even is wrong")
```
## turn
[en] pytest calls every test function by itself. Do it by hand here: complete the test with an `assert` that `double(3)` is 6. It fails at first, so repair `double`, too.
[de] pytest ruft jede Testfunktion selbst auf. Mach es hier von Hand: Ergänze im Test ein `assert`, dass `double(3)` gleich 6 ist. Es scheitert erst, also verbessere auch `double`.
```py starter
def double(n):
    return n + 2

def test_double():
    assert double(2) == 4

test_double()
print("passed", double(3))
```
```py solution needs=assert+double(3)
def double(n):
    return n * 2

def test_double():
    assert double(2) == 4
    assert double(3) == 6

test_double()
print("passed", double(3))
```
## extra | Red, green, tidy | Rot, grün, aufräumen
[en] Writing the test first has a name: **test-driven development**. It has three steps, again and again:

- **red:** write a small test. It fails, because the function does not exist yet.
- **green:** write the simplest code that makes it pass.
- **tidy:** improve the code. The test makes sure that nothing breaks.

Useful options of pytest: `-x` stops at the first failure, `-k star` runs only the tests with "star" in their name, and `--lf` repeats those that failed last time.
[de] Den Test zuerst zu schreiben hat einen Namen: **testgetriebene Entwicklung**. Sie hat drei Schritte, immer wieder:

- **rot:** Schreib einen kleinen Test. Er scheitert, denn die Funktion gibt es noch nicht.
- **grün:** Schreib den einfachsten Code, mit dem er besteht.
- **aufräumen:** Verbessere den Code. Der Test passt auf, dass nichts kaputtgeht.

Nützliche Optionen von pytest: `-x` hält beim ersten Fehler an, `-k star` startet nur Tests mit "star" im Namen, und `--lf` wiederholt die, die zuletzt gescheitert sind.

# global
## why
[en] Imagine a whiteboard on which everybody in the house may write and wipe. One day the wrong number is on it, and nobody knows who did it. Global variables that everybody changes are such a whiteboard.
[de] Stell dir eine Tafel vor, auf der alle im Haus schreiben und wischen dürfen. Eines Tages steht die falsche Zahl darauf, und niemand weiß, wer es war. Globale Variablen, die alle ändern, sind so eine Tafel.
## lines
```py
BONUS = 5

def add_star(points, stars):
    return points + BONUS, stars + 1

points, stars = 10, 0
points, stars = add_star(points, stars)
points, stars = add_star(points, stars)
print(points, stars)
```
[en]
- A constant. Everybody reads it, nobody changes it. That is fine.
- What the function needs comes in here.
- What it has changed goes out here, as two values.
- The state of the game lies in one place.
- Here you can see it: this line changes both values.
- And once more, with the new values.
- No surprise possible.
[de]
- Eine Konstante. Alle lesen sie, niemand ändert sie. Das ist in Ordnung.
- Was die Funktion braucht, kommt hier hinein.
- Was sie geändert hat, geht hier hinaus, als zwei Werte.
- Der Zustand des Spiels liegt an einer Stelle.
- Hier ist es zu sehen: Diese Zeile ändert beide Werte.
- Und noch einmal, mit den neuen Werten.
- Keine Überraschung möglich.
## mistakes
[en] **A test spoils the next one.** With global state, the result depends on what ran before.
[de] **Ein Test verdirbt den nächsten.** Bei globalem Zustand hängt das Ergebnis davon ab, was vorher lief.
```py run
log = []

def visit(name):
    log.append(name)
    return len(log)

print(visit("Ann"))
print(visit("Ann"))
```
[en] The same call gives two different answers. Notice that `global` is not even needed here: the list is not assigned, but changed.
[de] Derselbe Aufruf gibt zwei verschiedene Antworten. Beachte: `global` ist hier gar nicht nötig, denn die Liste wird nicht zugewiesen, sondern verändert.
## turn
[en] Rewrite `heat` without `global`: it takes the temperature as a parameter and returns the new one. At the end, print `heat(0)` as well.
[de] Schreib `heat` ohne `global`: Es nimmt die Temperatur als Parameter und gibt die neue zurück. Gib am Ende auch noch `heat(0)` aus.
```py starter
temperature = 20

def heat():
    global temperature
    temperature += 5

heat()
print(temperature)
```
```py solution needs=return
temperature = 20

def heat(degrees):
    return degrees + 5

temperature = heat(temperature)
print(temperature)
print(heat(0))
```
## extra | Where should the state live? | Wohin mit dem Zustand?
[en] Every game has a state: points, lives, positions. There are three good places for it:

- a few values: local variables in `main()`, passed on to the functions
- several values that belong together: one dictionary
- many values with functions of their own: an object

The third way is the most common one in big programs. It is the topic of the next building, the café.
[de] Jedes Spiel hat einen Zustand: Punkte, Leben, Positionen. Dafür gibt es drei gute Orte:

- wenige Werte: lokale Variablen in `main()`, die an die Funktionen gehen
- mehrere Werte, die zusammengehören: ein Dictionary
- viele Werte mit eigenen Funktionen: ein Objekt

Der dritte Weg ist in großen Programmen der häufigste. Er ist das Thema des nächsten Gebäudes, des Cafés.
```py run
def play(state):
    state["points"] += 10
    state["lives"] -= 1

game = {"points": 0, "lives": 3}
play(game)
print(game)
```
