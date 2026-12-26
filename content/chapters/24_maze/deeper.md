# stack
## why
[en] You climb down into a cave and lay a stone at every fork. On the way back you pick up the stones, the newest first. That is a stack: it remembers the way back.
[de] Du steigst in eine Höhle hinab und legst an jeder Gabelung einen Stein ab. Auf dem Rückweg sammelst du die Steine ein, den neuesten zuerst. Das ist ein Stapel: Er merkt sich den Weg zurück.
## lines
```py
text, undo = "", []
for word in ["Hello", " my", " cat"]:
    undo.append(text)
    text += word
print(text)
text = undo.pop()
print(text)
```
[en]
- The text and an empty stack for the older versions.
- Three times something is typed.
- **Before** each change, the old text goes on the stack.
- Now the text changes.
- `Hello my cat`
- Undo: the newest of the old versions comes back.
- `Hello my`
[de]
- Der Text und ein leerer Stapel für die älteren Fassungen.
- Dreimal wird etwas getippt.
- **Vor** jeder Änderung kommt der alte Text auf den Stapel.
- Jetzt ändert sich der Text.
- `Hello my cat`
- Rückgängig: Die neueste der alten Fassungen kommt zurück.
- `Hello my`
## mistakes
[en] **Taking from an empty stack.** Someone presses Undo once too often. Ask first whether there is anything left.
[de] **Vom leeren Stapel nehmen.** Jemand drückt einmal zu oft auf Rückgängig. Frag vorher, ob noch etwas da ist.
```py error
undo = []
print(undo.pop())
```
---
[en] **Taking from the wrong end.** `pop(0)` takes the oldest thing. Then it is not a stack any more.
[de] **Am falschen Ende nehmen.** `pop(0)` nimmt das Älteste. Dann ist es kein Stapel mehr.
```py run
stack = ["old", "middle", "new"]
print(stack.pop(0))
```
## turn
[en] Turn the word around with a stack: put every letter on it, then take them off one by one and print the new word.
[de] Dreh das Wort mit einem Stapel um: Leg jeden Buchstaben darauf, nimm sie dann einzeln herunter und gib das neue Wort aus.
```py starter
word = "maze"
stack = []

```
```py solution needs=append,pop
word = "maze"
stack = []
for letter in word:
    stack.append(letter)
result = ""
while stack:
    result += stack.pop()
print(result)
```
## extra | The stack you use all the time | Der Stapel, den du ständig benutzt
[en] Python itself has a stack, the **call stack**. Every function call puts a new sheet on it, with its own variables. At `return` the sheet is taken off, and the function below goes on. A traceback is nothing but this stack, printed from bottom to top.

If a function calls itself without an end, the stack becomes too high. That is the `RecursionError`.
[de] Python selbst hat einen Stapel, den **Aufrufstapel**. Jeder Funktionsaufruf legt ein neues Blatt mit eigenen Variablen darauf. Bei `return` wird es weggenommen, und die Funktion darunter macht weiter. Ein Traceback ist nichts anderes als dieser Stapel, von unten nach oben ausgegeben.

Ruft sich eine Funktion ohne Ende selbst auf, wird der Stapel zu hoch. Das ist der `RecursionError`.

# queue
## why
[en] A printer gets five jobs at once. If it always took the newest one, the first person would wait for ever. A queue is fair: it keeps the order in which things arrived.
[de] Ein Drucker bekommt fünf Aufträge auf einmal. Nähme er immer den neuesten, würde die erste Person ewig warten. Eine Warteschlange ist gerecht: Sie behält die Reihenfolge, in der etwas ankam.
## lines
```py
from collections import deque
jobs = deque(["letter", "photo"])
jobs.append("poster")
while jobs:
    job = jobs.popleft()
    print("printing", job)
    if job == "photo":
        jobs.append("photo again")
```
[en]
- `deque` has to be imported.
- A queue with two jobs.
- A new job joins at the back.
- As long as somebody is waiting:
- the first in line is taken out,
- and printed.
- The photo was too dark,
- so it has to queue again, at the very back.
[de]
- `deque` muss importiert werden.
- Eine Warteschlange mit zwei Aufträgen.
- Ein neuer Auftrag stellt sich hinten an.
- Solange jemand wartet:
- wird der erste herausgenommen
- und gedruckt.
- Das Foto war zu dunkel,
- also muss es sich noch einmal anstellen, ganz hinten.
## mistakes
[en] **Mixing up the ends.** `append` with `pop` is a stack, `append` with `popleft` is a queue. One small word decides.
[de] **Die Enden verwechseln.** `append` mit `pop` ist ein Stapel, `append` mit `popleft` eine Warteschlange. Ein kleines Wort entscheidet.
```py run
from collections import deque
line = deque(["first", "second", "third"])
print(line.pop())
```
---
[en] **Asking a list for popleft.** Only `deque` has it.
[de] **Eine Liste nach popleft fragen.** Das hat nur `deque`.
```py error
line = ["first", "second"]
line.popleft()
```
## turn
[en] Hot potato: the first one gives the potato away and goes to the back. Do that **4** times, then print who stands in front.
[de] Heiße Kartoffel: Wer vorne steht, gibt sie weiter und stellt sich hinten an. Mach das **4** Mal und gib dann aus, wer vorne steht.
```py starter
from collections import deque

players = deque(["Ann", "Bob", "Cy"])

```
```py solution needs=popleft,for
from collections import deque

players = deque(["Ann", "Bob", "Cy"])
for turn in range(4):
    players.append(players.popleft())
print(players[0])
```
## extra | How slow is pop(0)? | Wie langsam ist pop(0)?
[en] After `pop(0)` a list moves **every** other element one place forward. With 10 elements nobody notices. With 100 000 elements, emptying the list needs about five thousand million moves; the `deque` needs 100 000.

In the words of the racetrack: `pop(0)` is O(n), `popleft()` is O(1).
[de] Nach `pop(0)` schiebt eine Liste **jedes** andere Element um einen Platz nach vorn. Bei 10 Elementen merkt das niemand. Bei 100 000 Elementen braucht das Leeren etwa fünf Milliarden Verschiebungen, der `deque` 100 000.

In den Worten der Rennbahn: `pop(0)` ist O(n), `popleft()` ist O(1).

# linked
## why
[en] A train consists of coaches, and each one is coupled only to the next. If you want to put one in the middle, you open one coupling and close two. The other coaches do not even notice.
[de] Ein Zug besteht aus Wagen, und jeder ist nur an den nächsten gekuppelt. Willst du einen in die Mitte setzen, öffnest du eine Kupplung und schließt zwei. Die übrigen Wagen merken davon nichts.
## lines
```py
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next
train = Node("engine", Node("coal", Node("mail")))
new = Node("people", train.next)
train.next = new
node = train
while node:
    print(node.value)
    node = node.next
```
[en]
- One class is enough: a node.
- Whoever gives no next node gets `None`: the end.
- A value and an arrow.
- Three coaches, coupled one inside the other.
- The new one points to the coal coach,
- and the engine now points to the new one. The order of these two lines matters.
- Start at the front.
- While there is a coach:
- show it
- and go on to the next one.
[de]
- Eine Klasse reicht: ein Knoten.
- Wer keinen nächsten Knoten angibt, bekommt `None`: das Ende.
- Ein Wert und ein Pfeil.
- Drei Wagen, ineinander verschachtelt gekuppelt.
- Der neue zeigt auf den Kohlewagen,
- und die Lok zeigt jetzt auf den neuen. Die Reihenfolge der beiden Zeilen ist wichtig.
- Vorne anfangen.
- Solange es einen Wagen gibt:
- zeig ihn
- und geh zum nächsten.
## mistakes
[en] **Losing the rest of the chain.** If the engine is coupled to the new coach first, nobody knows the old ones any more. They are gone.
[de] **Den Rest der Kette verlieren.** Wird die Lok zuerst an den neuen Wagen gekuppelt, kennt niemand mehr die alten. Sie sind weg.
```py run
train = ["engine", ["coal", ["mail", None]]]
train[1] = ["people", None]
print(train)
```
---
[en] **One step too far.** After the last node comes `None`, and `None` has no value.
[de] **Ein Schritt zu weit.** Nach dem letzten Knoten kommt `None`, und `None` hat keinen Wert.
```py error
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next
last = Node("mail")
print(last.next.value)
```
## turn
[en] Count the nodes of the chain with a loop and print the number.
[de] Zähl mit einer Schleife die Knoten der Kette und gib die Zahl aus.
```py starter
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

chain = Node("a", Node("b", Node("c", Node("d"))))

```
```py solution needs=while
class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

chain = Node("a", Node("b", Node("c", Node("d"))))
count = 0
while chain:
    count += 1
    chain = chain.next
print(count)
```
## extra | List or linked list? | Liste oder verkettete Liste?
[en] - Reading the **1000th** element: a list knows where it is at once. A linked list has to walk there, node by node.
- Putting something in at the **front**: a linked list changes one arrow. A list moves everything.

In practice Python's own list wins almost always, because the computer reads neighbouring memory very fast. `deque` is a linked list of small blocks inside: the best of both.
[de] - Das **1000.** Element lesen: Eine Liste weiß sofort, wo es liegt. Eine verkettete Liste muss hinlaufen, Knoten für Knoten.
- Etwas **vorne** einfügen: Die verkettete Liste ändert einen Pfeil. Die Liste verschiebt alles.

In der Praxis gewinnt fast immer Pythons eigene Liste, weil der Computer benachbarten Speicher sehr schnell liest. `deque` ist innen eine verkettete Liste aus kleinen Blöcken: das Beste aus beiden Welten.

# tree
## why
[en] How big is your photo folder? It is the size of its files, plus the size of each folder in it. And how big are those? The same question again, only smaller. A question like that needs a tree.
[de] Wie groß ist dein Fotoordner? So groß wie seine Dateien, plus die Größe jedes Ordners darin. Und wie groß sind die? Dieselbe Frage noch einmal, nur kleiner. Zu so einer Frage gehört ein Baum.
## lines
```py
photos = {"cat": 3, "trip": {"sea": 8, "night": {"moon": 5}}}
def size(folder):
    total = 0
    for name, inside in folder.items():
        if isinstance(inside, dict):
            total += size(inside)
        else:
            total += inside
    return total
print(size(photos))
```
[en]
- A folder is a dictionary, a file is just its size.
- The function gets **one** folder.
- At first there is nothing.
- Go through everything inside.
- Is it a folder itself?
- Then ask the same question again. The function calls itself.
- Otherwise it is a file:
- simply add its size.
- The size of this folder goes to whoever asked.
- 3 + 8 + 5 = 16
[de]
- Ein Ordner ist ein Dictionary, eine Datei nur ihre Größe.
- Die Funktion bekommt **einen** Ordner.
- Am Anfang ist da nichts.
- Geh alles durch, was drin ist.
- Ist es selbst ein Ordner?
- Dann stell dieselbe Frage noch einmal. Die Funktion ruft sich selbst auf.
- Sonst ist es eine Datei:
- einfach ihre Größe dazuzählen.
- Die Größe dieses Ordners geht an den, der gefragt hat.
- 3 + 8 + 5 = 16
## mistakes
[en] **Throwing away the answer of the call.** The function asks itself, but nobody adds the answer.
[de] **Die Antwort des Aufrufs wegwerfen.** Die Funktion fragt sich selbst, aber niemand zählt die Antwort dazu.
```py run
def size(folder):
    total = 0
    for inside in folder.values():
        if isinstance(inside, dict):
            size(inside)
        else:
            total += inside
    return total

print(size({"a": 3, "b": {"c": 8}}))
```
---
[en] **Forgetting the empty case.** Every tree ends somewhere. If the leaf is not handled, the function falls over the edge.
[de] **Den leeren Fall vergessen.** Jeder Baum endet irgendwo. Wird das Blatt nicht behandelt, fällt die Funktion über den Rand.
```py error
def biggest(node):
    value, left, right = node
    return max(value, biggest(left), biggest(right))

print(biggest((5, None, None)))
```
## turn
[en] Write `leaves(node)`. A node is a list of its children. It returns the number of leaves: an empty list is one leaf. Print `leaves(tree)`.
[de] Schreib `leaves(node)`. Ein Knoten ist eine Liste seiner Kinder. Die Funktion gibt die Zahl der Blätter zurück: Eine leere Liste ist ein Blatt. Gib `leaves(tree)` aus.
```py starter
tree = [[], [[], [[]]], []]

```
```py solution needs=def,return
tree = [[], [[], [[]]], []]
def leaves(node):
    if not node:
        return 1
    return sum(leaves(child) for child in node)
print(leaves(tree))
```
## extra | Trees you already know | Bäume, die du schon kennst
[en] - The **syntax tree** in the clock tower: Python turns `2 + 3 * 4` into a tree before it calculates.
- **HTML**: a page is a tree of tags. You will see that in the radio house.
- **Class hierarchies**: `object` is the root of all classes.
- **Chess programs** build a tree of all moves and answers. It grows so quickly that they have to stop after a few levels.
[de] - Der **Syntaxbaum** im Uhrturm: Python macht aus `2 + 3 * 4` einen Baum, bevor es rechnet.
- **HTML**: Eine Seite ist ein Baum aus Tags. Das siehst du im Funkhaus.
- **Klassen**: `object` ist die Wurzel aller Klassen.
- **Schachprogramme** bauen einen Baum aus allen Zügen und Antworten. Er wächst so schnell, dass sie nach einigen Ebenen aufhören müssen.

# graph
## why
[en] "Which stop comes after the market?" You do not need a drawing for that. A list of neighbours for each stop is enough, and the computer can even read it. That is all a graph is.
[de] „Welche Haltestelle kommt nach dem Markt?“ Dafür brauchst du keine Zeichnung. Für jede Haltestelle eine Liste der Nachbarn reicht, und die kann sogar der Computer lesen. Mehr ist ein Graph nicht.
## lines
```py
roads = [("gate", "well"), ("well", "tower"), ("gate", "oak")]
graph = {}
for first, second in roads:
    graph.setdefault(first, []).append(second)
    graph.setdefault(second, []).append(first)
print(graph["well"])
most = max(graph, key=lambda place: len(graph[place]))
print(most)
```
[en]
- The roads as pairs. This is how you would write them down.
- The graph starts empty.
- Take one road after the other.
- The first place gets the second as a neighbour. `setdefault` makes an empty list if the place is new.
- And the other way round, because you can walk in both directions.
- `['gate', 'tower']`
- The place with the most neighbours,
- here `gate`, because it stands first among equals.
[de]
- Die Straßen als Paare. So würdest du sie aufschreiben.
- Der Graph ist am Anfang leer.
- Nimm eine Straße nach der anderen.
- Der erste Ort bekommt den zweiten als Nachbarn. `setdefault` legt eine leere Liste an, wenn der Ort neu ist.
- Und umgekehrt, denn man kann in beide Richtungen gehen.
- `['gate', 'tower']`
- Der Ort mit den meisten Nachbarn,
- hier `gate`, weil er bei Gleichstand zuerst dasteht.
## mistakes
[en] **A one-way street by accident.** If only one direction is stored, you can go there, but not back.
[de] **Aus Versehen eine Einbahnstraße.** Wird nur eine Richtung gespeichert, kommst du hin, aber nicht zurück.
```py error
graph = {"gate": ["well"]}
print(graph["gate"])
print(graph["well"])
```
---
[en] **Mixing up x and y.** In a list of rows, the row comes first. In a maze that is not square, the mistake even crashes.
[de] **x und y verwechseln.** In einer Liste aus Zeilen kommt die Zeile zuerst. Ist das Labyrinth nicht quadratisch, stürzt der Fehler sogar ab.
```py error
maze = ["S...G", "#####"]
x, y = 4, 0
print(maze[x][y])
```
## turn
[en] Count the free fields (`.`) next to the field in the middle, `x = 1` and `y = 1`: right, left, below and above. Print the number.
[de] Zähl die freien Felder (`.`) neben dem Feld in der Mitte, `x = 1` und `y = 1`: rechts, links, darunter und darüber. Gib die Zahl aus.
```py starter
maze = [
    "#.#",
    "..#",
    "#.#",
]
x, y = 1, 1

```
```py solution needs=for
maze = [
    "#.#",
    "..#",
    "#.#",
]
x, y = 1, 1
count = 0
for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
    if maze[y + dy][x + dx] == ".":
        count += 1
print(count)
```
## extra | Kinds of graphs | Arten von Graphen
[en] - **Directed**: the edges have a direction. A link leads from one page to another, but not back.
- **Weighted**: every edge has a number, such as kilometres or minutes.
- **With circles or without**: recipes and timetables have none, because nothing can wait for itself. Such graphs can be put in an order: first dough, then oven. Python has a tool for that, `graphlib`.
[de] - **Gerichtet**: Die Kanten haben eine Richtung. Ein Link führt von einer Seite zur anderen, aber nicht zurück.
- **Gewichtet**: Jede Kante trägt eine Zahl, etwa Kilometer oder Minuten.
- **Mit oder ohne Kreise**: Rezepte und Zeitpläne haben keine, denn nichts kann auf sich selbst warten. Solche Graphen lassen sich in eine Reihenfolge bringen: erst Teig, dann Ofen. Python hat dafür ein Werkzeug, `graphlib`.
```py run
from graphlib import TopologicalSorter

needs = {"cake": {"oven", "dough"}, "dough": {"flour"}, "oven": set(), "flour": set()}
print(list(TopologicalSorter(needs).static_order())[-1])
```

# search
## why
[en] You have lost your key somewhere in a big house. Either you go through one corridor to the very end and then come back, or you first look into all the rooms near you, then into those a little further away. Both find the key. But only the second way finds the **nearest** one.
[de] Du hast irgendwo in einem großen Haus deinen Schlüssel verloren. Entweder gehst du einen Flur bis ganz zum Ende und kommst dann zurück, oder du siehst erst in alle Zimmer in deiner Nähe und dann in die etwas weiter weg. Beides findet den Schlüssel. Aber nur der zweite Weg findet den **nächsten**.
## lines
```py
from collections import deque
roads = {"A": "BC", "B": "AD", "C": "AD", "D": "BC"}
steps = {"A": 0}
todo = deque(["A"])
while todo:
    place = todo.popleft()
    for other in roads[place]:
        if other not in steps:
            steps[other] = steps[place] + 1
            todo.append(other)
print(steps)
```
[en]
- The queue for everything that is still open.
- A graph with a circle: from A over B, D and C back to A. The neighbours have names of one letter, so a text is enough.
- `steps` does two jobs: it knows what was seen, and how far away it is.
- The start waits in the queue.
- While something is open:
- take the place that has waited longest.
- Look at each neighbour.
- Only if it is new. Without this line the program would run for ever.
- It is one step further away than the place you come from.
- Later it is its turn.
- `{'A': 0, 'B': 1, 'C': 1, 'D': 2}`
[de]
- Die Warteschlange für alles, was noch offen ist.
- Ein Graph mit Kreis: von A über B, D und C zurück zu A. Die Nachbarn heißen nur A bis D, also reicht ein Text.
- `steps` macht zweierlei: Es weiß, was gesehen wurde, und wie weit es weg ist.
- Der Start wartet in der Schlange.
- Solange etwas offen ist:
- nimm den Ort, der am längsten wartet.
- Sieh jeden Nachbarn an.
- Nur wenn er neu ist. Ohne diese Zeile liefe das Programm ewig.
- Er ist einen Schritt weiter weg als der Ort, von dem du kommst.
- Später ist er an der Reihe.
- `{'A': 0, 'B': 1, 'C': 1, 'D': 2}`
## mistakes
[en] **Forgetting what was seen.** With a circle, the search never ends. This example stops after 6 steps so that you can watch it.
[de] **Vergessen, was man gesehen hat.** Mit einem Kreis endet die Suche nie. Dieses Beispiel hört nach 6 Schritten auf, damit du zusehen kannst.
```py run
roads = {"A": ["B"], "B": ["A"]}
todo, count = ["A"], 0
while todo and count < 6:
    place = todo.pop()
    count += 1
    print(place, end=" ")
    todo += roads[place]
```
---
[en] **Marking too late.** If a place only counts as seen when it is taken out, it can stand in the queue several times. The answer stays right, but the search becomes slow. Mark it when you put it in.
[de] **Zu spät abhaken.** Gilt ein Ort erst beim Herausnehmen als gesehen, kann er mehrmals in der Schlange stehen. Die Antwort stimmt trotzdem, aber die Suche wird langsam. Hak ihn beim Hineinlegen ab.
## turn
[en] Print how many places can be reached from `"A"`, with A itself.
[de] Gib aus, wie viele Orte von `"A"` aus erreichbar sind, A mitgezählt.
```py starter
roads = {"A": ["B"], "B": ["A", "C"], "C": [], "D": ["A"]}

```
```py solution needs=while
roads = {"A": ["B"], "B": ["A", "C"], "C": [], "D": ["A"]}
seen, todo = {"A"}, ["A"]
while todo:
    for other in roads[todo.pop()]:
        if other not in seen:
            seen.add(other)
            todo.append(other)
print(len(seen))
```
## extra | Depth with recursion | Tiefensuche mit Rekursion
[en] Depth-first search needs a stack, and Python has one already: the call stack. So the shortest version calls itself.

It is beautiful, but Python stops after about 1000 calls inside each other. In a maze with a very long way, the version with your own stack is safer.
[de] Die Tiefensuche braucht einen Stapel, und Python hat schon einen: den Aufrufstapel. Deshalb ruft die kürzeste Fassung sich selbst auf.

Das ist schön, aber Python bricht nach etwa 1000 ineinander verschachtelten Aufrufen ab. In einem Labyrinth mit sehr langem Weg ist die Fassung mit eigenem Stapel sicherer.
```py run
roads = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["A"]}

def visit(place, seen):
    if place not in seen:
        seen.append(place)
        for other in roads[place]:
            visit(other, seen)
    return seen

print(visit("A", []))
```

# path
## why
[en] Water that is poured into a maze flows into all corridors at the same speed. Where it arrives first, the way was shortest. Whoever remembers at every field where the water came from can walk back from the goal to the start.
[de] Wasser, das du in ein Labyrinth gießt, läuft überall gleich schnell. Wo es zuerst ankommt, war der Weg am kürzesten. Wer sich an jedem Feld merkt, woher das Wasser kam, kann vom Ziel zum Start zurückgehen.
## lines
```py
came = {"gate": None, "well": "gate", "tower": "well"}
place = "tower"
way = []
while place:
    way.append(place)
    place = came[place]
way.reverse()
print(" -> ".join(way))
```
[en]
- The search has written down for each place where it came from. The start came from nowhere.
- We begin at the goal.
- The way is still empty.
- `None` ends the loop: then we are at the start.
- Note the place
- and go one step back.
- The way was found backwards, so turn it round.
- `gate -> well -> tower`
[de]
- Die Suche hat für jeden Ort notiert, woher sie kam. Der Start kam von nirgendwo.
- Wir fangen am Ziel an.
- Der Weg ist noch leer.
- `None` beendet die Schleife: Dann sind wir am Start.
- Den Ort notieren
- und einen Schritt zurückgehen.
- Der Weg wurde rückwärts gefunden, also umdrehen.
- `gate -> well -> tower`
## mistakes
[en] **A list that all ways share.** `append` changes the same list for every way. `path + [other]` makes a new one.
[de] **Eine Liste, die sich alle Wege teilen.** `append` ändert dieselbe Liste für jeden Weg. `path + [other]` macht eine neue.
```py run
path = ["gate"]
first = path
first.append("well")
second = path
second.append("oak")
print(first, second)
```
---
[en] **Counting steps when the roads have lengths.** Fewest changes is not the same as fastest. As soon as the edges have different numbers, you need Dijkstra.
[de] **Schritte zählen, obwohl die Straßen verschieden lang sind.** Am wenigsten umsteigen ist nicht dasselbe wie am schnellsten. Sobald die Kanten verschiedene Zahlen tragen, brauchst du Dijkstra.
```py run
direct = [30]
detour = [4, 6, 5]
print(len(direct) < len(detour), sum(direct) < sum(detour))
```
## turn
[en] A heap gives out the smallest entry first. Put all pairs into it with `heappush` and take **two** out with `heappop`. Print the names of these two places, one per line.
[de] Ein Heap gibt den kleinsten Eintrag zuerst heraus. Leg alle Paare mit `heappush` hinein und nimm **zwei** mit `heappop` heraus. Gib die Namen dieser zwei Orte aus, einen pro Zeile.
```py starter
from heapq import heappop, heappush

places = [(12, "tower"), (3, "well"), (7, "oak")]
heap = []

```
```py solution needs=for,print
from heapq import heappop, heappush

places = [(12, "tower"), (3, "well"), (7, "oak")]
heap = []
for pair in places:
    heappush(heap, pair)
for count in range(2):
    print(heappop(heap)[1])
```
## extra | How a route planner thinks | Wie ein Routenplaner denkt
[en] Dijkstra spreads in all directions, even away from the goal. Real planners add a guess: "How far is it as the crow flies?" They prefer places for which *way so far + guess* is small. This is called **A\*** (say: A star). It finds the same way and looks at far fewer places.

Figures in computer games find their way like this, too.
[de] Dijkstra breitet sich in alle Richtungen aus, auch weg vom Ziel. Echte Planer schätzen zusätzlich: „Wie weit ist es Luftlinie?“ Sie bevorzugen Orte, bei denen *bisheriger Weg + Schätzung* klein ist. Das heißt **A\*** (sprich: A-Stern). Es findet denselben Weg und sieht sich viel weniger Orte an.

Auch Figuren in Computerspielen finden so ihren Weg.
