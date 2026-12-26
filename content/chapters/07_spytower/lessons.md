# arguments | Position, name, default | Position, Name, Standardwert
[en]
The **parameter** is the name in the definition, the **argument** is the value in the call. Normally the order decides:
[de]
Der **Parameter** ist der Name in der Definition, das **Argument** der Wert beim Aufruf. Normalerweise entscheidet die Reihenfolge:
```py predict
def minus(a, b):
    return a - b

print(minus(10, 3), minus(b=10, a=3))
```
[en]
With names, the order does not matter. That also makes calls easier to read.
[de]
Mit Namen ist die Reihenfolge egal. Das macht Aufrufe auch leichter lesbar.
---
[en]
A **default value** makes an argument optional. Parameters with a default stand at the end.
[de]
Ein **Standardwert** macht ein Argument freiwillig. Parameter mit Standardwert stehen am Ende.
```py predict
def sign(text, mark="!"):
    return text + mark

print(sign("Hi"), sign("Hi", "?"))
```

# return | return in depth | return im Detail
[en]
`return` also **ends** the function. That is handy for special cases at the start:
[de]
`return` **beendet** die Funktion auch. Das ist praktisch für Sonderfälle am Anfang:
```py predict
def average(numbers):
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)

print(average([]), average([2, 4]))
```
---
[en]
Returning is not printing. This function shows something, but hands nothing back. The value "nothing" is called `None`.
[de]
Zurückgeben ist nicht ausgeben. Diese Funktion zeigt etwas, gibt aber nichts zurück. Der Wert "nichts" heißt `None`.
```py predict
def shout(text):
    print(text.upper(), end=" ")

result = shout("hey")
print(result)
```
[en]
Rule: functions that calculate should `return`. Then the caller decides whether to print, store or test the result.
[de]
Regel: Funktionen, die etwas berechnen, geben es mit `return` zurück. Dann entscheidet der Aufrufer, ob das Ergebnis ausgegeben, gespeichert oder geprüft wird.
---
[en]
To check for `None`, use `is`. `==` compares **values**, `is` asks whether both names mean **the same object**.
[de]
Ob etwas `None` ist, prüfst du mit `is`. `==` vergleicht **Werte**, `is` fragt, ob beide Namen **dasselbe Objekt** meinen.
```py predict
a = [1, 2]
b = [1, 2]
print(a == b, a is b, a is not None)
```

# several | Several values at once | Mehrere Werte auf einmal
[en]
A function can return several values, separated by commas. The call **unpacks** them into several names.
[de]
Eine Funktion kann mehrere Werte zurückgeben, getrennt durch Kommas. Der Aufruf **entpackt** sie in mehrere Namen.
```py predict
def bounds(numbers):
    return min(numbers), max(numbers)

low, high = bounds([4, 9, 2])
print(high - low)
```
---
[en]
Unpacking also swaps two variables without a helper:
[de]
Entpacken tauscht auch zwei Variablen ohne Hilfsvariable:
```py predict
a, b = 1, 2
a, b = b, a
print(a, b)
```

# hints | Type hints | Typhinweise
[en]
**Type hints** say which types a function expects and returns. Python does not check them while running, but editors and people read them.
[de]
**Typhinweise** sagen, welche Typen eine Funktion erwartet und zurückgibt. Python prüft sie beim Laufen nicht, aber Editoren und Menschen lesen sie.
```py run
def repeat(text: str, times: int = 2) -> str:
    """Return the text several times in a row."""
    return text * times

print(repeat("ha"))
print(repeat("ho", 3))
```

# letters | Letters are numbers | Buchstaben sind Zahlen
[en]
Inside the computer every character has a number (its **Unicode** number). `ord()` tells you the number, `chr()` goes back.
[de]
Im Computer hat jedes Zeichen eine Nummer (seine **Unicode**-Nummer). `ord()` verrät die Nummer, `chr()` geht zurück.
```py predict
print(ord("a"), ord("c"), chr(98))
```
---
[en]
So you can calculate with letters. The place in the alphabet, from 0 to 25:
[de]
So kannst du mit Buchstaben rechnen. Der Platz im Alphabet, von 0 bis 25:
```py run
letter = "y"
place = ord(letter) - ord("a")
print(place)
print((place + 3) % 26)
print(chr((place + 3) % 26 + ord("a")))
```
[en]
`% 26` makes the alphabet a ring: after z comes a again. You need exactly this for the project.
[de]
`% 26` macht das Alphabet zum Ring: Nach z kommt wieder a. Genau das brauchst du für das Projekt.

# methods | More text methods | Mehr Textmethoden
[en]
- `isalpha()`, `isdigit()`: only letters? only digits?
- `isupper()`, `islower()`: capital or small letters?
- `startswith(x)`, `endswith(x)`
- `find(x)`: the first position, or -1
- `count(x)`: how often
[de]
- `isalpha()`, `isdigit()`: nur Buchstaben? nur Ziffern?
- `isupper()`, `islower()`: Groß- oder Kleinbuchstaben?
- `startswith(x)`, `endswith(x)`
- `find(x)`: die erste Position oder -1
- `count(x)`: wie oft
```py predict
text = "agent 007"
print(text.find("0"), text.count("0"), text[-3:].isdigit())
```
