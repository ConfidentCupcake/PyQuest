# stack | The stack | Der Stapel
[en]
Whoever chooses the right **data structure** has half of the program. The simplest one is the **stack**: a pile of plates. You put things on top, and you take them from the top. What came last goes first: **last in, first out**.

A list can do this already: `append` puts on, `pop` takes off.
[de]
Wer die richtige **Datenstruktur** wählt, hat das halbe Programm. Die einfachste ist der **Stapel** (englisch *stack*): ein Turm aus Tellern. Du legst oben etwas drauf und nimmst oben etwas weg. Was zuletzt kam, geht zuerst: **last in, first out**.

Eine Liste kann das schon: `append` legt drauf, `pop` nimmt weg.
```py predict
pages = []
pages.append("start")
pages.append("news")
pages.append("photos")
print(pages.pop())
print(pages.pop())
```
[en]
The Back button of your browser works like this, and so does Undo in every editor.
[de]
So funktioniert der Zurück-Knopf deines Browsers, und auch Rückgängig in jedem Editor.
---
[en]
A stack is also the right tool when something was opened and has to be closed in the **opposite** order. Brackets, for example.
[de]
Ein Stapel ist auch das richtige Werkzeug, wenn etwas geöffnet wurde und in **umgekehrter** Reihenfolge geschlossen werden muss. Klammern zum Beispiel.
```py run
PAIRS = {")": "(", "]": "["}

def balanced(text):
    stack = []
    for letter in text:
        if letter in "([":
            stack.append(letter)
        elif letter in PAIRS:
            if not stack or stack.pop() != PAIRS[letter]:
                return False
    return not stack

print(balanced("(a[1] + 2)"), balanced("(a[1)]"), balanced("(("))
```
[en]
An empty list counts as `False`. That is why `not stack` asks: "Is nothing open any more?"
[de]
Eine leere Liste zählt als `False`. Deshalb fragt `not stack`: „Ist nichts mehr offen?“

# queue | The queue | Die Warteschlange
[en]
At the bakery, the person who came first is served first: **first in, first out**. That is a **queue**. New things join at the back, the next one leaves at the front.

A list is bad at that: after `pop(0)` all the others have to move up. `deque` from `collections` is fast at both ends.
[de]
Beim Bäcker kommt zuerst dran, wer zuerst da war: **first in, first out**. Das ist eine **Warteschlange** (englisch *queue*). Hinten stellt man sich an, vorne geht es weiter.

Eine Liste ist darin schlecht: Nach `pop(0)` müssen alle anderen aufrücken. `deque` aus `collections` ist an beiden Enden schnell.
```py predict
from collections import deque

line = deque(["Ann", "Bob"])
line.append("Cy")
print(line.popleft())
line.append("Dora")
print(line.popleft(), len(line))
```
[en]
`deque` is spoken like "deck".
[de]
`deque` spricht man wie „Deck“ aus.
---
[en]
A `deque` can also have a longest length. Then the oldest thing falls out by itself: good for "the last three".
[de]
Ein `deque` kann auch eine Höchstlänge haben. Dann fällt das Älteste von selbst heraus: gut für „die letzten drei“.
```py run
from collections import deque

last = deque(maxlen=3)
for number in range(1, 7):
    last.append(number)
    print(list(last))
```

# linked | The linked list | Die verkettete Liste
[en]
A treasure hunt: every note tells you where the next note lies. A **linked list** is built like that. Every **node** holds a value and knows the next node. The last one points to `None`.
[de]
Eine Schnitzeljagd: Auf jedem Zettel steht, wo der nächste liegt. So ist eine **verkettete Liste** gebaut. Jeder **Knoten** enthält einen Wert und kennt den nächsten Knoten. Der letzte zeigt auf `None`.
```py run
class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next

oak = Node("oak")
well = Node("well", oak)
start = Node("gate", well)

node = start
while node:
    print(node.value)
    node = node.next
```
[en]
`while node` walks from note to note until `None` comes.
[de]
`while node` läuft von Zettel zu Zettel, bis `None` kommt.
---
[en]
Putting something in between is cheap: only two arrows change, and nothing has to move. In a list, everything behind it moves up.

In Python you rarely build this yourself. But everything that follows, trees and graphs, consists of the same idea: **objects that know other objects**.
[de]
Etwas dazwischenzuschieben ist billig: Nur zwei Pfeile ändern sich, und nichts muss rücken. In einer Liste rückt alles dahinter auf.

In Python baust du das selten selbst. Aber alles, was jetzt kommt, Bäume und Graphen, besteht aus derselben Idee: **Objekte, die andere Objekte kennen**.
```py predict
class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next

last = Node(3)
first = Node(1, last)
first.next = Node(2, last)
print(first.next.value, first.next.next.value)
```

# tree | Trees | Bäume
[en]
Folders lie in folders, and people have children who have children. That is a **tree**: it begins at the **root**, every node has any number of children, and there is exactly **one** way to each node. A node without children is a **leaf**.

Trees and recursion belong together: what you do with the whole tree, you do with every child.
[de]
Ordner liegen in Ordnern, und Menschen haben Kinder, die Kinder haben. Das ist ein **Baum**: Er beginnt an der **Wurzel**, jeder Knoten hat beliebig viele Kinder, und zu jedem Knoten führt genau **ein** Weg. Ein Knoten ohne Kinder ist ein **Blatt**.

Bäume und Rekursion gehören zusammen: Was du mit dem ganzen Baum machst, machst du mit jedem Kind.
```py run
tree = {
    "garden": ["roses", "pond"],
    "pond": ["frogs", "fish"],
}

def show(name, depth=0):
    print("  " * depth + name)
    for child in tree.get(name, []):
        show(child, depth + 1)

show("garden")
```
---
[en]
In a **search tree**, everything smaller stands on the left and everything bigger on the right. At every node you throw half of the rest away. Among a million values you find yours in about 20 steps.
[de]
In einem **Suchbaum** steht links alles Kleinere und rechts alles Größere. An jedem Knoten wirfst du die Hälfte des Rests weg. Unter einer Million Werten findest du deinen in etwa 20 Schritten.
```py predict
# (value, left, right)
tree = (50, (20, None, (30, None, None)), (70, None, None))

def steps(node, wanted):
    if node is None:
        return "not there"
    value, left, right = node
    if wanted == value:
        return 1
    return 1 + steps(left if wanted < value else right, wanted)

print(steps(tree, 30))
```

# graph | Graphs | Graphen
[en]
A map of the underground, friends, web pages with links: anything can be connected with anything here. That is a **graph**. It has **nodes** and **edges** between them. Unlike in a tree, there can be several ways to the same node, and even circles.

The simplest form in Python: a dictionary with the neighbours of each node.
[de]
Ein U-Bahn-Plan, Freundschaften, Webseiten mit Links: Hier kann alles mit allem verbunden sein. Das ist ein **Graph**. Er besteht aus **Knoten** und den **Kanten** dazwischen. Anders als im Baum kann es zu einem Knoten mehrere Wege geben, sogar Kreise.

Die einfachste Form in Python: ein Dictionary mit den Nachbarn jedes Knotens.
```py run
roads = {
    "gate": ["well", "oak"],
    "well": ["gate", "tower"],
    "oak": ["gate", "tower"],
    "tower": ["well", "oak"],
}
for place, neighbours in roads.items():
    print(place, "->", ", ".join(neighbours))
```
---
[en]
A maze is a graph too, although it looks like a picture. Every free field is a node, and its neighbours are the free fields next to it. You do not need a dictionary for that: a function can work them out.
[de]
Auch ein Labyrinth ist ein Graph, obwohl es wie ein Bild aussieht. Jedes freie Feld ist ein Knoten, und seine Nachbarn sind die freien Felder daneben. Ein Dictionary brauchst du dafür nicht: Eine Funktion kann sie ausrechnen.
```py run
maze = [
    "S.#",
    "#..",
    "#.G",
]

def neighbours(x, y):
    found = []
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nx, ny = x + dx, y + dy
        if 0 <= ny < len(maze) and 0 <= nx < len(maze[ny]) and maze[ny][nx] != "#":
            found.append((nx, ny))
    return found

print(neighbours(1, 1))
```
[en]
`x` is the column and `y` the row, counted from the top. So it is `maze[y][x]`: first the row, then the letter in it.
[de]
`x` ist die Spalte und `y` die Zeile, von oben gezählt. Deshalb `maze[y][x]`: erst die Zeile, dann das Zeichen darin.

# search | Searching: deep or wide | Suchen: in die Tiefe oder in die Breite
[en]
How do you visit everything that can be reached, without walking in circles? You remember two things: what you have **seen**, and what is still **open**.
[de]
Wie besuchst du alles, was erreichbar ist, ohne im Kreis zu laufen? Du merkst dir zweierlei: was du schon **gesehen** hast (`seen`), und was noch **offen** ist (`open`).
```py predict
roads = {"A": ["B", "C"], "B": ["D"], "C": ["E"], "D": [], "E": []}

seen, todo = ["A"], ["A"]
while todo:
    place = todo.pop()
    print(place, end=" ")
    for other in roads[place]:
        if other not in seen:
            seen.append(other)
            todo.append(other)
```
[en]
`todo` is a **stack** here. The search follows one way to its end before it tries the next: **depth-first search**, DFS.
[de]
`todo` ist hier ein **Stapel**. Die Suche geht einen Weg bis zum Ende, bevor sie den nächsten probiert: **Tiefensuche**, englisch *depth-first search*, kurz DFS.
---
[en]
Change **one** word and it becomes something else. With a **queue** the search spreads like a wave: first everything that is one step away, then everything two steps away. That is **breadth-first search**, BFS.
[de]
Ändere **ein** Wort, und es wird etwas anderes daraus. Mit einer **Warteschlange** breitet sich die Suche aus wie eine Welle: erst alles, was einen Schritt entfernt ist, dann alles mit zwei Schritten. Das ist die **Breitensuche**, englisch *breadth-first search*, kurz BFS.
```py run
from collections import deque

roads = {"A": ["B", "C"], "B": ["D"], "C": ["E"], "D": [], "E": []}

seen, todo = {"A"}, deque(["A"])
while todo:
    place = todo.popleft()
    print(place, end=" ")
    for other in roads[place]:
        if other not in seen:
            seen.add(other)
            todo.append(other)
```
[en]
`seen` is a set now, because `in` is fast there however much is inside.
[de]
`seen` ist jetzt ein Set, denn dort ist `in` schnell, egal wie viel darin liegt.

# path | The shortest way | Der kürzeste Weg
[en]
Because BFS spreads like a wave, it reaches every place on the **shortest** way. All you need is to write down how you came there. Here the way itself waits in the queue.
[de]
Weil die Breitensuche sich wie eine Welle ausbreitet, erreicht sie jeden Ort auf dem **kürzesten** Weg. Du musst dir nur aufschreiben, wie du hingekommen bist. Hier wartet der Weg selbst in der Schlange.
```py run
from collections import deque

roads = {"gate": ["well", "oak"], "well": ["tower"], "oak": ["pond"], "pond": ["tower"], "tower": []}

def way(start, goal):
    todo, seen = deque([[start]]), {start}
    while todo:
        path = todo.popleft()
        if path[-1] == goal:
            return path
        for other in roads[path[-1]]:
            if other not in seen:
                seen.add(other)
                todo.append(path + [other])
    return None

print(way("gate", "tower"))
```
---
[en]
On a real map some roads are longer than others. Then the next place must not be the one that waits longest, but the one that is **nearest to the start**. A `heapq` always gives out the smallest entry first. This is **Dijkstra's algorithm**, and every route planner is built on it.
[de]
Auf einer echten Karte sind manche Straßen länger als andere. Dann kommt nicht der Ort dran, der am längsten wartet, sondern der, der **am nächsten beim Start** liegt. Ein `heapq` gibt immer den kleinsten Eintrag zuerst heraus. Das ist der **Algorithmus von Dijkstra**, und jeder Routenplaner baut darauf auf.
```py run
from heapq import heappop, heappush

roads = {"A": {"B": 7, "C": 2}, "B": {"D": 1}, "C": {"B": 3, "D": 9}, "D": {}}

def distance(start, goal):
    todo, done = [(0, start)], set()
    while todo:
        so_far, place = heappop(todo)
        if place == goal:
            return so_far
        if place not in done:
            done.add(place)
            for other, length in roads[place].items():
                heappush(todo, (so_far + length, other))
    return None

print(distance("A", "D"))
```
[en]
The direct way A, B, D costs 8. The detour over C costs only 6.
[de]
Der direkte Weg A, B, D kostet 8. Der Umweg über C kostet nur 6.
