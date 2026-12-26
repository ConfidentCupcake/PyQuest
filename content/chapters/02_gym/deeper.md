# operators
## why
[en] How much do three tickets cost? How many minutes are in a day? A computer calculates faster than anybody else. You only have to write the calculation correctly.
[de] Was kosten drei Karten? Wie viele Minuten hat ein Tag? Ein Computer rechnet schneller als jeder Mensch. Du musst die Rechnung nur richtig aufschreiben.
## lines
```py
tickets = 3
price = 8
total = tickets * price + 2
print(total)
print(tickets * (price + 2))
```
[en]
- Three tickets.
- One ticket costs 8.
- First `3 * 8`, because `*` comes before `+`. Then 2 is added once.
- 24 plus 2 is 26.
- The brackets change the order: first `8 + 2`, then times 3. Now every ticket costs 2 more.
[de]
- Drei Karten.
- Eine Karte kostet 8.
- Zuerst `3 * 8`, denn `*` kommt vor `+`. Dann kommt einmal 2 dazu.
- 24 plus 2 ist 26.
- Die Klammern ändern die Reihenfolge: zuerst `8 + 2`, dann mal 3. Jetzt kostet jede Karte 2 mehr.
## mistakes
[en] **The times sign is missing.** In maths you may write `2(3 + 4)`. Python thinks you want to call the 2 like a function.
[de] **Das Malzeichen fehlt.** In der Mathematik darfst du `2(3 + 4)` schreiben. Python denkt, du willst die 2 aufrufen wie eine Funktion.
```py error
print(2(3 + 4))
```
[en] Write every `*`: `2 * (3 + 4)`.
[de] Schreib jedes `*` hin: `2 * (3 + 4)`.
---
[en] **The wrong sign for powers.** `^` exists in Python, but it does something completely different.
[de] **Das falsche Zeichen für Potenzen.** `^` gibt es in Python, aber es macht etwas völlig anderes.
```py run
print(2 ^ 3)
print(2 ** 3)
```
## turn
[en] Four friends each pay 12 for the cinema and 5 for popcorn. Print what they pay together. Use `4` only once.
[de] Vier Freunde zahlen je 12 fürs Kino und 5 für Popcorn. Gib aus, was sie zusammen zahlen. Nimm die `4` nur einmal.
```py starter

```
```py solution needs=(12
print(4 * (12 + 5))
```
## extra | How big can a number get? | Wie groß kann eine Zahl werden?
[en] In many programming languages, whole numbers end at about 9 quintillion. In Python they may be as long as the memory allows.
[de] In vielen Programmiersprachen ist bei ganzen Zahlen nach etwa 9 Trillionen Schluss. In Python dürfen sie so lang sein, wie der Speicher reicht.
```py run
print(2 ** 64)
print(2 ** 200)
```
[en] A power chain is worked out from the right: `2 ** 3 ** 2` is `2 ** 9`, not `8 ** 2`. All other operators go from left to right.
[de] Mehrere Potenzen werden von rechts gerechnet: `2 ** 3 ** 2` ist `2 ** 9`, nicht `8 ** 2`. Alle anderen Rechenzeichen gehen von links nach rechts.

# division
## why
[en] 17 sweets for 5 children: how many does each get, and how many are left? Sharing, changing money and reading a clock all need whole numbers and a rest.
[de] 17 Bonbons für 5 Kinder: Wie viele bekommt jedes, und wie viele bleiben übrig? Teilen, Geld wechseln und die Uhr lesen brauchen ganze Zahlen und einen Rest.
## lines
```py
minutes = 135
hours = minutes // 60
rest = minutes % 60
print(hours, "h", rest, "min")
print(minutes / 60)
```
[en]
- A film with 135 minutes.
- 60 fits into 135 twice. `//` throws the rest away.
- `%` keeps only the rest: 135 minus 2 times 60.
- Both together tell you the length as you would say it.
- `/` gives the exact result as a `float`: two and a quarter hours.
[de]
- Ein Film mit 135 Minuten.
- Die 60 passt zweimal in die 135. `//` wirft den Rest weg.
- `%` behält nur den Rest: 135 minus 2 mal 60.
- Beides zusammen sagt dir die Länge so, wie man sie spricht.
- `/` liefert das genaue Ergebnis als `float`: zweieinviertel Stunden.
## mistakes
[en] **Dividing by zero.** No number is the answer to that, so Python stops. It happens with `//` and `%`, too.
[de] **Durch null teilen.** Darauf ist keine Zahl die Antwort, also hält Python an. Das gilt auch für `//` und `%`.
```py error
people = 0
print(12 / people)
```
---
[en] **A float where a whole number is needed.** `/` always gives a `float`, and a text cannot be repeated 2.0 times.
[de] **Ein float, wo eine ganze Zahl nötig ist.** `/` ergibt immer einen `float`, und ein Text lässt sich nicht 2.0-mal wiederholen.
```py error
print("ha" * (6 / 3))
```
[en] Here `//` is right: `6 // 3` is the `int` 2.
[de] Hier passt `//`: `6 // 3` ist der `int` 2.
## turn
[en] Read a number of eggs. Print how many full boxes of 6 they fill, and how many eggs are left. For 20 print `3 2`.
[de] Lies eine Anzahl Eier ein. Gib aus, wie viele volle 6er-Kartons sie füllen und wie viele Eier übrig bleiben. Bei 20 kommt `3 2`.
```py starter
eggs = int(input())

```
```py solution input=20 input=36 needs=//,%
eggs = int(input())
print(eggs // 6, eggs % 6)
```
## extra | Both at once | Beides auf einmal
[en] `divmod()` gives the result and the rest together.
[de] `divmod()` liefert Ergebnis und Rest zusammen.
```py run
print(divmod(135, 60))
print(-7 // 2, -7 % 2)
```
[en] Why is `-7 % 2` equal to 1? The result and the rest always have to fit together: result times 2 plus rest gives -7 again. As `//` rounds down to -4, the rest must be 1. This way, `n % 7` never leaves the days of a week, even for negative numbers.
[de] Warum ist `-7 % 2` gleich 1? Ergebnis und Rest müssen immer zusammenpassen: Ergebnis mal 2 plus Rest ergibt wieder -7. Weil `//` auf -4 abrundet, muss der Rest 1 sein. So bleibt `n % 7` immer bei den Tagen einer Woche, auch bei negativen Zahlen.

# rounding
## why
[en] Nobody wants to read that the average mark is 2.3333333333. Rounding makes a number readable. And often you look for the best or the worst value of several ones.
[de] Niemand will lesen, dass der Notenschnitt 2.3333333333 ist. Runden macht eine Zahl lesbar. Und oft suchst du den besten oder den schlechtesten von mehreren Werten.
## lines
```py
a = 7.25
b = 9.5
distance = abs(a - b)
print(max(a, b), min(a, b))
print(distance, round(distance, 1))
```
[en]
- The first jump, in metres.
- The second jump.
- `a - b` is negative. `abs()` takes the minus sign away.
- The longer and the shorter jump.
- `round(..., 1)` keeps one decimal place. 2.25 lies exactly in the middle, so the even neighbour 2.2 wins.
[de]
- Der erste Sprung, in Metern.
- Der zweite Sprung.
- `a - b` ist negativ. `abs()` nimmt das Minuszeichen weg.
- Der weitere und der kürzere Sprung.
- `round(..., 1)` behält eine Nachkommastelle. 2.25 liegt genau in der Mitte, darum gewinnt der gerade Nachbar 2.2.
## mistakes
[en] **The result is thrown away.** `round()` does not change the variable. It gives you a new number.
[de] **Das Ergebnis geht verloren.** `round()` ändert die Variable nicht. Es gibt dir eine neue Zahl.
```py run
height = 1.777
round(height, 2)
print(height)
height = round(height, 2)
print(height)
```
---
[en] **Rounding too early.** Small errors add up when you round in the middle of a calculation.
[de] **Zu früh runden.** Kleine Fehler wachsen, wenn du mitten in der Rechnung rundest.
```py run
price = 0.333
print(round(price, 1) * 100)
print(round(price * 100, 1))
```
[en] Rule: calculate exactly, and round only for the output.
[de] Regel: genau rechnen und erst bei der Ausgabe runden.
## turn
[en] Read three times of a run, each a decimal number. Print the best one (the smallest).
[de] Lies drei Laufzeiten ein, jede eine Kommazahl. Gib die beste aus (die kleinste).
```py starter
a = float(input())
b = float(input())
c = float(input())

```
```py solution input=12.5,11.9,13.0 input=9.8,10.1,9.9 needs=min
a = float(input())
b = float(input())
c = float(input())
print(min(a, b, c))
```
## extra | Rounding up and down | Auf- und abrunden
[en] `round()` goes to the nearest number. Sometimes you need one direction: how many buses do 101 people need, with 50 seats each? The module `math` helps. You will learn about modules in the market.
[de] `round()` geht zur nächsten Zahl. Manchmal brauchst du eine bestimmte Richtung: Wie viele Busse brauchen 101 Leute bei je 50 Plätzen? Das Modul `math` hilft. Module lernst du im Markt kennen.
```py show
import math
math.ceil(101 / 50)     # 3: always up
math.floor(101 / 50)    # 2: always down
```
[en] `round()` also accepts negative places: `round(1234, -2)` gives 1200, rounded to hundreds.
[de] `round()` nimmt auch negative Stellen: `round(1234, -2)` ergibt 1200, gerundet auf Hunderter.
```py run
print(round(1234, -2))
print(int(3.99))
```
[en] And `int()` does not round at all. It just cuts off what stands behind the point.
[de] Und `int()` rundet überhaupt nicht. Es schneidet einfach ab, was hinter dem Punkt steht.

# format
## why
[en] A price is written 2.50, not 2.5. A clock shows 07:05, not 7:5. The number is right in both cases, but people expect a certain look.
[de] Ein Preis heißt 2.50 und nicht 2.5. Eine Uhr zeigt 07:05 und nicht 7:5. Die Zahl stimmt in beiden Fällen, aber Menschen erwarten ein bestimmtes Aussehen.
## lines
```py
price = 3
hour = 7
minute = 5
print(f"{price:.2f}")
print(f"{hour:02}:{minute:02}")
print(f"{price * 1000:,}")
```
[en]
- A price without cents.
- Seven o'clock.
- Five minutes past.
- `.2f` always shows two decimal places, also for a whole number.
- `02` means: at least 2 places, filled up with zeros.
- A comma as format puts a mark between the thousands.
[de]
- Ein Preis ohne Cent.
- Sieben Uhr.
- Fünf Minuten danach.
- `.2f` zeigt immer zwei Nachkommastellen, auch bei einer ganzen Zahl.
- `02` heißt: mindestens 2 Stellen, vorn mit Nullen aufgefüllt.
- Ein Komma als Format trennt die Tausender.
## mistakes
[en] **The f is missing.** Then the brackets and the format are printed as they stand there.
[de] **Das f fehlt.** Dann werden Klammern und Format genau so ausgegeben, wie sie dastehen.
```py run
price = 2.5
print("Price: {price:.2f}")
```
---
[en] **A number format for a text.** `.2f` works only with numbers.
[de] **Ein Zahlenformat für einen Text.** `.2f` klappt nur mit Zahlen.
```py error
price = "2.5"
print(f"Price: {price:.2f}")
```
[en] Convert the text first: `price = float("2.5")`.
[de] Wandle den Text vorher um: `price = float("2.5")`.
## turn
[en] Read an amount of money and print it with a text and two decimal places. For `4.5` print `You pay 4.50`.
[de] Lies einen Geldbetrag ein und gib ihn mit Text und zwei Nachkommastellen aus. Bei `4.5` kommt `You pay 4.50`.
```py starter
amount = float(input())

```
```py solution input=4.5 input=10 needs=.2f
amount = float(input())
print(f"You pay {amount:.2f}")
```
## extra | More formats | Weitere Formate
[en] The part behind the colon is a little language of its own. The most useful words:

- `:>8` right in 8 places, `:<8` left, `:^8` in the middle
- `:%` as percent
- `:b` in binary, `:x` in hexadecimal, as in web colours
[de] Der Teil nach dem Doppelpunkt ist eine kleine Sprache für sich. Die nützlichsten Wörter:

- `:>8` rechts in 8 Stellen, `:<8` links, `:^8` in der Mitte
- `:%` als Prozent
- `:b` binär, `:x` hexadezimal, wie bei Farben im Web
```py run
print(f"[{42:>8}] [{42:<8}] [{42:^8}]")
print(f"{0.256:.1%}  {10:b}  {255:x}")
```

# assign
## why
[en] Points go up, lives go down, a bill gets longer. Programs change their variables all the time. The short form saves typing, and it shows at once: this value is only changed.
[de] Punkte steigen, Leben sinken, eine Rechnung wird länger. Programme ändern ständig ihre Variablen. Die Kurzform spart Tippen und zeigt sofort: Dieser Wert wird nur verändert.
## lines
```py
lives = 3
lives -= 1
points = 50
points += 20 * lives
points //= 3
print(lives, points)
```
[en]
- The game starts with 3 lives.
- The same as `lives = lives - 1`.
- 50 points so far.
- First the whole right side: 20 times 2 is 40. Then it is added to 50.
- The short form exists for every operator, also for `//`.
- Both values after all the changes.
[de]
- Das Spiel beginnt mit 3 Leben.
- Dasselbe wie `lives = lives - 1`.
- Bisher 50 Punkte.
- Zuerst die ganze rechte Seite: 20 mal 2 ist 40. Dann kommt das zur 50 dazu.
- Die Kurzform gibt es für jedes Rechenzeichen, auch für `//`.
- Beide Werte nach allen Änderungen.
## mistakes
[en] **The signs are swapped.** `=+ 5` is no short form. It stores the number +5, and the old value is gone.
[de] **Die Zeichen sind vertauscht.** `=+ 5` ist keine Kurzform. Es speichert die Zahl +5, und der alte Wert ist weg.
```py run
points = 100
points =+ 5
print(points)
```
[en] This is hard to find, because there is no error message. The operator comes first: `+=`.
[de] Das ist schwer zu finden, weil keine Fehlermeldung kommt. Das Rechenzeichen steht vorn: `+=`.
---
[en] **The variable has no value yet.** You can only change what exists.
[de] **Die Variable hat noch keinen Wert.** Ändern kannst du nur, was es schon gibt.
```py error
total += 5
```
## turn
[en] `money` starts at 100. Take away 30, then double the rest. Use the short forms.
[de] `money` beginnt bei 100. Zieh 30 ab und verdopple dann den Rest. Nimm die Kurzformen.
```py starter
money = 100

print(money)
```
```py solution needs=-=,*=
money = 100
money -= 30
money *= 2
print(money)
```
## extra | Growing texts | Wachsende Texte
[en] `+=` also works with texts: it glues something to the end.
[de] `+=` klappt auch mit Texten: Es klebt etwas hinten an.
```py run
line = "Go"
line += "!"
line *= 3
print(line)
```
[en] In some languages, `x++` adds 1. Python does not have that on purpose: `x += 1` is clear enough, and there should be one obvious way to do it. By the way, `++x` is allowed, but does nothing. It only means "plus plus x", like `+(+x)`.
[de] In manchen Sprachen zählt `x++` um 1 hoch. Python hat das absichtlich nicht: `x += 1` ist klar genug, und es soll einen offensichtlichen Weg geben. Übrigens ist `++x` erlaubt, tut aber nichts. Es heißt nur "plus plus x", wie `+(+x)`.

# floats
## why
[en] A shop adds ten times 0.10 and gets 0.9999999999999999. That is no bug in Python, and it surprises everybody once. If you know the reason, it will never cost you money.
[de] Ein Laden addiert zehnmal 0.10 und erhält 0.9999999999999999. Das ist kein Fehler in Python, und jeder staunt einmal darüber. Wer den Grund kennt, verliert dadurch nie Geld.
## lines
```py
a = 0.1 + 0.2
print(a)
print(a == 0.3)
print(abs(a - 0.3) < 0.001)
cents = 10 + 20
print(cents / 100)
```
[en]
- Both numbers are already stored with a tiny error.
- The error becomes visible in the last places.
- So the comparison says no, although we would say yes.
- Better: ask whether the difference is tiny.
- In cents these are whole numbers, and `int` is always exact.
- Turn it into euros only for the output.
[de]
- Beide Zahlen sind schon mit einem winzigen Fehler gespeichert.
- Der Fehler wird in den letzten Stellen sichtbar.
- Darum sagt der Vergleich Nein, obwohl wir Ja sagen würden.
- Besser: Frag, ob der Unterschied winzig ist.
- In Cent sind es ganze Zahlen, und `int` ist immer genau.
- Erst für die Ausgabe wird daraus Euro.
## mistakes
[en] **Comparing floats with ==.** The two sides look the same to you, but not to the computer.
[de] **Floats mit == vergleichen.** Für dich sehen beide Seiten gleich aus, für den Computer nicht.
```py run
print(0.1 * 3 == 0.3)
print(round(0.1 * 3, 9) == round(0.3, 9))
```
[en] Round both sides, or compare the difference with a tiny number.
[de] Runde beide Seiten oder vergleiche den Unterschied mit einer winzigen Zahl.
## turn
[en] The program adds prices as floats and prints a strange number. Calculate in cents instead (110 and 220) and divide by 100 at the end.
[de] Das Programm addiert Preise als floats und gibt eine seltsame Zahl aus. Rechne stattdessen in Cent (110 und 220) und teile am Ende durch 100.
```py starter
total = 1.1 + 2.2
print(total)
```
```py solution
total = 110 + 220
print(total / 100)
```
## extra | Why binary cannot write 0.1 | Warum 0.1 binär nicht geht
[en] One third cannot be written exactly in our system: 0.3333... never ends. The computer only has halves, quarters, eighths and so on. In that system, 0.1 never ends either, so it is cut off somewhere. 0.5 and 0.25 fit exactly.
[de] Ein Drittel lässt sich in unserem System nicht genau aufschreiben: 0.3333... hört nie auf. Der Computer hat nur Halbe, Viertel, Achtel und so weiter. Darin hört auch 0.1 nie auf, also wird es irgendwo abgeschnitten. 0.5 und 0.25 passen genau.
```py run
print(0.5 + 0.25 == 0.75)
print(f"{0.1:.20f}")
```
[en] When every decimal place matters, as in a bank, programmers use the module `decimal`. It calculates as we do on paper, only more slowly.
[de] Wenn jede Nachkommastelle zählt, wie in einer Bank, nimmt man das Modul `decimal`. Es rechnet wie wir auf dem Papier, nur langsamer.
