# first | Your first program | Dein erstes Programm
[en]
A **program** is a list of instructions. Python runs them one after another, from top to bottom.

`print()` shows something on the screen. What you want to show goes between the brackets.
[de]
Ein **Programm** ist eine Liste von Anweisungen. Python führt sie nacheinander aus, von oben nach unten.

`print()` zeigt etwas auf dem Bildschirm. Was du zeigen willst, steht zwischen den Klammern.
```py run
print("Hello!")
print("I am a program.")
```
[en]
The order matters: the first line runs first.
[de]
Die Reihenfolge zählt: Die erste Zeile läuft zuerst.
---
[en]
From now on you often guess first. A wrong guess is fine: comparing it with the result is how you learn.
[de]
Ab jetzt rätst du oft zuerst. Falsch raten ist in Ordnung: Der Vergleich mit dem Ergebnis bringt dich weiter.
```py predict
print("Python")
```
[en]
The quotes are not printed. They only tell Python where the text starts and ends.
[de]
Die Anführungszeichen werden nicht ausgegeben. Sie zeigen Python nur, wo der Text beginnt und endet.
---
[en]
Everything after `#` is a **comment**. Python ignores it. Comments are notes for people.
[de]
Alles nach `#` ist ein **Kommentar**. Python beachtet ihn nicht. Kommentare sind Notizen für Menschen.
```py predict
# print("one")
print("two")  # a note at the end of a line
```

# print | More about print | Mehr über print
[en]
`print()` can take several values, separated by commas. It puts a space between them.
[de]
`print()` nimmt auch mehrere Werte, getrennt durch Kommas. Dazwischen setzt es ein Leerzeichen.
```py predict
print("I", "have", 3, "cats")
```
---
[en]
Two extras have a name. `sep` is what goes **between** the values, and `end` is what comes **after** the last one. Normally `end` is a new line.
[de]
Zwei Extras haben einen Namen. `sep` steht **zwischen** den Werten, `end` kommt **nach** dem letzten. Normalerweise ist `end` eine neue Zeile.
```py run
print("2026", "12", "24", sep="-")
print("Loading", end="...")
print("done")
```

# types | Every value has a type | Jeder Wert hat einen Typ
[en]
Python knows different kinds of values. The kind is called the **type**, and it decides what you can do with the value.

- `int`: whole numbers, such as `42` or `-7`
- `float`: numbers with a decimal point, such as `3.14`
- `str`: text in quotes (short for string)
- `bool`: a truth value, `True` or `False`
[de]
Python kennt verschiedene Arten von Werten. Die Art heißt **Typ**, und sie bestimmt, was du mit dem Wert tun kannst.

- `int`: ganze Zahlen wie `42` oder `-7`
- `float`: Kommazahlen, mit Punkt geschrieben, wie `3.14`
- `str`: Text in Anführungszeichen (kurz für String)
- `bool`: ein Wahrheitswert, `True` oder `False`
```py run
print(type(42))
print(type(3.14))
print(type("hello"))
print(type(True))
```
---
[en]
Look closely: is this a number or a text?
[de]
Sieh genau hin: Ist das eine Zahl oder ein Text?
```py predict
print(type("42"))
```
[en]
The quotes decide. `"42"` is a text that only looks like a number.
[de]
Die Anführungszeichen entscheiden. `"42"` ist ein Text, der nur wie eine Zahl aussieht.
---
[en]
The type decides what `+` does.
[de]
Der Typ entscheidet, was `+` macht.
```py predict
print(4 + 2)
print("4" + "2")
```
[en]
Numbers are added, texts are joined. A number plus a text does not work at all:
[de]
Zahlen werden addiert, Texte aneinandergehängt. Zahl plus Text geht gar nicht:
```py error
print("4" + 2)
```

# text | Working with text | Mit Text arbeiten
[en]
You can use double or single quotes. That helps when the text itself contains one of them.
[de]
Du kannst doppelte oder einfache Anführungszeichen nehmen. Das hilft, wenn eines davon im Text vorkommt.
```py run
print("It's me")
print('She said "hi"')
```
---
[en]
The backslash starts a special character. `\n` is a **new line**, and `\\` is one real backslash.
[de]
Der Backslash leitet ein Sonderzeichen ein. `\n` ist eine **neue Zeile**, `\\` ist ein echter Backslash.
```py run
print("one\ntwo")
print("C:\\games")
```
---
[en]
`*` repeats a text, and `len()` counts its characters. Spaces count too.
[de]
`*` wiederholt einen Text, und `len()` zählt seine Zeichen. Leerzeichen zählen mit.
```py predict
print("ab" * 3)
print(len("hi you"))
```

# variables | Variables | Variablen
[en]
A **variable** is a name for a value. `=` means: take the value on the right and give it the name on the left.
[de]
Eine **Variable** ist ein Name für einen Wert. `=` bedeutet: Nimm den Wert rechts und gib ihm den Namen links.
```py predict
points = 10
points = points + 5
print(points)
```
[en]
The right side is worked out first. Then the name gets the new value, and the old one is forgotten.
[de]
Zuerst wird die rechte Seite ausgerechnet. Dann bekommt der Name den neuen Wert, der alte ist vergessen.
---
[en]
Rules for names:

- letters, digits and `_`, but no digit at the start and no spaces
- `Name` and `name` are two different names
- good names say what is inside: `age` is better than `x`
[de]
Regeln für Namen:

- Buchstaben, Ziffern und `_`, aber keine Ziffer am Anfang und keine Leerzeichen
- `Name` und `name` sind zwei verschiedene Namen
- gute Namen sagen, was drin ist: `alter` ist besser als `x`
```py run
first_name = "Mia"
age2 = 12
print(first_name, age2)
```
---
[en]
Do not use names that Python itself needs, such as `print`, `input` or `list`. This program breaks its own `print`:
[de]
Nimm keine Namen, die Python selbst braucht, wie `print`, `input` oder `list`. Dieses Programm zerstört sein eigenes `print`:
```py error
print = "oops"
print("hello")
```
---
[en]
An **f-string** puts variables into a text. Write `f` before the quotes and the name in curly brackets.
[de]
Ein **f-String** setzt Variablen in einen Text ein. Schreib `f` vor die Anführungszeichen und den Namen in geschweifte Klammern.
```py predict
name = "Mia"
age = 12
print(f"{name} is {age}, next year {age + 1}")
```

# input | Asking the user | Den Benutzer fragen
[en]
`input()` shows a question and waits for an answer. Here, the lesson types "Leo" for you.
[de]
`input()` zeigt eine Frage und wartet auf eine Antwort. Hier tippt die Lektion für dich "Leo" ein.
```py run input=Leo
name = input("Your name? ")
print(f"Hello {name}!")
```
---
[en]
Be careful: `input()` **always** gives you a text, even if somebody types a number.
[de]
Vorsicht: `input()` liefert **immer** einen Text, auch wenn jemand eine Zahl tippt.
```py predict input=5
number = input()
print(number * 3)
```
---
[en]
Convert the text when you want to calculate: `int()` for whole numbers, `float()` for decimals. `str()` turns a number into text.
[de]
Wandle den Text um, wenn du rechnen willst: `int()` für ganze Zahlen, `float()` für Kommazahlen. `str()` macht aus einer Zahl Text.
```py run input=5
number = int(input("A number? "))
print(number * 3)
```
---
[en]
What if the text is not a number? Then the program stops with an **error message**. Read it from the bottom: the last line names the problem, the line above shows where it happened.
[de]
Und wenn der Text keine Zahl ist? Dann hält das Programm mit einer **Fehlermeldung** an. Lies sie von unten: Die letzte Zeile nennt das Problem, darüber steht, wo es passiert ist.
```py error
number = int("hello")
print(number)
```

# outside | Python outside the game | Python außerhalb des Spiels
[en]
Python is a normal program on your computer. Open a terminal and type `python`. You see `>>>`, the **prompt**. There you can try single lines; the result appears at once.
[de]
Python ist ein normales Programm auf deinem Computer. Öffne ein Terminal und tippe `python`. Du siehst `>>>`, den **Prompt**. Dort probierst du einzelne Zeilen aus, das Ergebnis kommt sofort.
```py show
>>> 3 + 4
7
>>> "ha" * 3
'hahaha'
>>> exit()
```
---
[en]
Longer programs go into a file that ends in `.py`. Run it from the folder where it is:
[de]
Längere Programme kommen in eine Datei mit der Endung `.py`. Starte sie aus dem Ordner, in dem sie liegt:
```py show
python card.py
```
[en]
In the game's project screen, **F3** opens the folder with your files. You can edit them with any editor; the game notices when you save.
[de]
Auf dem Projekt-Bildschirm öffnet **F3** den Ordner mit deinen Dateien. Du kannst sie mit jedem Editor bearbeiten; das Spiel merkt, wenn du speicherst.
