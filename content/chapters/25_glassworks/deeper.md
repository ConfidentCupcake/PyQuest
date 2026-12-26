# window
## why
[en] A console program is like a phone call: question, answer, next question. A window is like a shop: it is open, and customers come whenever they like and point at whatever they like. The shopkeeper has to wait and react.
[de] Ein Konsolenprogramm ist wie ein Telefongespräch: Frage, Antwort, nächste Frage. Ein Fenster ist wie ein Laden: Er ist offen, und die Kundschaft kommt, wann sie will, und zeigt auf das, was sie will. Wer den Laden führt, muss warten und reagieren.
## lines
```py
import tkinter as tk
window = tk.Tk()
window.title("Greeting")
label = tk.Label(window, text="Good morning")
label.pack()
label["text"] = "Good evening"
print(window.title(), "-", label["text"])
```
[en]
- `tk` is the usual short name.
- The main window. There is only **one** `Tk()` in a program.
- What stands in its title bar.
- A text that belongs to the window. It is not visible yet.
- Now it has a place, from top to bottom.
- Properties work like entries of a dictionary.
- Without a value in the brackets, `title()` tells you the title.
[de]
- `tk` ist die übliche Abkürzung.
- Das Hauptfenster. In einem Programm gibt es nur **ein** `Tk()`.
- Was in der Titelleiste steht.
- Ein Text, der zum Fenster gehört. Er ist noch nicht zu sehen.
- Jetzt hat er einen Platz, von oben nach unten.
- Eigenschaften funktionieren wie Einträge eines Dictionarys.
- Ohne Wert in den Klammern verrät dir `title()` den Titel.
## mistakes
[en] **Forgetting mainloop.** The program reaches its end at once, and the window is gone before you see it.
[de] **Das mainloop vergessen.** Das Programm ist sofort zu Ende, und das Fenster ist weg, bevor du es siehst.
```py show
window = tk.Tk()
tk.Label(window, text="Hello?").pack()
# here window.mainloop() is missing
```
---
[en] **Creating a widget without giving it a place.** Without `pack` or `grid` it exists, but nobody sees it. There is no error message.
[de] **Ein Widget anlegen, ihm aber keinen Platz geben.** Ohne `pack` oder `grid` gibt es das Widget, aber niemand sieht es. Eine Fehlermeldung kommt nicht.
```py run
import tkinter as tk

window = tk.Tk()
label = tk.Label(window, text="Can you see me?")
print(repr(label.winfo_manager()))
label.pack()
print(repr(label.winfo_manager()))
```
## turn
[en] Make a window with the title `Weather` and a label with the text `Sunny`. Then print both, one per line: `window.title()` and the text of the label.
[de] Mach ein Fenster mit dem Titel `Weather` und ein Label mit dem Text `Sunny`. Gib dann beides aus, eins pro Zeile: `window.title()` und den Text des Labels.
```py starter
import tkinter as tk

window = tk.Tk()

```
```py solution needs=Label,Weather
import tkinter as tk

window = tk.Tk()
window.title("Weather")
label = tk.Label(window, text="Sunny")
label.pack()
print(window.title())
print(label["text"])
```
## extra | Other ways to a window | Andere Wege zum Fenster
[en] - **ttk** is a newer set of widgets inside tkinter. `from tkinter import ttk` and `ttk.Button` look like the buttons of your computer.
- **Qt** (`PySide6`) is much bigger. Many professional programs use it.
- **pygame** draws everything itself, that is why PyQuest uses it.
- **A website** needs no window at all: the browser is the window. That is the next building.
[de] - **ttk** ist ein neuerer Satz Widgets in tkinter. Mit `from tkinter import ttk` sieht `ttk.Button` aus wie die Knöpfe deines Computers.
- **Qt** (`PySide6`) ist viel größer. Viele professionelle Programme benutzen es.
- **pygame** zeichnet alles selbst, darum nutzt PyQuest es.
- **Eine Website** braucht gar kein eigenes Fenster: Der Browser ist das Fenster. Das ist das nächste Gebäude.

# button
## why
[en] You give a friend your number and say: "Call me when the parcel arrives." You do not stand at the door all day. The number is the function, and the parcel is the click.
[de] Du gibst jemandem deine Nummer und sagst: „Ruf mich an, wenn das Paket kommt.“ Du stehst nicht den ganzen Tag an der Tür. Die Nummer ist die Funktion, und das Paket ist der Klick.
## lines
```py
import tkinter as tk
window = tk.Tk()
light = tk.Label(window, text="off")
def switch():
    light["text"] = "on" if light["text"] == "off" else "off"
button = tk.Button(window, text="Light", command=switch)
for click in range(3):
    button.invoke()
print(light["text"])
```
[en]
- As always.
- The window.
- The label shows the state of the light.
- The callback. It gets nothing and returns nothing.
- It changes what is shown.
- The button remembers the function. Nothing is switched yet.
- Three clicks,
- made by the program.
- off, on, off, **on**
[de]
- Wie immer.
- Das Fenster.
- Das Label zeigt den Zustand der Lampe.
- Der Callback. Er bekommt nichts und gibt nichts zurück.
- Er ändert, was man sieht.
- Der Knopf merkt sich die Funktion. Geschaltet wird noch nichts.
- Drei Klicks,
- vom Programm gemacht.
- off, on, off, **on**
## mistakes
[en] **Brackets behind the function.** `command=greet()` calls it now. The button gets `None` and later does nothing.
[de] **Klammern hinter der Funktion.** `command=greet()` ruft sie jetzt auf. Der Knopf bekommt `None` und tut später nichts.
```py error
def greet():
    print("Hello")

command = greet()
command()
```
---
[en] **Waiting for a return value.** Nobody catches what a callback returns. If you need the result later, write it into a widget, an attribute or a list.
[de] **Auf einen Rückgabewert warten.** Was ein Callback zurückgibt, fängt niemand auf. Brauchst du das Ergebnis später, schreib es in ein Widget, ein Attribut oder eine Liste.
```py run
import tkinter as tk

window = tk.Tk()
clicks = []
button = tk.Button(window, text="+", command=lambda: clicks.append("x"))
button.invoke()
button.invoke()
print(len(clicks))
```
## turn
[en] Write the function `down` that makes the number in the label smaller by 1, but never smaller than 0. Give it to a button and press the button **5** times. Print the text of the label.
[de] Schreib die Funktion `down`, die die Zahl im Label um 1 kleiner macht, aber nie kleiner als 0. Gib sie einem Knopf und drück ihn **5** Mal. Gib den Text des Labels aus.
```py starter
import tkinter as tk

window = tk.Tk()
label = tk.Label(window, text="3")

```
```py solution needs=def,Button,invoke
import tkinter as tk

window = tk.Tk()
label = tk.Label(window, text="3")
def down():
    label["text"] = max(0, int(label["text"]) - 1)
button = tk.Button(window, text="-1", command=down)
for click in range(5):
    button.invoke()
print(label["text"])
```
## extra | A window as a class | Ein Fenster als Klasse
[en] As soon as there are more than two callbacks, they all need the same widgets. Then a class is the tidy way: the widgets are attributes, the callbacks are methods. `self.add` is a method that already knows its object, so it can be handed over like any other function.
[de] Sobald es mehr als zwei Callbacks gibt, brauchen alle dieselben Widgets. Dann ist eine Klasse der ordentliche Weg: Die Widgets sind Attribute, die Callbacks Methoden. `self.add` ist eine Methode, die ihr Objekt schon kennt, deshalb lässt sie sich übergeben wie jede andere Funktion.
```py run
import tkinter as tk

class Counter:
    def __init__(self, window):
        self.count = 0
        self.label = tk.Label(window, text="0")
        self.button = tk.Button(window, text="+", command=self.add)

    def add(self):
        self.count += 1
        self.label["text"] = self.count

counter = Counter(tk.Tk())
counter.button.invoke()
print(counter.count)
```

# entry
## why
[en] A form at the town hall has empty lines. Some people write their age in words, some leave it out, one draws a flower. A good clerk points at the line and asks again. A good window does the same.
[de] Ein Formular im Rathaus hat leere Zeilen. Manche schreiben ihr Alter in Worten, manche lassen es weg, jemand malt eine Blume. Wer dort gut arbeitet, zeigt auf die Zeile und fragt noch einmal. Ein gutes Fenster macht es genauso.
## lines
```py
import tkinter as tk
window = tk.Tk()
name, answer = tk.Entry(window), tk.Label(window)
def greet():
    typed = name.get().strip()
    answer["text"] = f"Hello {typed}!" if typed else "Who?"
greet()
print(answer["text"])
name.insert(0, "  Mia ")
greet()
print(answer["text"])
```
[en]
- As always.
- The window.
- A field to type in and a place for the answer.
- This would be the callback of a button.
- Read the text and cut off spaces at both ends.
- An empty text counts as `False`. Then the window asks.
- You may also call the function yourself.
- `Who?`
- Text into the field, at place 0. Somebody typed spaces as well.
- And once more.
- `Hello Mia!`
[de]
- Wie immer.
- Das Fenster.
- Ein Feld zum Eintippen und ein Platz für die Antwort.
- Das wäre der Callback eines Knopfs.
- Den Text lesen und Leerzeichen an beiden Enden abschneiden.
- Ein leerer Text zählt als `False`. Dann fragt das Fenster nach.
- Du darfst die Funktion auch selbst aufrufen.
- `Who?`
- Text ins Feld, an Stelle 0. Jemand hat auch Leerzeichen getippt.
- Und noch einmal.
- `Hello Mia!`
## mistakes
[en] **Reading too early.** `get()` outside of a function reads the field when the program starts. At that time it is still empty.
[de] **Zu früh lesen.** Steht `get()` außerhalb einer Funktion, wird das Feld beim Start gelesen. Da ist es noch leer.
```py error
import tkinter as tk

window = tk.Tk()
entry = tk.Entry(window)
age = int(entry.get())
```
---
[en] **Calculating with text.** Two fields, one plus: that glues the texts together.
[de] **Mit Text rechnen.** Zwei Felder, ein Plus: Das klebt die Texte aneinander.
```py run
first, second = "20", "22"
print(first + second, int(first) + int(second))
```
## turn
[en] Write `add()`: it reads both fields as numbers and writes the sum into `result`. With anything else, `result` should say `?`. Call it twice, as given below, and print the text of `result` after each call. Before the second call, put a `5` into `b`.
[de] Schreib `add()`: Die Funktion liest beide Felder als Zahlen und schreibt die Summe in `result`. Bei allem anderen soll in `result` ein `?` stehen. Ruf sie zweimal auf und gib nach jedem Aufruf den Text von `result` aus. Setz vor dem zweiten Aufruf eine `5` in `b`.
```py starter
import tkinter as tk

window = tk.Tk()
a, b, result = tk.Entry(window), tk.Entry(window), tk.Label(window)
a.insert(0, "7")

```
```py solution needs=def,except
import tkinter as tk

window = tk.Tk()
a, b, result = tk.Entry(window), tk.Entry(window), tk.Label(window)
a.insert(0, "7")
def add():
    try:
        result["text"] = int(a.get()) + int(b.get())
    except ValueError:
        result["text"] = "?"
add()
print(result["text"])
b.insert(0, "5")
add()
print(result["text"])
```
## extra | StringVar: a value that shows itself | StringVar: ein Wert, der sich selbst zeigt
[en] A `StringVar` is a small box for a text. Several widgets can look at the same box. If the box changes, all of them change, without any line for it. `IntVar` and `BooleanVar` do the same for numbers and for a `Checkbutton`.
[de] Eine `StringVar` ist ein Kästchen für einen Text. Mehrere Widgets können auf dasselbe Kästchen schauen. Ändert sich das Kästchen, ändern sich alle, ganz ohne eigene Zeile. `IntVar` und `BooleanVar` machen dasselbe für Zahlen und für einen `Checkbutton`.
```py run
import tkinter as tk

window = tk.Tk()
name = tk.StringVar(value="Mia")
entry = tk.Entry(window, textvariable=name)
label = tk.Label(window, textvariable=name)
name.set("Tom")
print(entry.get(), label["text"])
```

# grid
## why
[en] Furniture in an empty room: you can push things around until they fit, and when the window is bigger, everything is wrong again. Or you draw a grid on the floor and say: the table stands in row 1, column 2. The grid works out the rest.
[de] Möbel in einem leeren Zimmer: Du kannst schieben, bis es passt, und sobald das Fenster größer ist, stimmt wieder nichts. Oder du zeichnest ein Raster auf den Boden und sagst: Der Tisch steht in Zeile 1, Spalte 2. Den Rest rechnet das Raster aus.
## lines
```py
import tkinter as tk
window = tk.Tk()
keys = "789456123"
for number, digit in enumerate(keys):
    row, column = divmod(number, 3)
    button = tk.Button(window, text=digit)
    button.grid(row=row, column=column, sticky="ew")
    print(digit, row, column, end=" | ")
window.columnconfigure(0, weight=1)
```
[en]
- As always.
- The window.
- The keys of a calculator, as they are read.
- `enumerate` counts along from 0.
- `divmod(7, 3)` is `(2, 1)`: how many full rows, and how many are left over.
- One button for each digit,
- into its field, pulled to the full width.
- Just for checking.
- If the window is made wider, column 0 gets the new space.
[de]
- Wie immer.
- Das Fenster.
- Die Tasten eines Taschenrechners, in Leserichtung.
- `enumerate` zählt ab 0 mit.
- `divmod(7, 3)` ist `(2, 1)`: wie viele volle Zeilen, und wie viel übrig bleibt.
- Für jede Ziffer ein Knopf,
- in sein Feld, auf volle Breite gezogen.
- Nur zur Kontrolle.
- Wird das Fenster breiter gezogen, bekommt Spalte 0 den neuen Platz.
## mistakes
[en] **Every button does the same.** The classic with `lambda` in a loop: they all share one variable, and it holds the last value.
[de] **Alle Knöpfe tun dasselbe.** Der Klassiker mit `lambda` in der Schleife: Alle teilen sich eine Variable, und darin steht der letzte Wert.
```py run
actions = []
for digit in "123":
    actions.append(lambda: print(digit, end=" "))
for action in actions:
    action()
```
---
[en] **pack and grid in the same window.** Both want to be in charge.
[de] **pack und grid im selben Fenster.** Beide wollen bestimmen.
```py error
import tkinter as tk

window = tk.Tk()
tk.Label(window, text="a").pack()
tk.Label(window, text="b").grid(row=0, column=0)
```
## turn
[en] Place the six letters in **two** columns: `a` and `b` in row 0, `c` and `d` in row 1 and so on. Use a loop. Print `row` and `column` of each label, with a space between, one label per line.
[de] Setz die sechs Buchstaben in **zwei** Spalten: `a` und `b` in Zeile 0, `c` und `d` in Zeile 1 und so weiter. Benutze eine Schleife. Gib danach für jedes Label `row` und `column` aus, getrennt durch ein Leerzeichen, ein Label pro Zeile.
```py starter
import tkinter as tk

window = tk.Tk()
labels = [tk.Label(window, text=letter) for letter in "abcdef"]

```
```py solution needs=grid,for+number
import tkinter as tk

window = tk.Tk()
labels = [tk.Label(window, text=letter) for letter in "abcdef"]
for number, label in enumerate(labels):
    row, column = divmod(number, 2)
    label.grid(row=row, column=column)
    print(row, column)
```
## extra | Frames: windows in the window | Frames: Fenster im Fenster
[en] A `Frame` is an empty box that can hold widgets and has a layout of its own. A calculator has a display at the top and a field of keys below. The window uses `pack` for the two boxes, and inside the key box `grid` is in charge. So both may be used in one program, only not in the same box.
[de] Ein `Frame` ist ein leerer Kasten, der Widgets enthält und eine eigene Anordnung hat. Ein Taschenrechner hat oben eine Anzeige und darunter ein Tastenfeld. Das Fenster ordnet die beiden Kästen mit `pack` an, und im Tastenkasten bestimmt `grid`. So darf beides in einem Programm vorkommen, nur nicht im selben Kasten.
```py run
import tkinter as tk

window = tk.Tk()
display = tk.Label(window, text="0")
display.pack()
keys = tk.Frame(window)
keys.pack()
tk.Button(keys, text="1").grid(row=0, column=0)
print(len(window.winfo_children()), len(keys.winfo_children()))
```

# events
## why
[en] A guard dog sleeps until something happens. It does not run round the house every second to look. `bind` tells the dog which sound to wake up for.
[de] Ein Wachhund schläft, bis etwas passiert. Er rennt nicht jede Sekunde ums Haus, um nachzusehen. `bind` sagt dem Hund, bei welchem Geräusch er aufwachen soll.
## lines
```py
class Event:
    def __init__(self, keysym):
        self.keysym = keysym
MOVES = {"Left": -1, "Right": 1}
x = 5
def pressed(event):
    global x
    x += MOVES.get(event.keysym, 0)
for key in ["Right", "Right", "a", "Left"]:
    pressed(Event(key))
print(x)
```
[en]
- A small stand-in for the events of tkinter, so that we can try the callback without a window.
- It is created with the name of a key.
- That is all our callback needs.
- Which key moves by how much.
- The place of the figure.
- The callback gets **one** value: the event.
- It changes the variable outside.
- Keys that are not in the dictionary count as 0.
- Four keys,
- one after the other.
- 5 + 1 + 1 + 0 - 1 = 6
[de]
- Ein kleiner Ersatz für die Events von tkinter, damit wir den Callback ohne Fenster ausprobieren können.
- Er wird mit dem Namen einer Taste angelegt.
- Mehr braucht unser Callback nicht.
- Welche Taste um wie viel bewegt.
- Der Platz der Figur.
- Der Callback bekommt **einen** Wert: das Event.
- Er ändert die Variable draußen.
- Tasten, die nicht im Dictionary stehen, zählen 0.
- Vier Tasten,
- eine nach der anderen.
- 5 + 1 + 1 + 0 - 1 = 6
## mistakes
[en] **A callback without a parameter.** `command` calls the function with nothing, but `bind` hands over the event.
[de] **Ein Callback ohne Parameter.** `command` ruft die Funktion ohne alles auf, `bind` übergibt aber das Event.
```py error
def pressed():
    print("key")

event = "Return"
pressed(event)
```
---
[en] **Sleeping in the callback.** With `time.sleep(5)` the window cannot even be closed for five seconds. Use `after` and go home at once.
[de] **Im Callback schlafen.** Bei `time.sleep(5)` lässt sich das Fenster fünf Sekunden lang nicht einmal schließen. Nimm `after` und geh sofort nach Hause.
```py show
def slow():
    label["text"] = "Wait ..."
    window.after(5000, finish)      # not: time.sleep(5); finish()
```
## turn
[en] `after` calls functions in the order of their time. Build that yourself: sort the plan by the number of milliseconds and call the functions. Every function gives back a text. Print the texts, one per line.
[de] `after` ruft Funktionen in der Reihenfolge ihrer Zeit auf. Bau das nach: Sortiere den Plan nach den Millisekunden und ruf die Funktionen auf. Jede Funktion gibt einen Text zurück. Gib die Texte aus, einen pro Zeile.
```py starter
plan = [
    (3000, lambda: "Go!"),
    (1000, lambda: "Ready"),
    (2000, lambda: "Steady"),
]

```
```py solution needs=sort,for
plan = [
    (3000, lambda: "Go!"),
    (1000, lambda: "Ready"),
    (2000, lambda: "Steady"),
]
for time, function in sorted(plan, key=lambda entry: entry[0]):
    print(function())
```
## extra | A tiny game | Ein winziges Spiel
[en] With `bind`, `after` and a `Canvas` you have everything a small game needs. The arrow keys change the direction, `after` calls the next picture 30 times a second, and `canvas.move` shifts the figure. Compare it with the loop from the shipyard: there **you** ask for the events, here the window brings them.
[de] Mit `bind`, `after` und einer `Canvas` hast du alles, was ein kleines Spiel braucht. Die Pfeiltasten ändern die Richtung, `after` ruft 30-mal pro Sekunde das nächste Bild auf, und `canvas.move` verschiebt die Figur. Vergleich es mit der Schleife aus der Werft: Dort fragst **du** nach den Ereignissen, hier bringt sie das Fenster.
```py show
def step():
    canvas.move(ball, speed, 0)
    window.after(33, step)

canvas = tk.Canvas(window, width=300, height=100)
canvas.pack()
ball = canvas.create_oval(10, 40, 30, 60, fill="orange")
speed = 3
step()
```

# files
## why
[en] Nobody trusts a notebook whose pages are empty after closing it. And nobody likes a shop in which one wrong step throws everything away without asking. Saving and asking make a toy into a tool.
[de] Niemand vertraut einem Heft, dessen Seiten nach dem Zuklappen leer sind. Und niemand mag einen Laden, in dem ein falscher Schritt alles ohne Rückfrage wegwirft. Erst Speichern und Nachfragen machen aus einem Spielzeug ein Werkzeug.
## lines
```py
import json
from pathlib import Path
path = Path("todo.json")
tasks = [dict(text="A", done=True), dict(text="B", done=False)]
path.write_text(json.dumps(tasks), encoding="utf-8")
def load(path):
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))
print([task["text"] for task in load(path) if not task["done"]])
```
[en]
- JSON turns lists and dictionaries into text.
- And `Path` writes it into a file.
- Next to the program.
- What the program knows. No window anywhere!
- Saving in one line.
- Loading as a function of its own,
- because at the very first start there is no file.
- Then the list is simply empty.
- Otherwise text becomes lists and dictionaries again.
- `['B']`
[de]
- JSON macht aus Listen und Dictionarys Text.
- Und `Path` schreibt ihn in eine Datei.
- Neben dem Programm.
- Was das Programm weiß. Nirgends ein Fenster!
- Speichern in einer Zeile.
- Laden als eigene Funktion,
- denn beim allerersten Start gibt es keine Datei.
- Dann ist die Liste einfach leer.
- Sonst werden aus Text wieder Listen und Dictionarys.
- `['B']`
## mistakes
[en] **Ignoring Cancel.** The dialog gives back an empty text, and `open("")` crashes.
[de] **Abbrechen übersehen.** Der Dialog gibt einen leeren Text zurück, und `open("")` stürzt ab.
```py error
path = ""
with open(path, "w", encoding="utf-8") as file:
    file.write("my notes")
```
---
[en] **Everything in the callback.** If a callback reads the fields, calculates, saves and shows the result, you can only test it by clicking. Let it call three small functions instead.
[de] **Alles im Callback.** Liest ein Callback die Felder, rechnet, speichert und zeigt das Ergebnis, kannst du ihn nur durch Klicken testen. Lass ihn stattdessen drei kleine Funktionen aufrufen.
## turn
[en] Write `summary(tasks)` without any window. It returns a text such as `1 of 3 done`. Print `summary(tasks)`.
[de] Schreib `summary(tasks)` ganz ohne Fenster. Die Funktion gibt einen Text wie `1 of 3 done` zurück. Gib `summary(tasks)` aus.
```py starter
tasks = [
    {"text": "Buy bread", "done": True},
    {"text": "Sweep", "done": False},
    {"text": "Call Ann", "done": False},
]

```
```py solution needs=def,return
tasks = [
    {"text": "Buy bread", "done": True},
    {"text": "Sweep", "done": False},
    {"text": "Call Ann", "done": False},
]
def summary(tasks):
    done = sum(task["done"] for task in tasks)
    return f"{done} of {len(tasks)} done"
print(summary(tasks))
```
## extra | Closing with unsaved changes | Schließen mit ungespeicherten Änderungen
[en] The X in the corner is an event, too. `window.protocol("WM_DELETE_WINDOW", quit_program)` calls your function instead of closing at once. There you can ask whether to save. If the answer is yes or no, call `window.destroy()`. With "Cancel" you simply do nothing.
[de] Auch das X in der Ecke ist ein Ereignis. `window.protocol("WM_DELETE_WINDOW", quit_program)` ruft deine Funktion auf, statt sofort zu schließen. Dort kannst du fragen, ob gespeichert werden soll. Bei Ja oder Nein rufst du danach `window.destroy()` auf. Bei „Abbrechen“ tust du einfach nichts.
```py show
def quit_program():
    answer = messagebox.askyesnocancel("Notes", "Save before closing?")
    if answer is None:      # Cancel
        return
    if answer:
        save()
    window.destroy()

window.protocol("WM_DELETE_WINDOW", quit_program)
```
