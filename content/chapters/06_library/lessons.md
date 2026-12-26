# define | Your own functions | Eigene Funktionen
[en]
A **function** is a block of code with a name. `def` defines it, the brackets **call** it. Defining alone runs nothing.
[de]
Eine **Funktion** ist ein Codeblock mit einem Namen. `def` legt sie an, die Klammern **rufen sie auf**. Das Anlegen allein führt nichts aus.
```py predict
def greet():
    print("Hi", end=" ")

print("Start", end=" ")
greet()
greet()
```
---
[en]
Why functions?

- You write something once and use it often.
- A mistake has to be fixed in only one place.
- The name explains a step: `draw_gallows()` says more than eight lines of `print`.
[de]
Wozu Funktionen?

- Du schreibst etwas einmal und benutzt es oft.
- Einen Fehler musst du nur an einer Stelle beheben.
- Der Name erklärt einen Schritt: `draw_gallows()` sagt mehr als acht Zeilen `print`.

# values | Values in, value out | Werte hinein, Wert heraus
[en]
A **parameter** is a variable that gets its value from the call.
[de]
Ein **Parameter** ist eine Variable, die ihren Wert beim Aufruf bekommt.
```py predict
def cheer(name):
    print(f"Go {name}!", end=" ")

cheer("Ann")
cheer("Ben")
```
---
[en]
`return` hands a value back to the place of the call. There you can store it or go on calculating.
[de]
`return` gibt einen Wert an die Stelle des Aufrufs zurück. Dort kannst du ihn speichern oder weiterrechnen.
```py predict
def double(number):
    return number * 2

result = double(4) + 1
print(result)
```
[en]
This is enough for Hangman. The next chapter goes deeper.
[de]
Das reicht für Hangman. Das nächste Kapitel geht tiefer.

# plan | Breaking a problem down | Ein Problem zerlegen
[en]
Big problems become easy when you cut them into steps. Hangman, in words:

- choose a word
- show the letters that were found
- ask for a letter
- wrong letter: lose a life
- repeat until the word is found or no life is left
[de]
Große Probleme werden leicht, wenn du sie in Schritte zerlegst. Hangman in Worten:

- wähle ein Wort
- zeige die gefundenen Buchstaben
- frage nach einem Buchstaben
- falscher Buchstabe: ein Leben weniger
- wiederhole das, bis das Wort gefunden ist oder kein Leben mehr übrig ist
---
[en]
A **flowchart** shows these steps as boxes and arrows. A box with corners at the sides is a question with a yes-arrow and a no-arrow. An arrow back up is a loop.

Questions become `if` or `while`, boxes become lines or functions. Try it in the **Flowchart Builder** before you write the project!
[de]
Ein **Ablaufplan** zeigt diese Schritte als Kästen und Pfeile. Ein Kasten mit Spitzen an den Seiten ist eine Frage mit einem Ja-Pfeil und einem Nein-Pfeil. Ein Pfeil zurück nach oben ist eine Schleife.

Aus Fragen wird `if` oder `while`, aus Kästen werden Zeilen oder Funktionen. Probier es im **Ablaufplan-Bauer** aus, bevor du das Projekt schreibst!
---
[en]
Each step can become a small function. This one shows the hidden word:
[de]
Jeder Schritt kann eine kleine Funktion werden. Diese zeigt das versteckte Wort:
```py predict
def hidden(word, guessed):
    text = ""
    for letter in word:
        text += letter if letter in guessed else "_"
    return text

print(hidden("banana", ["a", "n"]))
```

# main | Program or toolbox? | Programm oder Werkzeugkiste?
[en]
Your own files are modules too: another file can `import` them. But importing **runs** the file, and then a game would start at once.

The solution: code under this `if` only runs when you start the file itself.
[de]
Auch deine eigenen Dateien sind Module: Eine andere Datei kann sie mit `import` holen. Aber beim Importieren **läuft** die Datei, und dann würde ein Spiel sofort starten.

Die Lösung: Code unter diesem `if` läuft nur, wenn du die Datei selbst startest.
```py run
def double(number):
    return number * 2

def main():
    print(double(21))

if __name__ == "__main__":
    main()
```
[en]
From now on, the game tests your functions one by one, so your projects need this `if`.
[de]
Ab jetzt prüft das Spiel deine Funktionen einzeln, deshalb brauchen deine Projekte dieses `if`.

# readable | Readable code | Lesbarer Code
[en]
You read code far more often than you write it. These two do the same:
[de]
Du liest Code viel öfter, als du ihn schreibst. Diese beiden tun dasselbe:
```py run
def f(a):
    return a * 9 / 5 + 32

def to_fahrenheit(celsius):
    """Convert a temperature from Celsius to Fahrenheit."""
    return celsius * 9 / 5 + 32

print(f(20), to_fahrenheit(20))
```
[en]
The text in triple quotes is a **docstring**. `help(to_fahrenheit)` shows it.
[de]
Der Text in dreifachen Anführungszeichen ist ein **Docstring**. `help(to_fahrenheit)` zeigt ihn an.
---
[en]
The most important style rules of Python (they are called **PEP 8**):

- names of variables and functions: `small_letters_with_underscores`
- constants, which never change: `CAPITAL_LETTERS`
- spaces around operators and after commas: `x = a + b`
- two empty lines between functions
- a comment says **why**, not what: the code already shows what
[de]
Die wichtigsten Stilregeln von Python (sie heißen **PEP 8**):

- Namen von Variablen und Funktionen: `kleine_buchstaben_mit_unterstrich`
- Konstanten, die sich nie ändern: `GROSSBUCHSTABEN`
- Leerzeichen um Operatoren und nach Kommas: `x = a + b`
- zwei leere Zeilen zwischen Funktionen
- ein Kommentar sagt **warum**, nicht was: Was passiert, zeigt der Code

# debug2 | Finding mistakes, part 2 | Fehler finden, Teil 2
[en]
With functions, a traceback has several steps. The last one is where it crashed, the ones above show **who called**. The mistake is often in the caller.
[de]
Mit Funktionen hat ein Traceback mehrere Stufen. Bei der letzten ist es abgestürzt, die darüber zeigen, **wer aufgerufen hat**. Der Fehler steckt oft beim Aufrufer.
```py error
def average(numbers):
    return sum(numbers) / len(numbers)

def report(name, numbers):
    print(name, average(numbers))

report("Ann", [4, 6])
report("Ben", [])
```
---
[en]
In the debugger after `breakpoint()`:

- `n` (next) runs a line, **over** function calls
- `s` (step) goes **into** the called function
- `r` (return) runs until the function ends
- `w` (where) shows who called

Many editors have buttons for the same steps.
[de]
Im Debugger nach `breakpoint()`:

- `n` (next) führt eine Zeile aus und geht **über** Funktionsaufrufe hinweg
- `s` (step) geht **in** die aufgerufene Funktion hinein
- `r` (return) läuft bis zum Ende der Funktion
- `w` (where) zeigt, wer aufgerufen hat

Viele Editoren haben Knöpfe für dieselben Schritte.
