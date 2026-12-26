# compare
## why
[en] Is the password right? Are you old enough for this film? Is it warmer than yesterday? Before a program can decide, it has to compare.
[de] Stimmt das Passwort? Bist du alt genug für den Film? Ist es wärmer als gestern? Bevor ein Programm etwas entscheiden kann, muss es vergleichen.
## lines
```py
password = "cat7"
typed = "Cat7"
print(typed == password)
print(typed.lower() == password)
print(1 < 5 < 10)
```
[en]
- The right password.
- Somebody typed it with a capital letter.
- `C` and `c` are different characters, so the answer is no.
- `lower()` makes small letters first. Now both sides are equal.
- A chain: 1 is less than 5, **and** 5 is less than 10.
[de]
- Das richtige Passwort.
- Jemand hat es mit großem Anfangsbuchstaben getippt.
- `C` und `c` sind verschiedene Zeichen, also ist die Antwort Nein.
- `lower()` macht zuerst Kleinbuchstaben daraus. Jetzt sind beide Seiten gleich.
- Eine Kette: 1 ist kleiner als 5, **und** 5 ist kleiner als 10.
## mistakes
[en] **A text is compared with a number.** `==` simply says no, without a warning.
[de] **Ein Text wird mit einer Zahl verglichen.** `==` sagt einfach Nein, ohne Warnung.
```py run input=12
age = input("Age? ")
print(age == 12)
```
[en] `input()` gives a text. With `int(input("Age? "))` it works.
[de] `input()` liefert einen Text. Mit `int(input("Age? "))` klappt es.
---
[en] **Asking which of them is larger** does not work at all between a text and a number.
[de] **Zu fragen, was größer ist,** geht zwischen Text und Zahl überhaupt nicht.
```py error
print("12" > 5)
```
## turn
[en] Read a temperature. Print `True` if it is from 18 to 24 degrees (both included), otherwise `False`. You need only one line more.
[de] Lies eine Temperatur ein. Gib `True` aus, wenn sie von 18 bis 24 Grad reicht (beide zählen mit), sonst `False`. Du brauchst nur eine Zeile mehr.
```py starter
degrees = int(input())

```
```py solution input=20 input=18 input=25 input=3
degrees = int(input())
print(18 <= degrees <= 24)
```
## extra | Comparing texts | Texte vergleichen
[en] `<` also works with texts. It compares letter by letter, as in a dictionary.
[de] `<` geht auch mit Texten. Verglichen wird Buchstabe für Buchstabe, wie im Wörterbuch.
```py run
print("apple" < "pear")
print("Zoo" < "apple")
print("10" < "9")
```
[en] Two surprises: all capital letters come before the small ones. And the texts `"10"` and `"9"` are compared by their first characters, so the 1 comes before the 9.
[de] Zwei Überraschungen: Alle Großbuchstaben kommen vor den kleinen. Und bei den Texten `"10"` und `"9"` zählt das erste Zeichen, also kommt die 1 vor der 9.

# if
## why
[en] A traffic light, an alarm clock, a game: they all do different things in different situations. With `if`, your programs learn to make decisions.
[de] Eine Ampel, ein Wecker, ein Spiel: Sie alle tun in verschiedenen Situationen Verschiedenes. Mit `if` lernen deine Programme, Entscheidungen zu treffen.
## lines
```py
money = 4
price = 6
if money >= price:
    print("Here you are.")
else:
    print("Too expensive.")
print("Goodbye!")
```
[en]
- You have 4 coins.
- The ice cream costs 6.
- The question: is 4 at least 6? No. So the block below is skipped.
- This line is indented. It would only run with enough money.
- For all other cases. Nothing stands after `else` except the colon.
- This block runs.
- No indentation: this line runs in any case.
[de]
- Du hast 4 Münzen.
- Das Eis kostet 6.
- Die Frage: Ist 4 mindestens 6? Nein. Also wird der Block darunter übersprungen.
- Diese Zeile ist eingerückt. Sie liefe nur mit genug Geld.
- Für alle anderen Fälle. Nach `else` steht nichts außer dem Doppelpunkt.
- Dieser Block läuft.
- Keine Einrückung: Diese Zeile läuft auf jeden Fall.
## mistakes
[en] **The colon is missing.**
[de] **Der Doppelpunkt fehlt.**
```py error
age = 12
if age > 10
    print("old enough")
```
[en] Every line that starts a block ends with a colon. The message says exactly that.
[de] Jede Zeile, die einen Block beginnt, endet mit einem Doppelpunkt. Genau das sagt die Meldung.
---
[en] **The block is not indented.** Python then does not know what belongs to the `if`.
[de] **Der Block ist nicht eingerückt.** Dann weiß Python nicht, was zum `if` gehört.
```py error
age = 12
if age > 10:
print("old enough")
```
---
[en] **One equals sign instead of two.** `=` stores, `==` asks.
[de] **Ein Gleichheitszeichen statt zwei.** `=` speichert, `==` fragt.
```py error
age = 12
if age = 12:
    print("twelve")
```
## turn
[en] Read a number. Print `even` if it can be divided by 2, otherwise `odd`. Remember: `%` gives the remainder.
[de] Lies eine Zahl ein. Gib `even` aus, wenn sie durch 2 teilbar ist, sonst `odd`. Zur Erinnerung: `%` liefert den Rest.
```py starter
number = int(input())

```
```py solution input=8 input=7 needs=if
number = int(input())
if number % 2 == 0:
    print("even")
else:
    print("odd")
```
## extra | Why four spaces? | Warum vier Leerzeichen?
[en] Many languages put blocks in curly brackets, and indenting them is only good manners. In Python, the indentation **is** the block. So a program always looks the way it works.

Python would accept 2 or 3 spaces as well, as long as they stay the same within a block. But nearly everybody uses 4. Tabs and spaces mixed up lead to a `TabError`.
[de] Viele Sprachen setzen Blöcke in geschweifte Klammern, und Einrücken ist nur gutes Benehmen. In Python **ist** die Einrückung der Block. So sieht ein Programm immer so aus, wie es arbeitet.

Python nähme auch 2 oder 3 Leerzeichen, solange es in einem Block gleich bleibt. Aber fast alle nehmen 4. Wer Tabs und Leerzeichen mischt, bekommt einen `TabError`.
```py run
if True:
  print("two spaces work")
```

# elif
## why
[en] School marks, age groups, weather warnings: often there are more than two cases, and exactly one of them fits. That is a job for `elif`.
[de] Schulnoten, Altersgruppen, Wetterwarnungen: Oft gibt es mehr als zwei Fälle, und genau einer passt. Das ist eine Aufgabe für `elif`.
## lines
```py
degrees = 12
if degrees < 0:
    print("ice")
elif degrees < 15:
    print("jacket")
elif degrees < 25:
    print("T-shirt")
else:
    print("swimming")
```
[en]
- 12 degrees today.
- First question: below 0? No, go on.
- Skipped.
- Second question: below 15? Yes! This branch is taken.
- The only output.
- This question is not asked any more, although 12 is below 25, too.
- Skipped.
- `else` is for everything that did not fit anywhere.
- Skipped.
[de]
- Heute sind es 12 Grad.
- Erste Frage: unter 0? Nein, weiter.
- Übersprungen.
- Zweite Frage: unter 15? Ja! Dieser Zweig wird genommen.
- Die einzige Ausgabe.
- Diese Frage wird nicht mehr gestellt, obwohl 12 auch unter 25 liegt.
- Übersprungen.
- `else` ist für alles, was nirgends gepasst hat.
- Übersprungen.
## mistakes
[en] **The wrong order.** The first true case wins, so the later one can never be reached.
[de] **Die falsche Reihenfolge.** Der erste wahre Fall gewinnt, also wird der spätere nie erreicht.
```py run
points = 95
if points > 50:
    print("good")
elif points > 90:
    print("excellent")
```
[en] Begin with the strictest case: first 90, then 50.
[de] Beginne mit dem strengsten Fall: zuerst 90, dann 50.
---
[en] **A condition after else.** `else` never has one.
[de] **Eine Bedingung nach else.** `else` hat nie eine.
```py error
points = 40
if points > 50:
    print("good")
else points > 30:
    print("ok")
```
## turn
[en] Read an age. Print `child` below 13, `teen` below 20, and `adult` for everybody else.
[de] Lies ein Alter ein. Gib unter 13 `child` aus, unter 20 `teen` und bei allen anderen `adult`.
```py starter
age = int(input())

```
```py solution input=8 input=13 input=20 needs=elif
age = int(input())
if age < 13:
    print("child")
elif age < 20:
    print("teen")
else:
    print("adult")
```
## extra | Testing the borders | Die Grenzen testen
[en] Most mistakes with `elif` sit at the borders. Is 13 still a child or already a teen? `<` and `<=` make exactly this difference.

Professionals therefore test three values per border: just below, exactly on it, just above. Here that is 12, 13 and 14. All other values behave like their neighbours.
[de] Die meisten Fehler bei `elif` sitzen an den Grenzen. Ist man mit 13 noch ein Kind oder schon ein Teenager? Genau das unterscheidet `<` von `<=`.

Profis testen darum pro Grenze drei Werte: knapp darunter, genau darauf und knapp darüber. Hier sind das 12, 13 und 14. Alle anderen Werte verhalten sich wie ihre Nachbarn.

# logic
## why
[en] You may go in if you have a ticket **and** the door is open. You get a discount if you are a pupil **or** a student. Real rules are made of several questions.
[de] Du darfst hinein, wenn du eine Karte hast **und** die Tür offen ist. Rabatt gibt es, wenn du zur Schule gehst **oder** studierst. Echte Regeln bestehen aus mehreren Fragen.
## lines
```py
age = 11
with_adult = True
tall = age > 14
print(tall and with_adult)
print(tall or with_adult)
print(not tall)
```
[en]
- The guest is 11 years old.
- An adult is there as well.
- A comparison gives `True` or `False`, and you can store that.
- `and` wants both. `tall` is `False`, so the result is, too.
- `or` is happy with one of them.
- `not` turns `False` into `True`.
[de]
- Der Gast ist 11 Jahre alt.
- Ein Erwachsener ist auch dabei.
- Ein Vergleich ergibt `True` oder `False`, und das kannst du speichern.
- `and` will beides. `tall` ist `False`, also ist es auch das Ergebnis.
- `or` ist mit einem davon zufrieden.
- `not` macht aus `False` ein `True`.
## mistakes
[en] **Half a comparison.** In English you say "if x is 1 or 2". Python needs both comparisons.
[de] **Ein halber Vergleich.** Im Alltag sagst du "wenn x 1 oder 2 ist". Python braucht beide Vergleiche.
```py run
x = 5
if x == 1 or 2:
    print("always true!")
if x == 1 or x == 2:
    print("never printed for 5")
```
[en] `2` alone counts as true, so the second question is never really asked.
[de] `2` allein zählt als wahr, also wird die zweite Frage nie wirklich gestellt.
---
[en] **and and or without brackets.** `and` is worked out first, like `*` before `+`.
[de] **and und or ohne Klammern.** `and` wird zuerst ausgewertet, wie `*` vor `+`.
```py run
child = True
senior = False
ticket = False
print(child or senior and ticket)
print((child or senior) and ticket)
```
## turn
[en] A ride is open to guests who are at least 12 years old **and** at least 140 cm tall. Read age and height, print `yes` or `no`.
[de] Ein Fahrgeschäft ist für Gäste ab 12 Jahren, die **außerdem** mindestens 140 cm groß sind. Lies Alter und Größe ein, gib `yes` oder `no` aus.
```py starter
age = int(input())
height = int(input())

```
```py solution input=12,140 input=15,130 input=10,150 needs=and
age = int(input())
height = int(input())
if age >= 12 and height >= 140:
    print("yes")
else:
    print("no")
```
## extra | and and or return values | and und or liefern Werte
[en] `and` and `or` do not always give `True` or `False`. They give back one of the two sides: the one that decided the question.
[de] `and` und `or` liefern nicht immer `True` oder `False`. Sie geben eine der beiden Seiten zurück: die, die entschieden hat.
```py run
name = ""
print(name or "guest")
print("Mia" or "guest")
print(0 and 5)
```
[en] That is why `name or "guest"` is a popular short form for "take the name, and if it is empty, take guest".

Another rule helps with turning things around: `not (a and b)` is the same as `not a or not b`. It is called **De Morgan's law**.
[de] Darum ist `name or "guest"` eine beliebte Kurzform für "nimm den Namen, und wenn er leer ist, nimm guest".

Beim Umdrehen hilft noch eine Regel: `not (a and b)` ist dasselbe wie `not a or not b`. Sie heißt **De Morgansches Gesetz**.

# truth
## why
[en] Did somebody type anything at all? Is there anything left in the basket? Python has a short way to ask such questions: empty things count as false.
[de] Hat überhaupt jemand etwas getippt? Ist noch etwas im Korb? Für solche Fragen hat Python einen kurzen Weg: Leeres zählt als falsch.
## lines
```py run input=
name = input("Name? ")
if not name:
    name = "guest"
print("Hello", name)
print(bool(0), bool(-1), bool(" "))
```
[en]
- Somebody just presses Enter. `name` is the empty text.
- The empty text counts as false. `not` turns that around, so the block runs.
- The empty name gets a replacement.
- Everybody is greeted properly.
- `bool()` shows how a value counts. Only 0 is false. -1 and a single space are true.
[de]
- Jemand drückt nur Enter. `name` ist der leere Text.
- Der leere Text zählt als falsch. `not` dreht das um, also läuft der Block.
- Der leere Name bekommt einen Ersatz.
- Alle werden ordentlich begrüßt.
- `bool()` zeigt, wie ein Wert zählt. Nur 0 ist falsch. -1 und ein einzelnes Leerzeichen sind wahr.
## mistakes
[en] **Zero is a real answer.** `if not points` treats 0 points like a missing value.
[de] **Null ist eine echte Antwort.** `if not points` behandelt 0 Punkte wie einen fehlenden Wert.
```py run
points = 0
if not points:
    print("you did not play")
```
[en] If 0 is allowed, ask exactly: `if points == 0`, or compare with what you really mean.
[de] Wenn 0 erlaubt ist, frag genau: `if points == 0`, oder vergleiche mit dem, was du wirklich meinst.
---
[en] **bool() does not read words.** Every text that is not empty is true.
[de] **bool() liest keine Wörter.** Jeder Text, der nicht leer ist, ist wahr.
```py run
print(bool("no"), bool("False"), bool("0"))
```
[en] Compare instead: `answer == "yes"`.
[de] Vergleiche stattdessen: `answer == "yes"`.
## turn
[en] Read a line. If it is empty, print `Nothing?`, otherwise print the text itself. Do not use `==` or `len`.
[de] Lies eine Zeile ein. Ist sie leer, gib `Nothing?` aus, sonst den Text selbst. Nimm weder `==` noch `len`.
```py starter
text = input()

```
```py solution input= input=hello needs=if
text = input()
if text:
    print(text)
else:
    print("Nothing?")
```
## extra | if x == True? | if x == True?
[en] Beginners often write `if ready == True:`. That works, but `ready` already is the answer. `if ready:` reads like a sentence, and `if not ready:` is its opposite.

Good names help here: `is_open`, `has_key`, `ready`. Then the line almost reads itself out loud.
[de] Am Anfang schreibt man oft `if ready == True:`. Das klappt, aber `ready` ist ja schon die Antwort. `if ready:` liest sich wie ein Satz, und `if not ready:` ist das Gegenteil.

Gute Namen helfen dabei: `is_open`, `has_key`, `ready`. Dann liest sich die Zeile fast von selbst vor.
```py run
is_open = 9 <= 12 < 18
if is_open:
    print("Come in!")
```

# short
## why
[en] Sometimes a whole `if` block is too much for a small decision, such as "point" or "points". And sometimes one value has to be compared with ten words. Python has a tidy form for both.
[de] Manchmal ist ein ganzer `if`-Block zu viel für eine kleine Entscheidung, etwa "Punkt" oder "Punkte". Und manchmal muss ein Wert mit zehn Wörtern verglichen werden. Für beides hat Python eine aufgeräumte Form.
## lines
```py
points = 1
word = "point" if points == 1 else "points"
print(points, word)
key = "s"
match key:
    case "w" | "up":
        print("up")
    case "s" | "down":
        print("down")
```
[en]
- One point.
- Read it aloud: "point" if there is exactly one, else "points".
- The right word for the number.
- A key was pressed.
- `match` takes the value and goes through the cases.
- `|` means "or". It is neither `w` nor `up`.
- Skipped.
- This case fits.
- Its block runs, and then `match` is finished.
[de]
- Ein Punkt.
- Lies es laut: "point", wenn es genau einer ist, sonst "points".
- Das passende Wort zur Zahl.
- Eine Taste wurde gedrückt.
- `match` nimmt den Wert und geht die Fälle durch.
- `|` heißt "oder". Es ist weder `w` noch `up`.
- Übersprungen.
- Dieser Fall passt.
- Sein Block läuft, und dann ist `match` fertig.
## mistakes
[en] **The short form without else.** It must always give a value, so `else` is required.
[de] **Die Kurzform ohne else.** Sie muss immer einen Wert liefern, also ist `else` Pflicht.
```py error
age = 20
word = "adult" if age >= 18
```
---
[en] **No case fits.** That is no error, just silence.
[de] **Kein Fall passt.** Das ist kein Fehler, es passiert einfach nichts.
```py run
color = "blue"
match color:
    case "red":
        print("stop")
    case "green":
        print("go")
print("end")
```
[en] End with `case _:` if you want to catch everything else.
[de] Schließe mit `case _:` ab, wenn du alles andere auffangen willst.
## turn
[en] Read a number. Print `positive` if it is above 0, otherwise `not positive`. Do it in one line with the short form.
[de] Lies eine Zahl ein. Gib `positive` aus, wenn sie größer als 0 ist, sonst `not positive`. Schaffe es in einer Zeile mit der Kurzform.
```py starter
number = int(input())

```
```py solution input=5 input=0 needs=else
number = int(input())
print("positive" if number > 0 else "not positive")
```
## extra | When not to use the short form | Wann besser nicht
[en] The short form chooses between two **values**. It is not meant for two actions, and you should not nest it. Compare:
[de] Die Kurzform wählt zwischen zwei **Werten**. Für zwei Aktionen ist sie nicht gedacht, und verschachteln solltest du sie nicht. Vergleiche:
```py run
n = 7
print("small" if n < 5 else "medium" if n < 10 else "large")
```
[en] This works, but everybody has to read it twice. With `if`, `elif` and `else` it takes six lines, and you understand it at once. Short is not the goal, clear is.
[de] Das klappt, aber jeder muss es zweimal lesen. Mit `if`, `elif` und `else` sind es sechs Zeilen, und man versteht es sofort. Das Ziel ist nicht kurz, sondern klar.

# debug
## why
[en] Every programmer makes mistakes, every day. Good ones just find them faster. They read the message, look at the values and do not guess.
[de] Alle Programmierer machen Fehler, jeden Tag. Gute finden sie nur schneller. Sie lesen die Meldung, sehen sich die Werte an und raten nicht.
## lines
```py
price = "5"
count = 2
print(f"DEBUG {price=} {count=}")
total = price * count
print(f"DEBUG {total=}")
```
[en]
- Here the mistake is already hidden: a text.
- Two pieces.
- `=` in the brackets shows name and value. The quotes around `'5'` give it away: this is a text.
- A text times 2 is the text twice. No error, but a wrong result.
- Now you see it: 55 instead of 10. The mistake lies above this line.
[de]
- Hier steckt der Fehler schon: ein Text.
- Zwei Stück.
- `=` in den Klammern zeigt Name und Wert. Die Anführungszeichen um `'5'` verraten es: Das ist ein Text.
- Ein Text mal 2 ist zweimal der Text. Kein Fehler, aber ein falsches Ergebnis.
- Jetzt siehst du es: 55 statt 10. Der Fehler liegt über dieser Zeile.
## mistakes
[en] **Searching in the wrong line.** With a missing bracket, Python sometimes notices only later that something is wrong.
[de] **In der falschen Zeile suchen.** Fehlt eine Klammer, merkt Python manchmal erst später, dass etwas nicht stimmt.
```py error
total = (5 + 3
print(total)
```
[en] If the line in the message looks fine, look at the line **above** it.
[de] Wenn die gemeldete Zeile gut aussieht, sieh dir die Zeile **darüber** an.
---
[en] **Changing many things at once.** Then you no longer know what helped. Better:

- change one thing
- run the program
- look whether the message is different
[de] **Vieles auf einmal ändern.** Dann weißt du nicht mehr, was geholfen hat. Besser:

- eine Sache ändern
- das Programm starten
- schauen, ob die Meldung anders ist
## turn
[en] The average of 4 and 8 is 6, but the program prints 8. Find the mistake and repair it.
[de] Der Durchschnitt von 4 und 8 ist 6, aber das Programm gibt 8 aus. Finde den Fehler und behebe ihn.
```py starter
a = 4
b = 8
average = a + b // 2
print(average)
```
```py solution
a = 4
b = 8
average = (a + b) // 2
print(average)
```
## extra | The rubber duck | Die Gummiente
[en] A famous trick: explain your program aloud, line by line, to a rubber duck on your desk. Very often you stop in the middle of a sentence, because you notice yourself that a line does not do what you just said.

It works because you read what is really there, and not what you meant to write. A teddy bear or a patient friend does it as well.
[de] Ein berühmter Trick: Erkläre dein Programm laut, Zeile für Zeile, einer Gummiente auf dem Schreibtisch. Sehr oft hältst du mitten im Satz an, weil du selbst merkst, dass eine Zeile nicht tut, was du gerade gesagt hast.

Es klappt, weil du liest, was wirklich dasteht, und nicht, was du schreiben wolltest. Ein Teddy oder ein geduldiger Freund geht auch.
