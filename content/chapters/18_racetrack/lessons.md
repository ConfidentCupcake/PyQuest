# search | Two ways to search | Zwei Wege zu suchen
[en]
**Linear search** looks at one element after another. In the worst case it checks all of them.
[de]
Die **lineare Suche** schaut ein Element nach dem anderen an. Im schlimmsten Fall prüft sie alle.
```py run
def linear_search(items, wanted):
    for index, item in enumerate(items):
        if item == wanted:
            return index
    return None

print(linear_search([4, 8, 15, 16, 23, 42], 23))
```
---
[en]
How do you find a name in a sorted phone book? You open it in the middle and throw away one half. That is **binary search**.
[de]
Wie findest du einen Namen im sortierten Telefonbuch? Du schlägst die Mitte auf und lässt eine Hälfte weg. Das ist die **binäre Suche**.
```py run
def binary_search(items, wanted):
    low, high = 0, len(items) - 1
    while low <= high:
        middle = (low + high) // 2
        print("look at", items[middle])
        if items[middle] == wanted:
            return middle
        if items[middle] < wanted:
            low = middle + 1
        else:
            high = middle - 1
    return None

print(binary_search([4, 8, 15, 16, 23, 42], 23))
```
[en]
A million elements need at most 20 steps, because every step halves the rest. But the list must be sorted.
[de]
Eine Million Elemente brauchen höchstens 20 Schritte, weil jeder Schritt den Rest halbiert. Aber die Liste muss sortiert sein.

# bigo | How work grows: Big-O | Wie Arbeit wächst: Big-O
[en]
**Big-O** says how the work grows with the amount of data n. The exact seconds do not matter, only the shape:

- O(1): always the same
- O(log n): halving, such as binary search
- O(n): look at everything once
- O(n log n): good sorting
- O(n²): everything with everything
[de]
**Big-O** sagt, wie die Arbeit mit der Datenmenge n wächst. Auf genaue Sekunden kommt es nicht an, nur auf die Form:

- O(1): immer gleich
- O(log n): halbieren, wie bei der binären Suche
- O(n): alles einmal anschauen
- O(n log n): gutes Sortieren
- O(n²): alles mit allem
```py run
import math

print(f"{'n':>8} {'log n':>6} {'n log n':>10} {'n * n':>14}")
for n in (10, 1000, 100_000):
    print(f"{n:>8} {math.log2(n):>6.0f} {n * math.log2(n):>10.0f} {n * n:>14}")
```
---
[en]
A loop inside a loop over the same data is usually O(n²). How often does this inner line run?
[de]
Eine Schleife in einer Schleife über dieselben Daten ist meistens O(n²). Wie oft läuft die innere Zeile?
```py predict
steps = 0
for a in range(20):
    for b in range(20):
        steps += 1
print(steps)
```

# sort | Two ways to sort | Zwei Wege zu sortieren
[en]
**Selection sort** finds the smallest element, puts it in front, and repeats that with the rest. Simple, but O(n²).
[de]
**Selection Sort** sucht das kleinste Element, setzt es nach vorn und wiederholt das mit dem Rest. Einfach, aber O(n²).
```py run
def selection_sort(items):
    items = items[:]
    for start in range(len(items)):
        smallest = start
        for index in range(start + 1, len(items)):
            if items[index] < items[smallest]:
                smallest = index
        items[start], items[smallest] = items[smallest], items[start]
    return items

print(selection_sort([5, 2, 9, 1]))
```
---
[en]
**Merge sort** uses recursion: cut the list in half, sort both halves, and merge them. Merging is easy, because only the two **front** elements have to be compared. That gives O(n log n).
[de]
**Merge Sort** benutzt Rekursion: Teile die Liste, sortiere beide Hälften und füge sie zusammen. Das Zusammenfügen ist leicht, weil nur die beiden **vordersten** Elemente verglichen werden. Das ergibt O(n log n).
```py run
def merge(left, right):
    result = []
    a = b = 0
    while a < len(left) and b < len(right):
        if right[b] < left[a]:
            result.append(right[b])
            b += 1
        else:
            result.append(left[a])
            a += 1
    return result + left[a:] + right[b:]

print(merge([1, 4, 9], [2, 3, 10]))
```
[en]
In real programs, use `sorted()`. It is a very clever merge sort (called Timsort). You build your own to understand it.
[de]
In echten Programmen nimm `sorted()`. Das ist ein sehr schlaues Merge Sort (es heißt Timsort). Du baust deines, um es zu verstehen.

# containers | The right container | Der richtige Behälter
[en]
Often the container decides, not the algorithm:

- `x in list` is O(n), `x in set` and `d[key]` are O(1)
- `list.append` and `list.pop()` are O(1), at the end
- `list.insert(0, x)` and `list.pop(0)` are O(n), because everything has to move
- `deque.popleft()` is O(1)
[de]
Oft entscheidet der Behälter, nicht der Algorithmus:

- `x in liste` ist O(n), `x in menge` und `d[key]` sind O(1)
- `list.append` und `list.pop()` sind O(1), am Ende
- `list.insert(0, x)` und `list.pop(0)` sind O(n), weil alles nachrücken muss
- `deque.popleft()` ist O(1)
```py run
from timeit import timeit

numbers = list(range(20_000))
as_set = set(numbers)
slow = timeit(lambda: -1 in numbers, number=100)
fast = timeit(lambda: -1 in as_set, number=100)
print("The set is at least 20 times faster:", slow > 20 * fast)
```

# measure | Measure, do not guess | Messen statt raten
[en]
`timeit` runs a small piece many times. `cProfile` shows for a whole program which function costs the time:
[de]
`timeit` führt ein kleines Stück oft aus. `cProfile` zeigt für ein ganzes Programm, welche Funktion die Zeit kostet:
```py show
python -m timeit "sum(range(1000))"
python -m cProfile -s cumulative game.py
```
[en]
Make it right first, then measure, and only then make the slowest part faster.
[de]
Mach es zuerst richtig, miss dann, und mach erst danach den langsamsten Teil schneller.
---
[en]
Sometimes remembering is enough. `lru_cache` stores results, so every value is calculated only once. Without it, this call would need more than 300 million steps.
[de]
Manchmal reicht es, sich etwas zu merken. `lru_cache` speichert Ergebnisse, jeder Wert wird also nur einmal berechnet. Ohne den Cache bräuchte dieser Aufruf über 300 Millionen Schritte.
```py run
from functools import lru_cache

@lru_cache
def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

print(fibonacci(40))
print(fibonacci.cache_info())
```
