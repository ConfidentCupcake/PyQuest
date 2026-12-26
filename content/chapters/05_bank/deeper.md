# for
## why
[en] Counting 500 coins, writing 30 invitations: doing the same thing again and again is boring for people and easy for computers. You write the step once, and a loop repeats it.
[de] 500 Münzen zählen, 30 Einladungen schreiben: Immer dasselbe zu tun ist für Menschen langweilig und für Computer leicht. Du schreibst den Schritt einmal, und eine Schleife wiederholt ihn.
## lines
```py
total = 0
for coin in [2, 5, 1]:
    total += coin
    print("coin", coin)
print("total", total)
```
[en]
- Nothing counted yet.
- `coin` becomes 2, then 5, then 1. The block below runs once for each.
- Every coin is added.
- This is part of the block, so it appears three times.
- Not indented: this comes once, after the loop.
[de]
- Noch ist nichts gezählt.
- `coin` wird 2, dann 5, dann 1. Der Block darunter läuft jedes Mal einmal.
- Jede Münze kommt dazu.
- Das gehört zum Block, erscheint also dreimal.
- Nicht eingerückt: Das kommt einmal, nach der Schleife.
## mistakes
[en] **The wrong indentation.** The last line belongs to the loop here, so it comes too often.
[de] **Die falsche Einrückung.** Die letzte Zeile gehört hier zur Schleife, also kommt sie zu oft.
```py run
total = 0
for coin in [2, 5]:
    total += coin
    print("total", total)
```
---
[en] **Looping over a number.** A number has no elements that `for` could take.
[de] **Über eine Zahl laufen.** Eine Zahl hat keine Elemente, die `for` nehmen könnte.
```py error
for i in 5:
    print(i)
```
[en] You want `range(5)`. It comes in the next lesson.
[de] Gemeint ist `range(5)`. Das kommt in der nächsten Lektion.
## turn
[en] Print every name with a greeting: `Hi Ann`, `Hi Ben`, `Hi Cem`, each in its own line. Use a loop.
[de] Begrüße jeden Namen: `Hi Ann`, `Hi Ben`, `Hi Cem`, jeder in einer eigenen Zeile. Nimm eine Schleife.
```py starter
names = ["Ann", "Ben", "Cem"]

```
```py solution needs=for
names = ["Ann", "Ben", "Cem"]
for name in names:
    print("Hi", name)
```
## extra | After the loop | Nach der Schleife
[en] The variable of the loop stays alive afterwards. It keeps its last value.
[de] Die Variable der Schleife lebt danach weiter. Sie behält ihren letzten Wert.
```py run
for letter in "abc":
    pass
print(letter)
```
[en] If the list is empty, the block never runs, and then the variable does not even exist. So do not rely on it.

Good names help: `for coin in coins` says more than `for i in x`. One coin, many coins.
[de] Ist die Liste leer, läuft der Block nie, und dann gibt es die Variable gar nicht. Verlass dich also nicht darauf.

Gute Namen helfen: `for coin in coins` sagt mehr als `for i in x`. Eine Münze, viele Münzen.

# range
## why
[en] A countdown, ten rounds of a game, all even house numbers: often there is no list, just counting. `range` makes the numbers for you.
[de] Ein Countdown, zehn Runden in einem Spiel, alle geraden Hausnummern: Oft gibt es keine Liste, es wird nur gezählt. `range` macht dir die Zahlen.
## lines
```py
for n in range(3, 0, -1):
    print(n)
print("Go!")
print(list(range(1, 6)))
print(sum(range(1, 101)))
```
[en]
- Start at 3, step -1, stop before 0.
- 3, 2, 1. The 0 is not reached.
- After the countdown.
- From 1 to 5, because the end never counts.
- All numbers from 1 to 100 added up, in one line.
[de]
- Beginn bei 3, Schritt -1, Halt vor 0.
- 3, 2, 1. Die 0 wird nicht erreicht.
- Nach dem Countdown.
- Von 1 bis 5, denn das Ende zählt nie mit.
- Alle Zahlen von 1 bis 100 addiert, in einer Zeile.
## mistakes
[en] **One too few.** If you want 1 to 5, the end has to be 6.
[de] **Eine zu wenig.** Wer 1 bis 5 will, braucht als Ende die 6.
```py run
print(list(range(1, 5)))
print(list(range(1, 6)))
```
---
[en] **Counting down without a step.** `range(5, 1)` is empty, because it counts up and is already past the end. No error, the loop simply never runs.
[de] **Rückwärts ohne Schritt.** `range(5, 1)` ist leer, denn es zählt aufwärts und ist schon hinter dem Ende. Kein Fehler, die Schleife läuft einfach nie.
```py run
print(list(range(5, 1)))
print(list(range(5, 1, -1)))
```
## turn
[en] Read a number n. Print all numbers from 1 to n, each in its own line. n counts, too.
[de] Lies eine Zahl n ein. Gib alle Zahlen von 1 bis n aus, jede in einer eigenen Zeile. Auch n selbst zählt mit.
```py starter
n = int(input())

```
```py solution input=3 input=5 needs=range
n = int(input())
for number in range(1, n + 1):
    print(number)
```
## extra | A range is not a list | Ein range ist keine Liste
[en] `range(1_000_000_000)` needs hardly any memory. It only stores start, end and step, and works out each number when it is needed.
[de] `range(1_000_000_000)` braucht kaum Speicher. Es merkt sich nur Anfang, Ende und Schritt und rechnet jede Zahl erst aus, wenn sie gebraucht wird.
```py run
big = range(0, 1_000_000_000, 5)
print(len(big), big[-1])
print(35 in big, 36 in big)
```
[en] Even `in` is quick here: Python calculates the answer instead of searching. The `_` in a number only helps you to read it.
[de] Sogar `in` geht hier schnell: Python berechnet die Antwort, statt zu suchen. Das `_` in einer Zahl hilft nur beim Lesen.

# while
## why
[en] Roll the dice until a six comes. Save money until it is enough. Nobody knows beforehand how many rounds that takes. For this there is `while`.
[de] Würfeln, bis eine Sechs kommt. Sparen, bis das Geld reicht. Niemand weiß vorher, wie viele Runden das dauert. Dafür gibt es `while`.
## lines
```py
saved = 10
weeks = 0
while saved < 50:
    saved *= 2
    weeks += 1
print(weeks, saved)
```
[en]
- You begin with 10.
- No week has passed.
- The question before every round: still below 50? After the third round the answer is no.
- The money doubles every week.
- One week more.
- After 3 weeks there are 80. The loop only asks at the start of a round, so it can be more than 50.
[de]
- Du beginnst mit 10.
- Noch ist keine Woche vergangen.
- Die Frage vor jeder Runde: noch unter 50? Nach der dritten Runde ist die Antwort Nein.
- Das Geld verdoppelt sich jede Woche.
- Eine Woche mehr.
- Nach 3 Wochen sind es 80. Gefragt wird nur am Anfang einer Runde, darum darf es mehr als 50 sein.
## mistakes
[en] **Nothing changes the condition.** Then the loop never ends. Here `n` is never counted down:
[de] **Nichts ändert die Bedingung.** Dann endet die Schleife nie. Hier wird `n` nie heruntergezählt:
```py show
n = 3
while n > 0:
    print(n)
```
[en] Before you run a `while`, ask yourself: which line makes the condition false one day?
[de] Frag dich vor dem Start eines `while`: Welche Zeile macht die Bedingung irgendwann falsch?
---
[en] **Waiting for an exact value** that is jumped over. 10, 7, 4, 1, -2: it is never 0.
[de] **Auf einen genauen Wert warten,** der übersprungen wird. 10, 7, 4, 1, -2: Nie ist es 0.
```py run
n = 10
while n > 0:   # with n != 0 this would never end
    n -= 3
print(n)
```
## turn
[en] A ball drops from 100 cm. Each time it bounces back to half the height (use `//`). Print how many bounces it takes until it is below 10 cm.
[de] Ein Ball fällt aus 100 cm Höhe. Jedes Mal springt er nur halb so hoch zurück (nimm `//`). Gib aus, nach wie vielen Sprüngen er unter 10 cm bleibt.
```py starter
height = 100
bounces = 0

print(bounces)
```
```py solution needs=while
height = 100
bounces = 0
while height >= 10:
    height //= 2
    bounces += 1
print(bounces)
```
## extra | An unsolved riddle | Ein ungelöstes Rätsel
[en] Take any number. If it is even, halve it. If it is odd, take it times 3 plus 1. Repeat. Do you always arrive at 1?
[de] Nimm irgendeine Zahl. Ist sie gerade, halbiere sie. Ist sie ungerade, nimm sie mal 3 plus 1. Wiederhole das. Kommst du immer bei 1 an?
```py run
n = 7
while n != 1:
    print(n, end=" ")
    if n % 2 == 0:
        n //= 2
    else:
        n = n * 3 + 1
print(n)
```
[en] Computers have tried this with an enormous amount of numbers, and it always worked. But nobody has been able to prove it for all of them. It is called the **Collatz problem**.
[de] Computer haben das mit riesig vielen Zahlen probiert, und es hat immer geklappt. Aber niemand konnte es bisher für alle beweisen. Es heißt **Collatz-Problem**.

# break
## why
[en] You look for your key in ten drawers. When you find it in the third, you stop. And an empty drawer you skip at once. Loops can do both.
[de] Du suchst deinen Schlüssel in zehn Schubladen. Findest du ihn in der dritten, hörst du auf. Und eine leere Schublade überspringst du sofort. Schleifen können beides.
## lines
```py
drawers = ["sock", "", "key", "pen"]
for thing in drawers:
    if thing == "":
        continue
    print("found:", thing)
    if thing == "key":
        break
print("done")
```
[en]
- Four drawers. The second one is empty.
- Take one thing after the other.
- Is the drawer empty?
- Then go straight to the next round. The lines below are skipped.
- So this appears for `sock` and `key`, but not for the empty drawer.
- Is it the key?
- Then leave the loop completely. The pen is never looked at.
- The program goes on here.
[de]
- Vier Schubladen. Die zweite ist leer.
- Nimm ein Ding nach dem anderen.
- Ist die Schublade leer?
- Dann sofort weiter mit der nächsten Runde. Die Zeilen darunter werden übersprungen.
- Darum erscheint das bei `sock` und `key`, aber nicht bei der leeren Schublade.
- Ist es der Schlüssel?
- Dann verlass die Schleife ganz. Der Stift wird nie angesehen.
- Hier geht das Programm weiter.
## mistakes
[en] **break outside a loop.** It belongs into a loop, usually inside an `if`.
[de] **break außerhalb einer Schleife.** Es gehört in eine Schleife, meist in ein `if`.
```py error
n = 5
if n > 3:
    break
```
---
[en] **continue before counting on.** In a `while` loop this can lead to an endless loop:
[de] **continue vor dem Weiterzählen.** In einer `while`-Schleife kann das endlos werden:
```py show
n = 0
while n < 5:
    if n == 2:
        continue      # n stays 2 forever
    print(n)
    n += 1
```
[en] Count on before the `continue`, or use `for`, which counts by itself.
[de] Zähl vor dem `continue` weiter, oder nimm `for`, das zählt von allein.
## turn
[en] Go through the numbers and print them one per line, but stop as soon as a negative number comes. It is not printed.
[de] Geh die Zahlen durch und gib jede in einer Zeile aus, aber hör auf, sobald eine negative kommt. Sie wird nicht mehr ausgegeben.
```py starter
numbers = [4, 8, 1, -3, 7]

```
```py solution needs=break
numbers = [4, 8, 1, -3, 7]
for number in numbers:
    if number < 0:
        break
    print(number)
```
## extra | else after a loop | else nach einer Schleife
[en] A loop may have an `else`. It runs only if the loop was **not** left with `break`. That is handy when you search for something.
[de] Eine Schleife darf ein `else` haben. Es läuft nur, wenn die Schleife **nicht** mit `break` verlassen wurde. Beim Suchen ist das praktisch.
```py run
for n in range(2, 13):
    if 13 % n == 0:
        print("can be divided by", n)
        break
else:
    print("13 is a prime number")
```
[en] Many people do not know this form. If you use it, a short comment is friendly.
[de] Viele kennen diese Form nicht. Wenn du sie nutzt, ist ein kurzer Kommentar nett.

# collect
## why
[en] How much is in the bank vault? What is the longest name? How many of them are correct? All these questions have the same answer: go through everything and keep something in mind.
[de] Wie viel liegt im Tresor? Welcher Name ist der längste? Wie viele sind richtig? All diese Fragen haben dieselbe Antwort: alles durchgehen und sich dabei etwas merken.
## lines
```py
prices = [5, 12, 3, 9]
cheap = []
highest = 0
for price in prices:
    if price < 10:
        cheap.append(price)
    if price > highest:
        highest = price
print(cheap, highest)
```
[en]
- Four prices.
- An empty list for the results.
- The highest price so far. Nothing was seen yet, so 0.
- One price after the other.
- Is it cheap?
- Then collect it.
- Is it higher than everything before?
- Then remember it. 5 comes first, then 12 beats it.
- After the loop, both results are ready.
[de]
- Vier Preise.
- Eine leere Liste für die Ergebnisse.
- Der bisher höchste Preis. Noch wurde nichts angesehen, also 0.
- Ein Preis nach dem anderen.
- Ist er günstig?
- Dann sammle ihn.
- Ist er höher als alles davor?
- Dann merk ihn dir. Zuerst kommt 5, dann schlägt ihn die 12.
- Nach der Schleife sind beide Ergebnisse fertig.
## mistakes
[en] **The start value is inside the loop.** Then everything begins again in every round.
[de] **Der Startwert steht in der Schleife.** Dann beginnt in jeder Runde alles von vorn.
```py run
for price in [5, 12, 3]:
    total = 0
    total += price
print(total)
```
---
[en] **The wrong start value for the smallest one.** With 0 as a start, no price can ever be smaller.
[de] **Der falsche Startwert beim Kleinsten.** Mit 0 am Anfang kann kein Preis je kleiner sein.
```py run
lowest = 0
for price in [5, 12, 3]:
    if price < lowest:
        lowest = price
print(lowest)
```
[en] Begin with the first element: `lowest = prices[0]`.
[de] Beginne mit dem ersten Element: `lowest = prices[0]`.
## turn
[en] Count how many words have more than 4 letters, and print the number.
[de] Zähle, wie viele Wörter mehr als 4 Buchstaben haben, und gib die Anzahl aus.
```py starter
words = ["gold", "silver", "coin", "vault", "money"]

```
```py solution needs=for,len
words = ["gold", "silver", "coin", "vault", "money"]
count = 0
for word in words:
    if len(word) > 4:
        count += 1
print(count)
```
## extra | Building long texts | Lange Texte bauen
[en] You can build a text with `+=`. For a few pieces that is fine. With many thousands, a new text is made again and again. Then collect the pieces in a list and join them once at the end.
[de] Einen Text kannst du mit `+=` aufbauen. Bei ein paar Stücken ist das gut so. Bei vielen Tausend entsteht jedes Mal ein neuer Text. Dann sammle die Stücke in einer Liste und füge sie am Ende einmal zusammen.
```py run
parts = []
for n in range(1, 6):
    parts.append(str(n * n))
print(", ".join(parts))
```
[en] A nice side effect: there is no comma too many at the end.
[de] Ein netter Nebeneffekt: Am Ende steht kein Komma zu viel.

# nested
## why
[en] A chessboard has rows, and every row has squares. A timetable has days, and every day has lessons. Whenever something has two directions, one loop goes inside another.
[de] Ein Schachbrett hat Reihen, und jede Reihe hat Felder. Ein Stundenplan hat Tage, und jeder Tag hat Stunden. Immer wenn etwas zwei Richtungen hat, steckt eine Schleife in der anderen.
## lines
```py
for row in range(2):
    line = ""
    for column in range(3):
        line += str(row + column) + " "
    print(line)
```
[en]
- The outer loop: 2 rows, number 0 and 1.
- Every row starts empty.
- The inner loop runs completely for each row: 0, 1, 2, and then again 0, 1, 2.
- This line runs 2 times 3, so 6 times.
- Indented like the inner `for`: it comes once per row.
[de]
- Die äußere Schleife: 2 Reihen, Nummer 0 und 1.
- Jede Reihe beginnt leer.
- Die innere Schleife läuft für jede Reihe ganz durch: 0, 1, 2 und dann noch einmal 0, 1, 2.
- Diese Zeile läuft 2 mal 3, also 6-mal.
- Eingerückt wie das innere `for`: Sie kommt einmal pro Reihe.
## mistakes
[en] **The same name twice.** The inner loop overwrites the variable of the outer one.
[de] **Zweimal derselbe Name.** Die innere Schleife überschreibt die Variable der äußeren.
```py run
for i in range(2):
    for i in range(3):
        pass
    print("row", i)
```
[en] Use different, clear names: `row` and `column`.
[de] Nimm verschiedene, klare Namen: `row` und `column`.
---
[en] **print at the wrong level.** Here the new line comes after every number instead of after every row.
[de] **print auf der falschen Ebene.** Hier kommt die neue Zeile nach jeder Zahl statt nach jeder Reihe.
```py run
for row in range(2):
    for column in range(2):
        print(row, column, end=" ")
        print()
```
## turn
[en] Draw a rectangle of `#` with 3 rows and 5 columns, using two loops. Tip: `print("#", end="")` stays in the line.
[de] Zeichne mit zwei Schleifen ein Rechteck aus `#` mit 3 Reihen und 5 Spalten. Tipp: `print("#", end="")` bleibt in der Zeile.
```py starter

```
```py solution needs=for
for row in range(3):
    for column in range(5):
        print("#", end="")
    print()
```
## extra | How often does it run? | Wie oft läuft das?
[en] Loops inside loops multiply. 100 rows with 100 columns are 10,000 steps, and with a third loop it would be a million.
[de] Schleifen in Schleifen multiplizieren sich. 100 Reihen mit 100 Spalten sind 10.000 Schritte, und mit einer dritten Schleife wäre es eine Million.
```py run
steps = 0
for a in range(100):
    for b in range(100):
        steps += 1
print(steps)
```
[en] A computer does a million steps quickly. But if you double the size of a square, there are four times as many steps. How to deal with that is what you learn at the racetrack in the Harbour.

`break` only leaves the **inner** loop, by the way.
[de] Eine Million Schritte schafft ein Computer schnell. Aber wenn du die Seite eines Quadrats verdoppelst, sind es viermal so viele. Wie man damit umgeht, lernst du auf der Rennstrecke im Hafen.

`break` verlässt übrigens nur die **innere** Schleife.

# helpers
## why
[en] Number a list, walk through two lists together, find the largest value: everybody needs that all the time. So Python has it built in, and your loops become shorter and clearer.
[de] Eine Liste nummerieren, zwei Listen gemeinsam durchgehen, den größten Wert finden: Das braucht jeder ständig. Darum hat Python es eingebaut, und deine Schleifen werden kürzer und klarer.
## lines
```py
names = ["Ann", "Ben"]
points = [70, 95]
for place, name in enumerate(names, start=1):
    print(place, name)
for name, score in zip(names, points):
    print(name, score)
print(max(points), any([70 > 90, 95 > 90]))
```
[en]
- Two names.
- The points in the same order.
- `enumerate` hands out pairs: a number and an element. Two names catch them.
- The numbers begin at 1, as we wanted.
- `zip` takes one element from each list, like a zip fastener.
- Name and points belong together.
- The best result, and: is at least one above 90?
[de]
- Zwei Namen.
- Die Punkte in derselben Reihenfolge.
- `enumerate` liefert Paare: eine Nummer und ein Element. Zwei Namen fangen sie auf.
- Die Nummern beginnen bei 1, wie gewünscht.
- `zip` nimmt aus jeder Liste ein Element, wie ein Reißverschluss.
- Name und Punkte gehören zusammen.
- Das beste Ergebnis, und: Ist mindestens eines über 90?
## mistakes
[en] **Different lengths.** `zip` stops at the end of the shorter list, without a word.
[de] **Verschiedene Längen.** `zip` hört am Ende der kürzeren Liste auf, ohne etwas zu sagen.
```py run
for name, score in zip(["Ann", "Ben", "Cem"], [70, 95]):
    print(name, score)
```
[en] If that would be a mistake, write `zip(a, b, strict=True)`. Then Python reports it.
[de] Wenn das ein Fehler wäre, schreib `zip(a, b, strict=True)`. Dann meldet Python ihn.
---
[en] **max of an empty list.** There is no largest value.
[de] **max einer leeren Liste.** Es gibt keinen größten Wert.
```py error
print(max([]))
```
[en] `max([], default=0)` gives a value for this case.
[de] `max([], default=0)` liefert für diesen Fall einen Wert.
## turn
[en] Number the tasks, starting with 1: `1. eat`, `2. sleep`, `3. code`. Use `enumerate`.
[de] Nummeriere die Aufgaben, beginnend mit 1: `1. eat`, `2. sleep`, `3. code`. Nimm `enumerate`.
```py starter
tasks = ["eat", "sleep", "code"]

```
```py solution needs=enumerate
tasks = ["eat", "sleep", "code"]
for number, task in enumerate(tasks, start=1):
    print(f"{number}. {task}")
```
## extra | any and all with nothing | any und all mit nichts
[en] What is `all([])`? There is no element that could be false, so the answer is `True`. And `any([])` is `False`, because there is no true one.
[de] Was ist `all([])`? Es gibt kein Element, das falsch sein könnte, also ist die Antwort `True`. Und `any([])` ist `False`, weil es kein wahres gibt.
```py run
print(all([]), any([]))
print(list(zip("ab", [1, 2], [True, False])))
print(max(["fig", "banana", "kiwi"], key=len))
```
[en] `zip` also takes three lists or more. And `key=len` tells `max` what to compare: here the length, not the alphabet.
[de] `zip` nimmt auch drei oder mehr Listen. Und `key=len` sagt `max`, was es vergleichen soll: hier die Länge, nicht das Alphabet.

# sorting
## why
[en] A high score list, a phone book, the cheapest offer first: sorted things are easier to read and quicker to search. Sorting is one of the oldest jobs of computers.
[de] Eine Bestenliste, ein Telefonbuch, das günstigste Angebot zuerst: Sortiertes liest sich leichter und lässt sich schneller durchsuchen. Sortieren ist eine der ältesten Aufgaben von Computern.
## lines
```py
points = [40, 95, 70]
best = sorted(points, reverse=True)
print(points)
print(best[:2])
points.sort()
print(points)
```
[en]
- Three results, in the order in which people finished.
- `sorted` builds a new list. `reverse=True` puts the largest first.
- The old list is still in its old order.
- A slice of the new one: the two best.
- `sort()` changes the list itself.
- Now the old order is gone for good.
[de]
- Drei Ergebnisse, in der Reihenfolge, in der die Leute fertig wurden.
- `sorted` baut eine neue Liste. `reverse=True` stellt das Größte nach vorn.
- Die alte Liste hat noch ihre alte Reihenfolge.
- Ein Slice der neuen: die zwei besten.
- `sort()` ändert die Liste selbst.
- Jetzt ist die alte Reihenfolge für immer weg.
## mistakes
[en] **Texts that look like numbers.** They are sorted by their first character.
[de] **Texte, die wie Zahlen aussehen.** Sie werden nach dem ersten Zeichen sortiert.
```py run
print(sorted(["10", "9", "100"]))
print(sorted([10, 9, 100]))
```
---
[en] **Mixed types.** Python cannot say whether a text or a number comes first.
[de] **Gemischte Typen.** Python kann nicht sagen, ob ein Text oder eine Zahl zuerst kommt.
```py error
print(sorted([3, "two", 1]))
```
## turn
[en] Print the names in alphabetical order, one per line. The list itself must stay as it is, so the last line still prints `Cem`.
[de] Gib die Namen alphabetisch aus, einen pro Zeile. Die Liste selbst soll bleiben, wie sie ist, darum gibt die letzte Zeile immer noch `Cem` aus.
```py starter
names = ["Cem", "Ann", "Ben"]

print(names[0])
```
```py solution needs=sorted
names = ["Cem", "Ann", "Ben"]
for name in sorted(names):
    print(name)
print(names[0])
```
## extra | Sorting by something else | Nach etwas anderem sortieren
[en] `key` names a function that is asked for every element. Its answers are compared, but the elements themselves are sorted.
[de] `key` nennt eine Funktion, die für jedes Element befragt wird. Verglichen werden ihre Antworten, sortiert werden die Elemente selbst.
```py run
words = ["pear", "Fig", "apple", "Kiwi"]
print(sorted(words))
print(sorted(words, key=str.lower))
print(sorted(words, key=len))
```
[en] `pear` and `Kiwi` are equally long. They keep the order they had before: Python's sorting is **stable**. This way you can sort by two things, one after the other.
[de] `pear` und `Kiwi` sind gleich lang. Sie behalten ihre Reihenfolge von vorher: Pythons Sortieren ist **stabil**. So kannst du nacheinander nach zwei Dingen sortieren.

# validate
## why
[en] People mistype, press Enter too early or write "seven" instead of 7. A good program does not crash then. It explains and asks again.
[de] Menschen vertippen sich, drücken zu früh Enter oder schreiben "sieben" statt 7. Ein gutes Programm stürzt dann nicht ab. Es erklärt und fragt noch einmal.
## lines
```py run input=ten,3
while True:
    text = input("How many? ")
    try:
        count = int(text)
        break
    except ValueError:
        print("Digits, please.")
print("OK:", count)
```
[en]
- An endless loop on purpose. It ends with `break`.
- First somebody types `ten`, then `3`.
- From here on an error is allowed to happen.
- With `ten` this fails, and Python jumps to `except` at once.
- So this line is only reached if everything worked.
- It catches exactly this kind of error.
- A friendly hint, then the loop starts again.
- Here `count` is certainly a number.
[de]
- Eine absichtliche Endlosschleife. Sie endet mit `break`.
- Zuerst tippt jemand `ten`, dann `3`.
- Ab hier darf ein Fehler passieren.
- Bei `ten` geht das schief, und Python springt sofort zu `except`.
- Diese Zeile wird also nur erreicht, wenn alles geklappt hat.
- Fängt genau diese Art von Fehler.
- Ein freundlicher Hinweis, dann beginnt die Schleife von vorn.
- Hier ist `count` ganz sicher eine Zahl.
## mistakes
[en] **except without a name.** It catches everything, even your own typing mistakes, and hides them.
[de] **except ohne Namen.** Es fängt alles, sogar deine eigenen Tippfehler, und versteckt sie.
```py run
try:
    number = int("5")
    print(nubmer)
except:
    print("That is not a number.")
```
[en] 5 is a number! The real mistake is `nubmer`. With `except ValueError:` you would have seen it.
[de] 5 ist eine Zahl! Der wahre Fehler ist `nubmer`. Mit `except ValueError:` hättest du ihn gesehen.
---
[en] **Too much in the try block.** Put only the line into it that may fail. Then you know exactly what the `except` is for.
[de] **Zu viel im try-Block.** Schreib nur die Zeile hinein, die schiefgehen darf. Dann weißt du genau, wofür das `except` da ist.
## turn
[en] Ask until the answer is a number, then print its double. Print nothing for wrong answers.
[de] Frag so lange, bis die Antwort eine Zahl ist, und gib dann das Doppelte aus. Bei falschen Antworten gibst du nichts aus.
```py starter
while True:
    text = input()

print(number * 2)
```
```py solution input=abc,7 input=x,,12 needs=except,ValueError
while True:
    text = input()
    try:
        number = int(text)
        break
    except ValueError:
        pass
print(number * 2)
```
## extra | Ask first or try first? | Erst fragen oder erst probieren?
[en] You could check with `text.isdigit()` before converting. That works for `7`, but says no to `-7`. The people who wrote `int()` have already thought of all cases.

That is why Python programmers like to say: it is easier to ask for forgiveness than for permission. Just try it, and catch the error.
[de] Du könntest vor dem Umwandeln mit `text.isdigit()` prüfen. Das klappt bei `7`, sagt aber Nein zu `-7`. Wer `int()` geschrieben hat, hat schon an alle Fälle gedacht.

Darum sagt man in der Python-Welt gern: Um Verzeihung zu bitten ist leichter, als um Erlaubnis zu fragen. Probier es einfach, und fang den Fehler ab.
```py run
print("7".isdigit(), "-7".isdigit(), " 7 ".isdigit())
print(int("-7"), int(" 7 "))
```

# secrets
## why
[en] Dice in a game should surprise you. A password should surprise even somebody with a huge computer. Those are two different kinds of chance, and mixing them up is dangerous.
[de] Würfel im Spiel sollen dich überraschen. Ein Passwort soll sogar jemanden mit einem riesigen Computer überraschen. Das sind zwei verschiedene Arten von Zufall, und sie zu verwechseln ist gefährlich.
## lines
```py
import random
random.seed(7)
rolls = []
for _ in range(3):
    rolls.append(random.randint(1, 6))
random.seed(7)
print(random.randint(1, 6) == rolls[0])
```
[en]
- The box with the tools for chance.
- The seed sets the starting point of the formula.
- Three rolls are collected.
- Three rounds.
- They look random, but with this seed they are the same every time.
- The same starting point again.
- And the first roll comes back. Somebody who knows the seed knows everything.
[de]
- Die Kiste mit den Werkzeugen für den Zufall.
- Der Seed legt den Startpunkt der Formel fest.
- Drei Würfe werden gesammelt.
- Drei Runden.
- Sie sehen zufällig aus, sind mit diesem Seed aber jedes Mal gleich.
- Noch einmal derselbe Startpunkt.
- Und der erste Wurf kommt wieder. Wer den Seed kennt, kennt alles.
## mistakes
[en] **shuffle gives nothing back.** Like `sort()`, it changes the list itself.
[de] **shuffle gibt nichts zurück.** Wie `sort()` ändert es die Liste selbst.
```py run
import random
cards = [1, 2, 3]
mixed = random.shuffle(cards)
print(mixed)
```
---
[en] **choice from an empty list.** There is nothing to choose from.
[de] **choice aus einer leeren Liste.** Da gibt es nichts auszuwählen.
```py error
import random
print(random.choice([]))
```
## turn
[en] Real chance cannot be checked here, so help the vault with its rules: print `True` if the password has at least 12 characters **and** contains a digit.
[de] Echten Zufall kann man hier nicht prüfen, also hilf dem Tresor bei den Regeln: Gib `True` aus, wenn das Passwort mindestens 12 Zeichen hat **und** eine Ziffer enthält.
```py starter
password = input()
has_digit = False

print(has_digit)
```
```py solution input=correct7horse8 input=abc1 input=onlylettershere needs=for,len
password = input()
has_digit = False
for letter in password:
    if letter.isdigit():
        has_digit = True
print(len(password) >= 12 and has_digit)
```
## extra | How long should a password be? | Wie lang soll ein Passwort sein?
[en] Every additional character multiplies the number of possibilities. Length helps more than strange signs.
[de] Jedes weitere Zeichen vervielfacht die Zahl der Möglichkeiten. Länge hilft mehr als seltsame Zeichen.
```py run
print(f"{26 ** 8:,}")
print(f"{94 ** 8:,}")
print(f"{26 ** 16:,}")
```
[en] 8 small letters, 8 characters of any kind, 16 small letters: the last one is by far the strongest. Four random words in a row are long and easy to remember. The best idea is a password manager, which makes and keeps a different one for every site.
[de] 8 Kleinbuchstaben, 8 beliebige Zeichen, 16 Kleinbuchstaben: Das letzte ist mit Abstand am stärksten. Vier zufällige Wörter hintereinander sind lang und leicht zu merken. Am besten ist ein Passwortmanager, der für jede Seite ein eigenes erzeugt und aufbewahrt.
