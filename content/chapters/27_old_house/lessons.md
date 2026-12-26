# read | Finding your way in strange code | Sich in fremdem Code zurechtfinden
[en]
Most programmers read far more code than they write. And most of it was written by somebody else, or by themselves two years ago, which is the same thing.

Nobody reads a program from the first to the last line, like a novel. You look at it like a new town: first the map, then one street.

1. **What does it do?** Read the README, look at the tests, start it.
2. **Where does it begin?** Look for `if __name__ == "__main__":`.
3. **What are the big parts?** Read only the names of files, classes and functions.
4. **Follow one thread.** Take one input and see where it goes. Leave everything else alone.
[de]
Die meisten Leute, die programmieren, lesen viel mehr Code, als sie schreiben. Und das meiste davon hat jemand anderes geschrieben, oder sie selbst vor zwei Jahren, was dasselbe ist.

Niemand liest ein Programm von der ersten bis zur letzten Zeile, wie einen Roman. Man sieht es sich an wie eine neue Stadt: erst die Karte, dann eine Straße.

1. **Was tut es?** Lies die README, sieh dir die Tests an, starte es.
2. **Wo fängt es an?** Such nach `if __name__ == "__main__":`.
3. **Was sind die großen Teile?** Lies nur die Namen der Dateien, Klassen und Funktionen.
4. **Folge einem Faden.** Nimm eine Eingabe und sieh, wohin sie geht. Lass alles andere in Ruhe.
```py run
import ast

source = '''
def load(path): ...
def clean(rows): ...
class Report:
    def show(self): ...
'''
for node in ast.walk(ast.parse(source)):
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
        print("line", node.lineno, node.name)
```
[en]
The map of a program in seven lines. Every good editor shows it to you as "outline".
[de]
Die Landkarte eines Programms in sieben Zeilen. Jeder gute Editor zeigt sie dir als „Gliederung“.
---
[en]
What does this do? Do not guess from the names, they are bad on purpose. Take small values and follow them with a pencil.
[de]
Was tut das hier? Rate nicht nach den Namen, die sind absichtlich schlecht. Nimm kleine Werte und verfolge sie mit dem Bleistift.
```py predict
def f(l):
    r = []
    for x in l:
        if x not in r:
            r.append(x)
    return r

print(f([3, 1, 3, 2, 1]))
```
[en]
As soon as you have understood it, write it down: a better name, or one sentence as a docstring. Then the next person does not need a pencil, and that person may be you.
[de]
Sobald du es verstanden hast, schreib es auf: ein besserer Name oder ein Satz als Docstring. Dann braucht die nächste Person keinen Bleistift, und das bist vielleicht du.

# names | Good names | Gute Namen
[en]
A name is the shortest explanation there is. It says **what** something is, not what type it has.

- Variables are nouns: `price`, `open_orders`. Lists are plural.
- Functions are verbs: `load_orders`, `send_mail`.
- Yes-or-no values sound like a question: `is_open`, `has_key`.
- The wider the reach, the longer the name. `i` is fine in a loop of two lines.
[de]
Ein Name ist die kürzeste Erklärung, die es gibt. Er sagt, **was** etwas ist, nicht welchen Typ es hat.

- Variablen sind Hauptwörter: `price`, `open_orders`. Listen stehen in der Mehrzahl.
- Funktionen sind Verben: `load_orders`, `send_mail`.
- Ja-oder-nein-Werte klingen wie eine Frage: `is_open`, `has_key`.
- Je größer die Reichweite, desto länger der Name. `i` ist in einer Schleife mit zwei Zeilen in Ordnung.
```py run
def c(d, t):
    return d * 24 * t

print(c(2, 5))

HOURS_PER_DAY = 24

def parking_price(days, price_per_hour):
    return days * HOURS_PER_DAY * price_per_hour

print(parking_price(2, 5))
```
[en]
Both do the same. For the second one you need no explanation.
[de]
Beide tun dasselbe. Beim zweiten brauchst du keine Erklärung.
---
[en]
Numbers in the middle of the code are called **magic numbers**. Nobody knows where the `24` comes from, or whether two equal numbers mean the same. Give them a name at the top of the file, in capital letters.

Comments say **why**, not what. What happens can be read in the code itself.
[de]
Zahlen mitten im Code heißen **magische Zahlen**. Niemand weiß, woher die `24` kommt, oder ob zwei gleiche Zahlen dasselbe bedeuten. Gib ihnen oben in der Datei einen Namen, in Großbuchstaben.

Kommentare sagen **warum**, nicht was. Was passiert, steht schon im Code.
```py show
count = count + 1      # add 1 to count             <- helps nobody

count = count + 1      # the ticket machine itself also needs a number
```

# repeat | Removing repetition | Wiederholungen entfernen
[en]
Copied code is quick today and slow for ever: every mistake has to be found and corrected in every copy. The rule is called **DRY**: *don't repeat yourself*.

Look for lines that are almost the same. What is equal goes into a function. What is different becomes a parameter.
[de]
Kopierter Code ist heute schnell und danach für immer langsam: Jeder Fehler muss in jeder Kopie gefunden und verbessert werden. Die Regel heißt **DRY**: *don't repeat yourself*, wiederhol dich nicht.

Such Zeilen, die fast gleich sind. Was gleich ist, kommt in eine Funktion. Was verschieden ist, wird ein Parameter.
```py run
prices = {"tea": 3, "cake": 4}

def line(name, count):
    return f"{name:<6}{count} x {prices[name]} = {count * prices[name]:>3}"

print(line("tea", 2))
print(line("cake", 10))
```
---
[en]
A long chain of `elif` that always does the same thing with other values is repetition, too. A dictionary turns code into data.
[de]
Auch eine lange Kette aus `elif`, die immer dasselbe mit anderen Werten tut, ist Wiederholung. Ein Dictionary macht aus Code Daten.
```py predict
SOUNDS = {"cat": "meow", "dog": "woof", "cow": "moo"}

def sound(animal):
    return SOUNDS.get(animal, "...")

print(sound("cow"), sound("fish"))
```
[en]
But do not overdo it. Two lines that only look alike by chance should stay apart. A good rule: the **third** time you write it, make a function out of it.
[de]
Aber übertreib es nicht. Zwei Zeilen, die sich nur zufällig ähneln, sollen getrennt bleiben. Eine gute Regel: Beim **dritten** Mal machst du eine Funktion daraus.

# split | Splitting big functions | Große Funktionen teilen
[en]
A function should do **one** thing. If you need the word "and" to describe it, there are two in it: "reads the file **and** works out the average **and** prints it".

Parts that calculate should not print, and parts that print should not calculate. Then every part can be tested and used again.
[de]
Eine Funktion soll **eine** Sache tun. Brauchst du das Wort „und“, um sie zu beschreiben, stecken zwei darin: „liest die Datei **und** rechnet den Durchschnitt aus **und** gibt ihn aus“.

Teile, die rechnen, sollen nichts ausgeben, und Teile, die ausgeben, sollen nicht rechnen. Dann lässt sich jeder Teil testen und wiederverwenden.
```py run
def parse(text):
    return [float(part) for part in text.split(";") if part.strip()]

def average(numbers):
    return sum(numbers) / len(numbers)

def report(text):
    numbers = parse(text)
    return f"{len(numbers)} values, average {average(numbers):.1f}"

print(report("12;15.5; ;9"))
```
[en]
`report` now reads like a table of contents.
[de]
`report` liest sich jetzt wie ein Inhaltsverzeichnis.
---
[en]
Deeply nested `if` blocks are hard to read because you have to keep all conditions in your head. Turn them round: first throw out what does not fit, with an early `return`. Such lines are called **guard clauses**.
[de]
Tief verschachtelte `if`-Blöcke sind schwer zu lesen, weil du alle Bedingungen im Kopf behalten musst. Dreh sie um: Wirf zuerst mit einem frühen `return` hinaus, was nicht passt. Solche Zeilen heißen **Wächterklauseln** (*guard clauses*).
```py run
def nested(age, ticket):
    if ticket:
        if age >= 12:
            return "come in"
        else:
            return "too young"
    else:
        return "no ticket"

def flat(age, ticket):
    if not ticket:
        return "no ticket"
    if age < 12:
        return "too young"
    return "come in"

cases = [(10, True), (15, True), (15, False)]
print([flat(*case) == nested(*case) for case in cases])
```

# safety | Changing without breaking | Ändern, ohne etwas kaputt zu machen
[en]
**Refactoring** means: making the code better without changing what it does. How do you know that nothing has changed? By tests. If there are none, write some **first**.

You do not even have to know what is right. Write down what the program does **now**. Such tests are a photograph of the old program.
[de]
**Refactoring** heißt: den Code besser machen, ohne zu ändern, was er tut. Woher weißt du, dass sich nichts geändert hat? Durch Tests. Gibt es keine, schreib **zuerst** welche.

Du musst nicht einmal wissen, was richtig ist. Schreib auf, was das Programm **jetzt** tut. Solche Tests sind ein Foto des alten Programms.
```py run
def old_price(n):
    if n > 10:
        p = n * 3 * 0.9
    else:
        p = n * 3
    return round(p, 2)

PHOTO = {n: old_price(n) for n in [0, 1, 10, 11, 100]}
print(PHOTO)

def new_price(count):
    discount = 0.9 if count > 10 else 1
    return round(count * 3 * discount, 2)

print(all(new_price(n) == price for n, price in PHOTO.items()))
```
[en]
Notice the values: 10 and 11, just on both sides of the border. That is where mistakes live.
[de]
Achte auf die Werte: 10 und 11, genau an beiden Seiten der Grenze. Dort wohnen die Fehler.
---
[en]
Then work in **small steps**: change one thing, run the tests, commit. If a test turns red, you know that it was the last step, and `git` takes you back.

Never do two things at once: either you tidy up, or you add something new. And if you find a bug while tidying up, write it down and repair it afterwards, in a commit of its own.
[de]
Arbeite dann in **kleinen Schritten**: eine Sache ändern, Tests laufen lassen, committen. Wird ein Test rot, weißt du, dass es am letzten Schritt lag, und `git` bringt dich zurück.

Tu nie zwei Dinge auf einmal: Entweder du räumst auf, oder du baust etwas Neues ein. Und findest du beim Aufräumen einen Bug, schreib ihn auf und reparier ihn danach, in einem eigenen Commit.
```py show
git switch -c tidy-prices
git commit -m "Add tests for the old price function"
git commit -m "Rename n to count"
git commit -m "Replace the magic number by DISCOUNT"
```

# feedback | Giving and taking feedback | Rückmeldung geben und bekommen
[en]
In a team somebody else reads your change before it is taken over: a **review**. It finds mistakes, and both learn something. It is about the code, never about the person.

- **Ask instead of judging:** "What happens here with an empty list?" instead of "You forgot the empty list."
- **Say why**, and suggest something.
- **Say what matters:** must this be changed, or is it a matter of taste?
- **Praise** what is good. That can be learned from, too.
[de]
Im Team liest jemand anderes deine Änderung, bevor sie übernommen wird: ein **Review**. Es findet Fehler, und beide lernen etwas. Es geht um den Code, nie um die Person.

- **Frag, statt zu urteilen:** „Was passiert hier mit einer leeren Liste?“ statt „Du hast die leere Liste vergessen.“
- **Sag warum**, und schlag etwas vor.
- **Sag, wie wichtig es ist:** Muss das geändert werden, oder ist es Geschmackssache?
- **Lob**, was gut ist. Auch daraus lernt man.
```py show
What is this supposed to be??                    <- hurts and helps nobody

`d` confused me for a moment. How about `days`?  <- kind, and at once usable
```
---
[en]
And when you get feedback yourself? Your code is not you. Breathe, say thank you, ask if something is unclear. You need not follow every suggestion, but answer every one.

Make it easy for the others: keep a change small, describe **why** you made it, and read it yourself first. You will find half of the mistakes on your own.

Now you know everything Mira wanted to teach. From here on, the best teacher is the code of other people. On GitHub there are millions of programs that you may read.
[de]
Und wenn du selbst Rückmeldung bekommst? Dein Code bist nicht du. Atme durch, sag danke, frag nach, wenn etwas unklar ist. Du musst nicht jedem Vorschlag folgen, aber antworte auf jeden.

Mach es den anderen leicht: Halt eine Änderung klein, beschreibe, **warum** du sie gemacht hast, und lies sie zuerst selbst. Die Hälfte der Fehler findest du dann allein.

Jetzt weißt du alles, was Mira dir beibringen wollte. Von hier an lernst du am meisten aus dem Code anderer Leute. Auf GitHub gibt es Millionen Programme, die du lesen darfst.
```py run
def review(code):
    notes = []
    for number, line in enumerate(code.split("\n"), 1):
        if len(line) > 79:
            notes.append(f"line {number}: Could this be split?")
        if "except:" in line:
            notes.append(f"line {number}: Which error do you expect here?")
    return notes or ["Nice and clear, thank you!"]

print(review("try:\n    x = int(text)\nexcept:\n    x = 0"))
print(review("total = sum(prices)"))
```
