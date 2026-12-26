# compare | Comparing | Vergleichen
[en]
A comparison gives `True` or `False`: `==` equal, `!=` not equal, `<`, `>`, `<=`, `>=`.
[de]
Ein Vergleich ergibt `True` oder `False`: `==` gleich, `!=` ungleich, `<`, `>`, `<=`, `>=`.
```py predict
age = 12
print(age == 12, age > 12, age >= 12)
```
[en]
Do not mix them up: `=` stores a value, `==` asks a question.
[de]
Nicht verwechseln: `=` speichert einen Wert, `==` stellt eine Frage.
---
[en]
Ranges read like in maths. Both sides must be true.
[de]
Bereiche liest man wie in der Mathematik. Beide Seiten müssen stimmen.
```py predict
bmi = 22.9
print(18.5 <= bmi < 25)
```

# if | if and else | if und else
[en]
`if` runs the indented lines only when the condition is true. `else` is for all other cases. Mind the colon and the **four spaces**.
[de]
`if` führt die eingerückten Zeilen nur aus, wenn die Bedingung wahr ist. `else` gilt für alle anderen Fälle. Achte auf den Doppelpunkt und die **vier Leerzeichen**.
```py predict
age = 15
if age >= 18:
    print("adult")
else:
    print("minor")
```
---
[en]
Indentation is not decoration. It says which lines belong to the `if`.
[de]
Die Einrückung ist keine Verzierung. Sie sagt, welche Zeilen zum `if` gehören.
```py predict
rain = False
if rain:
    print("umbrella")
    print("boots")
print("go")
```
[en]
A block cannot be empty. If you want to fill it later, write `pass`: it does nothing.
[de]
Ein Block darf nicht leer sein. Willst du ihn später füllen, schreib `pass`: Das tut nichts.

# elif | Several cases: elif | Mehrere Fälle: elif
[en]
`elif` means "otherwise, if". Python goes through the chain and takes **the first** branch that is true. The rest is skipped.
[de]
`elif` heißt "sonst, wenn". Python geht die Kette durch und nimmt **den ersten** wahren Zweig. Der Rest wird übersprungen.
```py predict
points = 95
if points >= 50:
    print("passed")
elif points >= 90:
    print("excellent")
else:
    print("failed")
```
[en]
95 is also above 90, but the first branch was already taken. The order of the cases matters!
[de]
95 ist auch größer als 90, aber der erste Zweig war schon dran. Die Reihenfolge der Fälle zählt!
---
[en]
Several separate `if`s are different: each one is checked on its own.
[de]
Mehrere einzelne `if`s sind etwas anderes: Jedes wird für sich geprüft.
```py predict
points = 95
if points >= 50:
    print("passed", end=" ")
if points >= 90:
    print("excellent")
```

# logic | and, or, not | and, or, not
[en]
- `and`: both sides must be true
- `or`: at least one side must be true
- `not`: turns the value around
[de]
- `and`: beide Seiten müssen wahr sein
- `or`: mindestens eine Seite muss wahr sein
- `not`: dreht den Wert um
```py predict
warm = True
rain = False
print(warm and rain, warm or rain, not rain)
```
---
[en]
Python stops as soon as the answer is known. If the left side of `and` is false, the right side is never looked at. That protects you here:
[de]
Python hört auf, sobald die Antwort feststeht. Ist die linke Seite von `and` falsch, wird die rechte nie angesehen. Das schützt dich hier:
```py predict
people = 0
print(people > 0 and 100 / people > 5)
```
---
[en]
A classic mistake: `if answer == "y" or "yes":` is **always** true, because the text `"yes"` alone counts as true. Write the comparison twice.
[de]
Ein klassischer Fehler: `if answer == "y" or "yes":` ist **immer** wahr, denn der Text `"yes"` allein gilt schon als wahr. Schreib den Vergleich zweimal.
```py run
answer = "no"
if answer == "y" or "yes":
    print("wrong question")
if answer == "y" or answer == "yes":
    print("right question")
```

# truth | What counts as true | Was als wahr gilt
[en]
`if` accepts every value. `0`, `0.0` and the empty text `""` count as `False`. Everything else counts as `True`.
[de]
`if` nimmt jeden Wert an. `0`, `0.0` und der leere Text `""` gelten als `False`. Alles andere gilt als `True`.
```py predict
name = ""
if name:
    print("Hello", name)
else:
    print("no name")
```
---
[en]
A trap: this text is not empty.
[de]
Eine Falle: Dieser Text ist nicht leer.
```py predict
print(bool("False"))
```

# short | Short forms and match | Kurzformen und match
[en]
To choose between two **values**, one line is enough: `value_if_true if condition else value_if_false`.
[de]
Um zwischen zwei **Werten** zu wählen, reicht eine Zeile: `wert_wenn_wahr if bedingung else wert_wenn_falsch`.
```py predict
age = 20
print("adult" if age >= 18 else "child")
```
---
[en]
`match` compares one value with fixed cases. `case _` catches everything else. Good for the operator of a calculator:
[de]
`match` vergleicht einen Wert mit festen Fällen. `case _` fängt alles andere auf. Gut für das Rechenzeichen eines Taschenrechners:
```py run
operator = "*"
match operator:
    case "+":
        print("plus")
    case "*" | "x":
        print("times")
    case _:
        print("unknown")
```

# debug | Finding mistakes, part 1 | Fehler finden, Teil 1
[en]
An error message is help, not a punishment. Read it from the bottom:

- the last line: the kind of error and the reason
- above it: the line of code
- `line 2` tells you where to look
[de]
Eine Fehlermeldung ist Hilfe, keine Strafe. Lies sie von unten:

- die letzte Zeile: die Art des Fehlers und der Grund
- darüber: die Codezeile
- `line 2` sagt dir, wo du suchen musst
```py error
people = 0
print(100 / people)
```
---
[en]
If the result is wrong but there is no error, look inside with **print debugging**: show the variables at the important places.
[de]
Ist das Ergebnis falsch, aber es gibt keinen Fehler, schau mit **print-Debugging** hinein: Zeig die Variablen an den wichtigen Stellen.
```py run
points = 40
bonus = 15
print(f"DEBUG {points=} {bonus=}")
if points + bonus > 50:
    print("passed")
```
---
[en]
The function `breakpoint()` pauses a program in the terminal. Then you can look around:

- type a variable name to see its value
- `n` runs the next line
- `c` continues, `q` quits
[de]
Die Funktion `breakpoint()` hält ein Programm im Terminal an. Dann kannst du dich umsehen:

- tippe einen Variablennamen, um den Wert zu sehen
- `n` führt die nächste Zeile aus
- `c` läuft weiter, `q` beendet
```py show
points = 40
breakpoint()
points = points + 15
```
