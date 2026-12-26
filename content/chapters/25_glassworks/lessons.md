# window | The first window | Das erste Fenster
[en]
Until now your programs lived in the console. `tkinter` opens real windows, and it is part of Python: nothing has to be installed. (Only on Linux you may need the package `python3-tk`.)
[de]
Bisher lebten deine Programme in der Konsole. `tkinter` öffnet echte Fenster und gehört zu Python: Du musst nichts installieren. (Nur unter Linux brauchst du vielleicht das Paket `python3-tk`.)
```py show
import tkinter as tk

window = tk.Tk()
window.title("Hello")
window.geometry("300x120")

label = tk.Label(window, text="My first window")
label.pack()

window.mainloop()
```
[en]
`Tk()` is the window itself. `Label` is a piece of text **inside** it, that is why it gets `window` first. `pack()` puts it there. In the projects of this building, F5 opens the real window.
[de]
`Tk()` ist das Fenster selbst. `Label` ist ein Stück Text **darin**, deshalb bekommt es als Erstes `window`. `pack()` setzt es hinein. In den Projekten dieses Gebäudes öffnet F5 das echte Fenster.
---
[en]
The last line is the important one. A console program runs from top to bottom and ends. A window has to stay and **wait**: for a click, for a key, for the X in the corner. That is what `mainloop()` does. The lines after it only run when the window is closed.

Everything on the window is an object with properties. You can read them and change them at any time:
[de]
Die letzte Zeile ist die wichtige. Ein Konsolenprogramm läuft von oben nach unten und ist fertig. Ein Fenster muss bleiben und **warten**: auf einen Klick, auf eine Taste, auf das X in der Ecke. Genau das macht `mainloop()`. Die Zeilen danach laufen erst, wenn das Fenster zu ist.

Alles auf dem Fenster ist ein Objekt mit Eigenschaften. Du kannst sie jederzeit lesen und ändern:
```py run
import tkinter as tk

window = tk.Tk()
label = tk.Label(window, text="Hello")
print(label["text"])
label["text"] = "Goodbye"
print(label["text"])
```

# button | Buttons | Knöpfe
[en]
Things on a window are called **widgets**. A `Button` gets a function in `command`. It is **not** called now, but later, when somebody clicks. Such a function is called a **callback**.
[de]
Die Dinge auf einem Fenster heißen **Widgets**. Ein `Button` bekommt in `command` eine Funktion. Sie wird **nicht** jetzt aufgerufen, sondern später, wenn jemand klickt. So eine Funktion heißt **Callback**.
```py run
import tkinter as tk

window = tk.Tk()
label = tk.Label(window, text="0")

def count():
    label["text"] = int(label["text"]) + 1

button = tk.Button(window, text="+1", command=count)
button.invoke()
button.invoke()
print(label["text"])
```
[en]
`invoke()` presses the button from the program. That is handy for trying things out and for tests.
[de]
`invoke()` drückt den Knopf vom Programm aus. Das ist praktisch zum Ausprobieren und für Tests.
---
[en]
`command=count` has **no brackets**: you hand over the function itself. With `count()` it would run at once, and the button would get the result, `None`.

If the function needs a value, a `lambda` helps.
[de]
`command=count` hat **keine Klammern**: Du übergibst die Funktion selbst. Mit `count()` würde sie sofort laufen, und der Knopf bekäme das Ergebnis, `None`.

Braucht die Funktion einen Wert, hilft ein `lambda`.
```py run
import tkinter as tk

window = tk.Tk()
display = tk.Label(window, text="")

def add(digit):
    display["text"] += digit

seven = tk.Button(window, text="7", command=lambda: add("7"))
two = tk.Button(window, text="2", command=lambda: add("2"))
seven.invoke()
two.invoke()
print(display["text"])
```

# entry | Typing something in | Etwas eintippen
[en]
An `Entry` is a line to type in. `get()` reads it. Like `input()`, it **always** gives you text, so numbers have to be converted.
[de]
Ein `Entry` ist eine Zeile zum Eintippen. `get()` liest sie. Wie bei `input()` bekommst du **immer** Text, Zahlen musst du also umwandeln.
```py run
import tkinter as tk

window = tk.Tk()
entry = tk.Entry(window)
entry.insert(0, "21")
print(repr(entry.get()))
print(int(entry.get()) * 2)
entry.delete(0, "end")
print(repr(entry.get()))
```
---
[en]
People type anything into a field, or nothing at all. In a window, an error would only appear in the console, where nobody looks: for the user the button simply "does nothing". So catch the error and say it **in the window**.
[de]
Die Leute tippen alles Mögliche in ein Feld, oder gar nichts. In einem Fenster würde der Fehler nur in der Konsole stehen, wo niemand hinschaut: Für die Person davor macht der Knopf einfach „nichts“. Fang den Fehler also ab und sag es **im Fenster**.
```py run
import tkinter as tk

window = tk.Tk()
entry, answer = tk.Entry(window), tk.Label(window)

def double():
    try:
        answer["text"] = f"= {float(entry.get()) * 2}"
    except ValueError:
        answer["text"] = "Please type a number"

button = tk.Button(window, text="Double", command=double)
button.invoke()
print(answer["text"])
entry.insert(0, "2.5")
button.invoke()
print(answer["text"])
```

# grid | Layout with a grid | Anordnen im Raster
[en]
`pack()` puts everything below each other. For real forms there is `grid()`: rows and columns, counted from 0, as in a table.
[de]
`pack()` setzt alles untereinander. Für richtige Formulare gibt es `grid()`: Zeilen (`row`) und Spalten (`column`), ab 0 gezählt, wie in einer Tabelle.
```py show
tk.Label(window, text="Name").grid(row=0, column=0)
tk.Entry(window).grid(row=0, column=1)
tk.Label(window, text="Age").grid(row=1, column=0)
tk.Entry(window).grid(row=1, column=1)
tk.Button(window, text="Save").grid(row=2, column=0, columnspan=2)
```
[en]
`columnspan=2` lets a widget cover two columns. `sticky="ew"` pulls it wide, from east to west. `padx` and `pady` leave some air around it.

Never mix `pack` and `grid` in the same window: tkinter answers with an error.
[de]
Mit `columnspan=2` geht ein Widget über zwei Spalten. `sticky="ew"` zieht es in die Breite, von Osten nach Westen. `padx` und `pady` lassen etwas Luft darum herum.

Misch nie `pack` und `grid` im selben Fenster: tkinter antwortet mit einem Fehler.
---
[en]
Many similar buttons are a job for a loop. Careful with the `lambda`: it only looks at `digit` when somebody clicks, and by then the loop is over. `digit=digit` keeps the value of now.
[de]
Viele ähnliche Knöpfe sind eine Aufgabe für eine Schleife. Vorsicht mit dem `lambda`: Es schaut erst beim Klick nach `digit`, und dann ist die Schleife längst vorbei. `digit=digit` hält den Wert von jetzt fest.
```py predict
wrong = [lambda: digit for digit in "123"]
right = [lambda digit=digit: digit for digit in "123"]
print([f() for f in wrong])
print([f() for f in right])
```

# events | Events: keys, mouse and time | Ereignisse: Tasten, Maus und Zeit
[en]
A click on a button is only one kind of **event**. With `bind` a window listens to any key and to the mouse. The function gets an object that describes what happened.
[de]
Ein Klick auf einen Knopf ist nur eine Art von **Ereignis** (*event*). Mit `bind` lauscht ein Fenster auf jede Taste und auf die Maus. Die Funktion bekommt ein Objekt, das beschreibt, was passiert ist.
```py show
def pressed(event):
    print(event.keysym)

def clicked(event):
    print(event.x, event.y)

window.bind("<Key>", pressed)
window.bind("<Return>", lambda event: save())
canvas.bind("<Button-1>", clicked)
```
[en]
`keysym` is the name of the key: `a`, `Left`, `Return`, `space`. A `Canvas` is an area to draw on, with `create_line`, `create_oval` and `create_rectangle`.
[de]
`keysym` ist der Name der Taste: `a`, `Left`, `Return`, `space`. Eine `Canvas` ist eine Fläche zum Zeichnen, mit `create_line`, `create_oval` und `create_rectangle`.
---
[en]
Never use `time.sleep` or an endless loop in a window program. As long as your function runs, `mainloop` cannot react, and the window freezes: "not responding". Ask the window instead to call you **later**, with `after`. The time is given in milliseconds.
[de]
Benutze in einem Fensterprogramm nie `time.sleep` oder eine Endlosschleife. Solange deine Funktion läuft, kann `mainloop` nicht reagieren, und das Fenster friert ein: „Keine Rückmeldung“. Bitte das Fenster stattdessen mit `after`, dich **später** anzurufen. Die Zeit steht in Millisekunden.
```py show
def tick():
    seconds = int(label["text"]) - 1
    label["text"] = seconds
    if seconds > 0:
        window.after(1000, tick)

label = tk.Label(window, text="10")
label.pack()
window.after(1000, tick)
```

# files | Menus, messages and saving | Menüs, Meldungen und Speichern
[en]
For questions and messages tkinter has finished windows: `messagebox` and `filedialog`.
[de]
Für Fragen und Meldungen hat tkinter fertige Fenster: `messagebox` und `filedialog`.
```py show
from tkinter import filedialog, messagebox

messagebox.showinfo("Notes", "Saved!")
if messagebox.askyesno("Notes", "Really delete everything?"):
    text.delete("1.0", "end")

path = filedialog.asksaveasfilename(defaultextension=".txt")
if path:
    with open(path, "w", encoding="utf-8") as file:
        file.write(text.get("1.0", "end-1c"))
```
[en]
Whoever clicks "Cancel" gives you an empty text. So ask `if path:` first.

`Text` is a field with many lines. Its places are called `"line.column"`: lines count from 1, columns from 0. `"end-1c"` leaves out the line break that `Text` always adds.
[de]
Wer auf „Abbrechen“ klickt, gibt dir einen leeren Text zurück. Frag also zuerst `if path:`.

`Text` ist ein Feld mit vielen Zeilen. Seine Stellen heißen `"zeile.spalte"`: Zeilen zählen ab 1, Spalten ab 0. `"end-1c"` lässt den Zeilenumbruch weg, den `Text` immer anhängt.
---
[en]
A menu consists of menus: one for the bar and one for each word in it.

Good window programs keep two things apart: **what the program knows** and **what is shown**. Put the calculation into functions without any tkinter. You can test those, and use them again for a website.
[de]
Ein Menü besteht aus Menüs: eins für die Leiste und eins für jedes Wort darin.

Gute Fensterprogramme halten zwei Dinge auseinander: **was das Programm weiß** und **was man sieht**. Schreib das Rechnen in Funktionen ganz ohne tkinter. Die kannst du testen und später für eine Website wiederverwenden.
```py show
def total(prices):          # knows nothing about windows: easy to test
    return round(sum(prices), 2)

bar = tk.Menu(window)
file_menu = tk.Menu(bar, tearoff=False)
file_menu.add_command(label="Open", command=open_file)
file_menu.add_command(label="Quit", command=window.destroy)
bar.add_cascade(label="File", menu=file_menu)
window["menu"] = bar
```
