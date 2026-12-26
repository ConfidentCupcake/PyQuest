# search
## why
[en] You guess a number from 1 to 100. Do you ask "Is it 1? Is it 2?" or "Is it larger than 50?" With the second question, you need at most seven tries. That is the whole difference between two searches.
[de] Du errätst eine Zahl von 1 bis 100. Fragst du "Ist es 1? Ist es 2?" oder "Ist sie größer als 50?" Mit der zweiten Frage brauchst du höchstens sieben Versuche. Das ist der ganze Unterschied zwischen zwei Suchen.
## lines
```py
def steps_needed(items, wanted):
    low, high, steps = 0, len(items) - 1, 0
    while low <= high:
        steps += 1
        middle = (low + high) // 2
        if items[middle] == wanted:
            return steps
        if items[middle] < wanted:
            low = middle + 1
        else:
            high = middle - 1
    return None

print(steps_needed([3, 5, 8, 12, 20, 31, 44], 31))
print(steps_needed([3, 5, 8, 12, 20, 31, 44], 4))
```
[en]
- This time we count the steps instead of returning the place.
- `low` and `high` are the borders of the part that is still possible.
- As long as this part is not empty.
- One more look.
- The place in the middle, rounded down.
- Found?
- After this many looks.
- Too small: then everything to the left of it is out.
- The new lower border is **behind** the middle.
- Too large:
- the new upper border is **in front of** the middle.
- The borders have crossed: it is not there.
- First 12, then 31. Two looks.
- 12, 5, 3, and then nothing is left.
[de]
- Diesmal zählen wir die Schritte, statt die Stelle zurückzugeben.
- `low` und `high` sind die Grenzen des Teils, der noch infrage kommt.
- Solange dieser Teil nicht leer ist.
- Noch einmal nachsehen.
- Die Stelle in der Mitte, abgerundet.
- Gefunden?
- Nach so vielen Blicken.
- Zu klein: Dann fällt alles links davon weg.
- Die neue Untergrenze liegt **hinter** der Mitte.
- Zu groß:
- Die neue Obergrenze liegt **vor** der Mitte.
- Die Grenzen haben sich gekreuzt: Es ist nicht da.
- Erst 12, dann 31. Zwei Blicke.
- 12, 5, 3, und dann bleibt nichts übrig.
## mistakes
[en] **low = middle.** Without the `+ 1`, the part does not get smaller when only two elements are left, and the loop never ends.
[de] **low = middle.** Ohne das `+ 1` wird der Teil bei zwei übrigen Elementen nicht kleiner, und die Schleife endet nie.
```py run
low, high = 0, 1
for _ in range(3):
    middle = (low + high) // 2
    low = middle
    print(low, high)
```
---
[en] **An unsorted list.** Binary search then throws away the wrong half, without any error.
[de] **Eine unsortierte Liste.** Die binäre Suche wirft dann die falsche Hälfte weg, ganz ohne Fehlermeldung.
```py run
from bisect import bisect_left
items = [9, 1, 8, 2]
place = bisect_left(items, 9)
print(9 in items, place)
```
## turn
[en] Write the binary search: it returns `True` if `wanted` is in the sorted list.
[de] Schreib die binäre Suche: Sie gibt `True` zurück, wenn `wanted` in der sortierten Liste steht.
```py starter
def contains(items, wanted):
    low, high = 0, len(items) - 1

    return False

numbers = [2, 4, 7, 9, 15]
print([n for n in range(16) if contains(numbers, n)])
```
```py solution needs=middle+-+1
def contains(items, wanted):
    low, high = 0, len(items) - 1
    while low <= high:
        middle = (low + high) // 2
        if items[middle] == wanted:
            return True
        if items[middle] < wanted:
            low = middle + 1
        else:
            high = middle - 1
    return False

numbers = [2, 4, 7, 9, 15]
print([n for n in range(16) if contains(numbers, n)])
```
## extra | bisect | bisect
[en] The standard library has binary search ready for you. `bisect` tells you **where** a value would have to go, and `insort` puts it there right away.
[de] Die Standardbibliothek hat die binäre Suche fertig dabei. `bisect` sagt dir, **wo** ein Wert hingehört, und `insort` setzt ihn gleich dorthin.
```py run
from bisect import bisect, insort

times = [12.1, 13.4, 15.0]
insort(times, 14.2)
print(times)

limits = [50, 65, 80, 90]
marks = ["F", "D", "C", "B", "A"]
print([marks[bisect(limits, points)] for points in (30, 65, 95)])
```
[en] The second example replaces a chain of `if` and `elif` with a table.
[de] Das zweite Beispiel ersetzt eine Kette aus `if` und `elif` durch eine Tabelle.

# bigo
## why
[en] With ten cars, every program is fast. The interesting question is: what happens with ten times as many? Does it take ten times as long, a hundred times, or just as long as before? Big-O gives the answer.
[de] Mit zehn Autos ist jedes Programm schnell. Spannend ist die Frage: Was passiert bei zehnmal so vielen? Dauert es zehnmal so lange, hundertmal oder genauso lange wie vorher? Big-O gibt die Antwort.
## lines
```py
def pairs(cars):
    steps = 0
    for a in range(len(cars)):
        for b in range(a + 1, len(cars)):
            steps += 1
    return steps

print(pairs("ABCD"))
print(pairs(range(10)))
print(pairs(range(20)))
```
[en]
- How many races are there if everybody drives against everybody once?
- We count the work instead of measuring time.
- For each car
- all the ones behind it.
- One race.
- For n cars that is n * (n - 1) / 2.
- 3 + 2 + 1.
- 10 cars.
- Twice as many cars, but about four times as many races: O(n²). The half and the -1 do not matter for the shape.
[de]
- Wie viele Rennen gibt es, wenn alle einmal gegeneinander fahren?
- Wir zählen die Arbeit, statt die Zeit zu messen.
- Für jedes Auto
- alle, die dahinter kommen.
- Ein Rennen.
- Bei n Autos sind das n * (n - 1) / 2.
- 3 + 2 + 1.
- 10 Autos.
- Doppelt so viele Autos, aber etwa viermal so viele Rennen: O(n²). Die Hälfte und das -1 sind für die Form egal.
## mistakes
[en] **A hidden loop.** `in` with a list is a loop, too, and so are `count`, `index`, `min` and `sum`. This looks like one loop and is two:
[de] **Eine versteckte Schleife.** Auch `in` bei einer Liste ist eine Schleife, genauso `count`, `index`, `min` und `sum`. Das hier sieht nach einer Schleife aus und ist zwei:
```py run
def has_double_slow(items):
    return any(items.count(x) > 1 for x in items)   # O(n * n)

def has_double(items):
    return len(set(items)) < len(items)             # O(n)

print(has_double_slow([3, 1, 3]), has_double([3, 1, 3]))
```
---
[en] **Always choosing the smallest O.** For 20 elements, the simple way is often even faster, and easier to read. Big-O is about large amounts.
[de] **Immer das kleinste O wählen.** Bei 20 Elementen ist der einfache Weg oft sogar schneller und leichter zu lesen. Bei Big-O geht es um große Mengen.
## turn
[en] How often can you halve a number until it is 1 (with `//`)? Write `halvings(n)`. This is O(log n).
[de] Wie oft kann man eine Zahl halbieren, bis sie 1 ist (mit `//`)? Schreib `halvings(n)`. Das ist O(log n).
```py starter
def halvings(n):


print(halvings(8), halvings(1000), halvings(1_000_000))
```
```py solution needs=//,return
def halvings(n):
    steps = 0
    while n > 1:
        n //= 2
        steps += 1
    return steps

print(halvings(8), halvings(1000), halvings(1_000_000))
```
## extra | Trading memory for time | Speicher gegen Zeit
[en] Is there a pair of numbers whose sum is 100? Trying all pairs is O(n²). With a set that remembers what has been seen, one walk is enough: O(n). Very many clever algorithms use this trade.
[de] Gibt es ein Zahlenpaar mit der Summe 100? Alle Paare zu probieren ist O(n²). Mit einem Set, das sich Gesehenes merkt, genügt ein Durchgang: O(n). Sehr viele schlaue Algorithmen nutzen diesen Tausch.
```py run
def find_pair(numbers, total):
    seen = set()
    for n in numbers:
        if total - n in seen:
            return total - n, n
        seen.add(n)
    return None

print(find_pair([12, 70, 55, 30, 8], 100))
```
[en] There are problems for which nobody knows a fast way. Finding the shortest round trip through all cities is one of them: with 20 cities, trying everything takes longer than you will live.
[de] Für manche Probleme kennt niemand einen schnellen Weg. Die kürzeste Rundreise durch alle Städte zu finden gehört dazu: Bei 20 Städten dauert das Durchprobieren länger, als du lebst.

# sort
## why
[en] You hold playing cards in your hand and sort them. Everybody has a method for it: pick out the smallest one, or insert each new card at the right place. An algorithm is such a method, only written down exactly.
[de] Du hältst Spielkarten in der Hand und sortierst sie. Alle haben dafür eine Methode: immer die kleinste heraussuchen oder jede neue Karte an der richtigen Stelle einstecken. Ein Algorithmus ist so eine Methode, nur genau aufgeschrieben.
## lines
```py
def merge_sort(items):
    if len(items) <= 1:
        return items
    middle = len(items) // 2
    left = merge_sort(items[:middle])
    right = merge_sort(items[middle:])
    result = []
    while left and right:
        first = left if left[0] <= right[0] else right
        result.append(first.pop(0))
    return result + left + right

print(merge_sort([5, 2, 9, 1]))
```
[en]
- A function that calls itself with smaller lists.
- One element or none
- is already sorted. This is the base case.
- Where to cut?
- Sort the left half in the same way.
- And the right half.
- Now both are sorted, and we only have to merge.
- As long as both still have something:
- in which one is the smaller element at the front?
- Take it away there and add it to the result.
- One of the two is empty, the rest of the other one simply follows.
- 5, 2 and 9, 1 become 2, 5 and 1, 9, and these become the result.
[de]
- Eine Funktion, die sich selbst mit kleineren Listen aufruft.
- Ein Element oder keins
- ist schon sortiert. Das ist der Basisfall.
- Wo wird geschnitten?
- Sortiere die linke Hälfte auf dieselbe Weise.
- Und die rechte.
- Jetzt sind beide sortiert, und wir müssen nur noch mischen.
- Solange beide noch etwas haben:
- Bei welcher liegt das kleinere Element vorn?
- Dort wegnehmen und ans Ergebnis hängen.
- Eine von beiden ist leer, der Rest der anderen folgt einfach.
- Aus 5, 2 und 9, 1 werden 2, 5 und 1, 9 und daraus das Ergebnis.
## mistakes
[en] **sort() returns nothing.** It sorts the list itself. `sorted()` gives a new one.
[de] **sort() gibt nichts zurück.** Es sortiert die Liste selbst. `sorted()` liefert eine neue.
```py run
laps = [31, 28, 30]
result = laps.sort()
print(result, laps)
```
---
[en] **Texts that are numbers.** "10" comes before "9", because "1" comes before "9". Sort with `key=int`.
[de] **Texte, die Zahlen sind.** "10" kommt vor "9", weil "1" vor "9" kommt. Sortiere mit `key=int`.
```py run
print(sorted(["9", "10", "2"]))
print(sorted(["9", "10", "2"], key=int))
```
## turn
[en] Write `is_sorted(items)`: `True` if no element is smaller than the one in front of it. Do not use `sorted`, one walk is enough.
[de] Schreib `is_sorted(items)`: `True`, wenn kein Element kleiner ist als das davor. Nimm nicht `sorted`, ein Durchgang genügt.
```py starter
def is_sorted(items):


print(is_sorted([1, 2, 2, 5]), is_sorted([1, 3, 2]), is_sorted([]))
```
```py solution needs=return
def is_sorted(items):
    for place in range(1, len(items)):
        if items[place] < items[place - 1]:
            return False
    return True

print(is_sorted([1, 2, 2, 5]), is_sorted([1, 3, 2]), is_sorted([]))
```
## extra | Counting instead of comparing | Zählen statt vergleichen
[en] No method that compares elements can be better than O(n log n), and this can be proved. But if there are only a few different values, you need not compare at all. Count them, and write them down in order: O(n).
[de] Kein Verfahren, das Elemente vergleicht, kann besser als O(n log n) sein, und das lässt sich beweisen. Gibt es aber nur wenige verschiedene Werte, musst du gar nicht vergleichen. Zähle sie und schreib sie der Reihe nach hin: O(n).
```py run
def counting_sort(items, highest):
    counts = [0] * (highest + 1)
    for item in items:
        counts[item] += 1
    return [n for n, count in enumerate(counts) for _ in range(count)]

print(counting_sort([3, 1, 3, 0, 1, 3], 3))
```
[en] You only need the best ones? `heapq.nsmallest(3, items)` and `heapq.nlargest(3, items)` find the best three without sorting everything.
[de] Du brauchst nur die besten? `heapq.nsmallest(3, items)` und `heapq.nlargest(3, items)` finden drei davon, ohne alles zu sortieren.

# containers
## why
[en] You keep socks in a drawer and books on a shelf. The other way round would work, but searching would be no fun. For data, too, the right storage place matters more than the cleverest search.
[de] Socken liegen in der Schublade und Bücher im Regal. Andersherum ginge es auch, aber das Suchen machte keinen Spaß. Auch bei Daten ist der richtige Aufbewahrungsort wichtiger als die schlaueste Suche.
## lines
```py
from collections import deque

cars = [("Mia", 7), ("Leo", 4), ("Ada", 9)]
by_name = {name: number for name, number in cars}
finished = {4, 9}
pit = deque()
pit.append("Mia")
pit.appendleft("Leo")
print(by_name["Ada"])
print(by_name["Leo"] in finished)
print(pit.popleft(), pit.pop())
```
[en]
- The queue with two fast ends.
- A list: good for going through everything in order.
- A dictionary: good if you ask by name. You build it once, O(n).
- A set: good for the question "is it in there?"
- An empty deque for the pit lane.
- Join at the back: O(1).
- Push in at the front: also O(1). A list would have to move everything.
- One look, no matter how many cars there are: O(1).
- Two quick looks, one after the other.
- Out at the front, out at the back.
[de]
- Die Schlange mit zwei schnellen Enden.
- Eine Liste: gut, um alles der Reihe nach durchzugehen.
- Ein Dictionary: gut, wenn du nach Namen fragst. Gebaut wird es einmal, O(n).
- Ein Set: gut für die Frage "Ist es drin?"
- Eine leere Deque für die Boxengasse.
- Hinten anstellen: O(1).
- Vorn hineindrängeln: auch O(1). Eine Liste müsste alles verschieben.
- Ein Blick, egal wie viele Autos es gibt: O(1).
- Zwei schnelle Blicke hintereinander.
- Vorn hinaus, hinten hinaus.
## mistakes
[en] **Building the set in the loop.** Then the expensive work is done anew each time, and the advantage is gone.
[de] **Das Set in der Schleife bauen.** Dann wird die teure Arbeit jedes Mal neu gemacht, und der Vorteil ist dahin.
```py show
for car in cars:
    if car in set(finished):     # builds the set again and again
        ...

done = set(finished)             # once, before the loop
for car in cars:
    if car in done:
        ...
```
---
[en] **Adding texts in a loop.** `text += part` can copy the whole text each time. Collect the parts in a list and join them at the end: `"".join(parts)`.
[de] **Texte in einer Schleife anhängen.** `text += part` kopiert womöglich jedes Mal den ganzen Text. Sammle die Teile in einer Liste und verbinde sie am Ende: `"".join(parts)`.
## turn
[en] Print all numbers from `wanted` that appear in `stock`, in the order of `wanted`. Turn `stock` into a set **once** first.
[de] Gib alle Zahlen aus `wanted` aus, die in `stock` vorkommen, in der Reihenfolge von `wanted`. Mach vorher **einmal** ein Set aus `stock`.
```py starter
stock = [44, 7, 19, 3, 28]
wanted = [3, 5, 7]

```
```py solution needs=set(stock)
stock = [44, 7, 19, 3, 28]
wanted = [3, 5, 7]
available = set(stock)
for number in wanted:
    if number in available:
        print(number)
```
## extra | Always the smallest first: heapq | Immer das Kleinste zuerst: heapq
[en] Which car comes next? If new ones keep arriving, sorting each time is a waste. A **heap** always has the smallest element at the front, and putting in and taking out is only O(log n).
[de] Welches Auto kommt als Nächstes? Kommen ständig neue dazu, ist Sortieren jedes Mal Verschwendung. Ein **Heap** hat immer das kleinste Element vorn, und Hineinlegen und Herausnehmen kosten nur O(log n).
```py run
import heapq

waiting = []
heapq.heappush(waiting, (3, "wash"))
heapq.heappush(waiting, (1, "fire!"))
heapq.heappush(waiting, (2, "fuel"))
while waiting:
    print(heapq.heappop(waiting))
```
[en] The tuples are compared by their first value, so it serves as the priority. Navigation systems find the shortest way with this.
[de] Die Tupel werden nach dem ersten Wert verglichen, er dient also als Priorität. Navis finden damit den kürzesten Weg.

# measure
## why
[en] Before you tune an engine, you put the car on the test bench. Otherwise you polish the exhaust although the brake is stuck. In programs, too, the slow place is usually not where you suspect it.
[de] Bevor man einen Motor tunt, kommt das Auto auf den Prüfstand. Sonst polierst du den Auspuff, obwohl die Bremse klemmt. Auch in Programmen liegt die langsame Stelle meist nicht dort, wo du sie vermutest.
## lines
```py
from functools import lru_cache

calls = []

@lru_cache
def ways(steps):
    calls.append(steps)
    if steps <= 1:
        return 1
    return ways(steps - 1) + ways(steps - 2)

print(ways(5))
print(len(calls))
print(ways(5), len(calls))
```
[en]
- The ready-made memory for functions.
- Here we write down which values were really calculated.
- From now on, results are remembered.
- In how many ways can you climb this many stairs, taking one or two at a time?
- Only reached if the result is not yet known.
- No stair or one:
- there is one way.
- Otherwise: a small step first, or a big one.
- 8 ways.
- Each number from 5 to 0 was calculated only once. Without the memory there would have been 15 calls.
- The same question again: the answer comes at once, no new call.
[de]
- Das fertige Gedächtnis für Funktionen.
- Hier notieren wir, welche Werte wirklich ausgerechnet wurden.
- Ab jetzt werden Ergebnisse gemerkt.
- Auf wie viele Arten kommst du so viele Stufen hoch, wenn du eine oder zwei auf einmal nimmst?
- Wird nur erreicht, wenn das Ergebnis noch unbekannt ist.
- Keine Stufe oder eine:
- Da gibt es einen Weg.
- Sonst: erst ein kleiner Schritt oder ein großer.
- 8 Wege.
- Jede Zahl von 5 bis 0 wurde nur einmal berechnet. Ohne Gedächtnis wären es 15 Aufrufe.
- Dieselbe Frage noch einmal: Die Antwort kommt sofort, ohne neuen Aufruf.
## mistakes
[en] **Remembering what should be new each time.** A function with chance, time or a file in it gives you the old answer again and again.
[de] **Merken, was jedes Mal neu sein soll.** Eine Funktion mit Zufall, Uhrzeit oder einer Datei darin liefert dann immer wieder die alte Antwort.
```py run
from functools import lru_cache
import random

@lru_cache
def dice():
    return random.randint(1, 1000)

print(dice() == dice() == dice())
```
---
[en] **Handing over a list.** The memory is a dictionary, and the arguments are its keys. So they have to be hashable.
[de] **Eine Liste übergeben.** Das Gedächtnis ist ein Dictionary, und die Argumente sind seine Schlüssel. Sie müssen also hashbar sein.
```py error
from functools import lru_cache

@lru_cache
def total(numbers):
    return sum(numbers)

total([1, 2])
```
[en] Use a tuple instead: `total((1, 2))`.
[de] Nimm stattdessen ein Tupel: `total((1, 2))`.
## turn
[en] Build the memory yourself: `slow(n)` may be called only once per value. The program should print `81 81 1`.
[de] Bau das Gedächtnis selbst: `slow(n)` darf pro Wert nur einmal aufgerufen werden. Das Programm soll `81 81 1` ausgeben.
```py starter
count = [0]

def slow(n):
    count[0] += 1
    return n * n

memory = {}

def fast(n):
    return slow(n)

print(fast(9), fast(9), count[0])
```
```py solution needs=in+memory
count = [0]

def slow(n):
    count[0] += 1
    return n * n

memory = {}

def fast(n):
    if n not in memory:
        memory[n] = slow(n)
    return memory[n]

print(fast(9), fast(9), count[0])
```
## extra | How to measure properly | Richtig messen
[en] A stopwatch for a single place is quickly built. Use `perf_counter`, it is meant for measuring, while `time.time()` can jump when the computer sets its clock.
[de] Eine Stoppuhr für eine einzelne Stelle ist schnell gebaut. Nimm `perf_counter`, das ist zum Messen gedacht, während `time.time()` springen kann, wenn der Computer seine Uhr stellt.
```py run
from contextlib import contextmanager
from time import perf_counter

@contextmanager
def stopwatch(name):
    start = perf_counter()
    yield
    print(name, "took under a second:", perf_counter() - start < 1)

with stopwatch("sum"):
    sum(range(100_000))
```
[en] Three rules for fair measuring:

- Measure several times and take the **shortest** time. The others were disturbed by something else.
- Measure with the amounts of data that really occur.
- Change only one thing at a time, and measure again.
[de] Drei Regeln für faires Messen:

- Miss mehrmals und nimm die **kürzeste** Zeit. Die anderen wurden von etwas anderem gestört.
- Miss mit den Datenmengen, die wirklich vorkommen.
- Ändere immer nur eine Sache und miss dann neu.
