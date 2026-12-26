# first
## why
[en]
A recipe, a dance, the way to a friend's house: all of them are lists of steps. A computer needs such a list, too. Today you write your first one, and Python follows it exactly.
[de]
Ein Rezept, ein Tanz, der Weg zu einer Freundin: Das alles sind Listen von Schritten. Auch ein Computer braucht so eine Liste. Heute schreibst du deine erste, und Python hält sich genau daran.
## lines
```py
# my morning
print("Wake up")
print("Eat")
print("Go to school")
```
[en]
- A comment. It is a note for you, and Python skips it.
- The first instruction. `print` shows the text between the quotes.
- Only now comes the second instruction. Every `print` starts a new line.
- The last instruction. After it nothing is left to do, and the program ends.
[de]
- Ein Kommentar. Er ist eine Notiz für dich, und Python überspringt ihn.
- Die erste Anweisung. `print` zeigt den Text zwischen den Anführungszeichen.
- Erst jetzt kommt die zweite Anweisung. Jedes `print` beginnt eine neue Zeile.
- Die letzte Anweisung. Danach ist nichts mehr zu tun, und das Programm endet.
## mistakes
[en]
**A quote is missing.** Python does not find the end of the text.
[de]
**Ein Anführungszeichen fehlt.** Python findet das Ende des Textes nicht.
```py error
print("Hello)
```
[en]
`SyntaxError` means: this is not correct Python. The little arrow shows where the open text begins. Nothing runs, not even the lines above.
[de]
`SyntaxError` heißt: Das ist kein richtiges Python. Der kleine Pfeil zeigt, wo der offene Text beginnt. Nichts läuft, auch nicht die Zeilen darüber.
---
[en]
**A capital letter.** For Python, `Print` and `print` are two different words.
[de]
**Ein Großbuchstabe.** Für Python sind `Print` und `print` zwei verschiedene Wörter.
```py error
Print("Hello")
```
[en]
`NameError` means: I do not know this name. Python often suggests the right one.
[de]
`NameError` heißt: Diesen Namen kenne ich nicht. Oft schlägt Python den richtigen vor.
## turn
[en]
Print two lines: first `Ready`, then `Go!`
[de]
Gib zwei Zeilen aus: zuerst `Ready`, dann `Go!`
```py starter
print("Ready")

```
```py solution
print("Ready")
print("Go!")
```
## extra | Who reads your program? | Wer liest dein Programm?
[en]
The processor of a computer does not understand Python. It only knows very small steps, written as numbers: load this, add that, jump there.

Another program stands in between: the **interpreter**. It reads your file, checks whether everything is written correctly, and turns it into small steps called **bytecode**. Then it runs them.
[de]
Der Prozessor eines Computers versteht kein Python. Er kennt nur winzige Schritte, geschrieben als Zahlen: Lade das, zähl jenes dazu, spring dorthin.

Dazwischen steht ein anderes Programm: der **Interpreter**. Er liest deine Datei, prüft, ob alles richtig geschrieben ist, und macht daraus kleine Schritte, den **Bytecode**. Die führt er dann aus.
---
[en]
That is why a `SyntaxError` stops everything before the first line: the check comes first. A `NameError` appears only when Python reaches that line.
[de]
Darum stoppt ein `SyntaxError` alles noch vor der ersten Zeile: Die Prüfung kommt zuerst. Ein `NameError` erscheint erst, wenn Python bei dieser Zeile ankommt.
```py error
print("This line still runs.")
Print("This one does not.")
```

# print
## why
[en]
A price tag, a scoreboard, a train sign: they all put several things into one line, and it has to look right. `print` can do more than one text, and you decide what stands between the parts.
[de]
Ein Preisschild, eine Anzeigetafel, ein Zugschild: Alle bringen mehrere Dinge in eine Zeile, und es soll gut aussehen. `print` kann mehr als einen Text, und du bestimmst, was zwischen den Teilen steht.
## lines
```py
print("Mia", 3, "goals")
print("Mia", 3, sep=": ")
print("Loading", end=" ")
print("done")
```
[en]
- Three values, two commas. `print` puts one space between them, also around the number.
- `sep` replaces the space. Now `: ` stands between the two values.
- `end` replaces the new line at the end. The next `print` goes on in the same line.
- This text lands directly behind `Loading `. After it comes a normal new line again.
[de]
- Drei Werte, zwei Kommas. `print` setzt je ein Leerzeichen dazwischen, auch bei der Zahl.
- `sep` ersetzt das Leerzeichen. Jetzt steht `: ` zwischen den beiden Werten.
- `end` ersetzt die neue Zeile am Ende. Das nächste `print` schreibt in derselben Zeile weiter.
- Dieser Text landet direkt hinter `Loading `. Danach kommt wieder eine normale neue Zeile.
## mistakes
[en]
**A comma is missing** between two values.
[de]
**Ein Komma fehlt** zwischen zwei Werten.
```py error
print("I have" 3 "cats")
```
[en]
Python reads a text and directly after it a number, and cannot connect them. The message asks whether the number belongs to the text: close, but the comma is what is missing.
[de]
Python liest einen Text und direkt danach eine Zahl und kann beides nicht verbinden. Die Meldung fragt, ob die Zahl zum Text gehört: fast, es fehlt das Komma.
---
[en]
**No error, but a surprise:** two texts without a comma are glued together.
[de]
**Kein Fehler, aber eine Überraschung:** Zwei Texte ohne Komma werden zusammengeklebt.
```py run
print("sun" "flower")
print("sun", "flower")
```
## turn
[en]
Print the date `24.12.2026` with one `print`. Give it the three numbers `24`, `12` and `2026`, and use `sep`.
[de]
Gib das Datum `24.12.2026` mit einem `print` aus. Gib ihm die drei Zahlen `24`, `12` und `2026` und nimm `sep`.
```py starter

```
```py solution needs=sep
print(24, 12, 2026, sep=".")
```
## extra | Invisible characters | Unsichtbare Zeichen
[en]
A new line is a character, too, just one that you cannot see. You write it as `\n`. So the normal `end` of `print` is the text `"\n"`.

The same holds for the tab, `\t`. It jumps to the next column, and that lines up small tables.
[de]
Auch eine neue Zeile ist ein Zeichen, nur eben eines, das man nicht sieht. Du schreibst es als `\n`. Das normale `end` von `print` ist also der Text `"\n"`.

Dasselbe gilt für den Tabulator, `\t`. Er springt zur nächsten Spalte und richtet so kleine Tabellen aus.
```py run
print("a", "b", "c", sep="\n")
print("Tea", 2, sep="\t")
print("Cocoa", 3, sep="\t")
```

# types
## why
[en]
You can add two prices, but not two names. You can turn a name into capital letters, but not a price. Python has to know what it is dealing with, and that is what types are for.
[de]
Zwei Preise kannst du addieren, zwei Namen nicht. Einen Namen kannst du in Großbuchstaben schreiben, einen Preis nicht. Python muss wissen, womit es zu tun hat, und dafür gibt es Typen.
## lines
```py
a = 5
b = 5.0
c = "5"
print(type(a), type(b))
print(a + a)
print(c + c)
```
[en]
- A whole number: an `int`.
- The decimal point makes it a `float`, even though the value is the same.
- The quotes make it a `str`, a text.
- `type()` tells you the type of a value.
- Two numbers: `+` adds them.
- Two texts: `+` puts them one after the other.
[de]
- Eine ganze Zahl: ein `int`.
- Der Punkt macht daraus einen `float`, obwohl der Wert derselbe ist.
- Die Anführungszeichen machen daraus einen `str`, einen Text.
- `type()` verrät dir den Typ eines Wertes.
- Zwei Zahlen: `+` addiert sie.
- Zwei Texte: `+` hängt sie aneinander.
## mistakes
[en]
**Adding a text and a number.**
[de]
**Text plus Zahl.**
```py error
print("Points: " + 7)
```
[en]
`TypeError` means: this does not work with these types. Python does not guess whether you want to calculate or write. Use a comma, `print("Points:", 7)`, or turn the number into a text with `str(7)`.
[de]
`TypeError` heißt: Mit diesen Typen geht das nicht. Python rät nicht, ob du rechnen oder schreiben willst. Nimm ein Komma, `print("Points:", 7)`, oder mach die Zahl mit `str(7)` zu einem Text.
---
[en]
**A decimal comma.** Python writes decimal numbers with a point. With a comma these are two values.
[de]
**Ein Dezimalkomma.** Python schreibt Kommazahlen mit Punkt. Mit Komma sind es zwei Werte.
```py run
print(3,5)
print(3.5)
```
## turn
[en]
The program prints `22`, because it joins two texts. Change it so that it calculates and prints `4`.
[de]
Das Programm gibt `22` aus, weil es zwei Texte aneinanderhängt. Ändere es so, dass es rechnet und `4` ausgibt.
```py starter
print("2" + "2")
```
```py solution
print(2 + 2)
```
## extra | True and False are numbers, too | True und False sind auch Zahlen
[en]
Behind the scenes, `True` is a special 1 and `False` a special 0. You can even calculate with them.
[de]
Hinter den Kulissen ist `True` eine besondere 1 und `False` eine besondere 0. Du kannst sogar mit ihnen rechnen.
```py run
print(True + True)
print(True == 1)
```
[en]
Nobody writes `True + True` on purpose. But it is useful for counting: if you add up many answers to a yes-no question, you get the number of times it was yes.
[de]
Niemand schreibt absichtlich `True + True`. Zum Zählen ist es aber nützlich: Wer viele Antworten auf eine Ja-Nein-Frage addiert, erfährt, wie oft die Antwort Ja war.

# text
## why
[en]
Names, messages, passwords, this very sentence: most of what computers show is text. And some of it is tricky, such as a quote inside a quote or a line break in the middle.
[de]
Namen, Nachrichten, Passwörter, dieser Satz hier: Das meiste, was Computer zeigen, ist Text. Manches davon ist knifflig, zum Beispiel ein Zitat im Text oder ein Umbruch mittendrin.
## lines
```py
print('Say "hi"')
print("one\ntwo")
print("-" * 10)
print(len("a b"))
```
[en]
- Single quotes outside, so the double quotes inside are normal characters.
- `\n` is one character: a new line. The text breaks there.
- The text `-` ten times in a row. A quick way to draw a line.
- `len()` counts all characters. The space in the middle counts, too.
[de]
- Außen einfache Anführungszeichen, darum sind die doppelten innen normale Zeichen.
- `\n` ist ein einziges Zeichen: eine neue Zeile. Dort bricht der Text um.
- Der Text `-` zehnmal hintereinander. So zeichnest du schnell eine Linie.
- `len()` zählt alle Zeichen. Das Leerzeichen in der Mitte zählt mit.
## mistakes
[en]
**The same quotes inside and outside.** The text ends too early.
[de]
**Innen und außen dieselben Anführungszeichen.** Der Text endet zu früh.
```py error
print('It's me')
```
[en]
For Python the text is over after `It`. The rest makes no sense. Use double quotes outside, or write `\'` for the one inside.
[de]
Für Python ist der Text nach `It` zu Ende. Der Rest ergibt keinen Sinn. Nimm außen doppelte Anführungszeichen, oder schreib innen `\'`.
---
[en]
**A single backslash in a path.** Here `\n` becomes a new line in the middle of the folder name.
[de]
**Ein einzelner Backslash im Pfad.** Hier wird `\n` zu einer neuen Zeile mitten im Ordnernamen.
```py run
print("C:\new")
print("C:\\new")
print(r"C:\new")
```
[en]
The `r` before the quotes means **raw**: every backslash stays a backslash.
[de]
Das `r` vor den Anführungszeichen heißt **raw** (roh): Jeder Backslash bleibt ein Backslash.
## turn
[en]
Draw a box top: a `+`, then 8 times `-`, then a `+` again. Use `*` for the middle part.
[de]
Zeichne den oberen Rand eines Kastens: ein `+`, dann 8-mal `-`, dann wieder ein `+`. Nimm `*` für den mittleren Teil.
```py starter

```
```py solution needs=*
print("+" + "-" * 8 + "+")
```
## extra | Long texts and emoji | Lange Texte und Emojis
[en]
Three quotes start a text that may have several lines. You see it often at the start of programs.
[de]
Drei Anführungszeichen beginnen einen Text, der mehrere Zeilen haben darf. Am Anfang von Programmen siehst du das oft.
```py run
print("""Dear Mia,
see you tomorrow!
Leo""")
```
[en]
Python can handle every script in the world: `é`, `ß`, `日`, and emoji, too. Each of them has a number in a huge table called **Unicode**. Some emoji are glued together from several characters, so `len()` can be larger than what you see.
[de]
Python kommt mit jeder Schrift der Welt zurecht: `é`, `ß`, `日` und auch mit Emojis. Jedes Zeichen hat eine Nummer in einer riesigen Tabelle namens **Unicode**. Manche Emojis sind aus mehreren Zeichen zusammengesetzt, darum kann `len()` größer sein, als es aussieht.

# variables
## why
[en]
A game has to remember your points. A shop has to remember what is in your basket. Without a memory, a program would forget everything after each line. Variables are that memory.
[de]
Ein Spiel muss sich deine Punkte merken, ein Laden deinen Warenkorb. Ohne Gedächtnis würde ein Programm nach jeder Zeile alles vergessen. Variablen sind dieses Gedächtnis.
## lines
```py
name = "Leo"
points = 10
points = points + 5
print(f"{name}: {points}")
```
[en]
- The text `"Leo"` gets the name `name`.
- The number 10 gets the name `points`.
- First the right side: 10 + 5 is 15. Then `points` is the name of that 15.
- The `f` lets Python replace the curly brackets with the values.
[de]
- Der Text `"Leo"` bekommt den Namen `name`.
- Die Zahl 10 bekommt den Namen `points`.
- Zuerst die rechte Seite: 10 + 5 ist 15. Danach heißt diese 15 `points`.
- Das `f` lässt Python die geschweiften Klammern durch die Werte ersetzen.
## mistakes
[en]
**A name that does not exist yet.** Mostly it is a typing mistake, or the line that creates it comes later.
[de]
**Einen Namen gibt es noch nicht.** Meist ist es ein Tippfehler, oder die Zeile, die ihn anlegt, kommt erst später.
```py error
points = 10
print(point)
```
---
[en]
**The result is not stored.** `points + 5` alone calculates something, and nobody keeps it.
[de]
**Das Ergebnis wird nicht gespeichert.** `points + 5` allein rechnet etwas aus, und niemand behält es.
```py run
points = 10
points + 5
print(points)
```
---
[en]
**The f is forgotten.** Then the brackets are normal characters.
[de]
**Das f ist vergessen.** Dann sind die Klammern ganz normale Zeichen.
```py run
name = "Leo"
print("Hello {name}")
```
## turn
[en]
`coins` is 8. Take away 3 and store the new value in `coins`. The last line then prints it.
[de]
`coins` ist 8. Zieh 3 ab und speichere den neuen Wert wieder in `coins`. Die letzte Zeile gibt ihn dann aus.
```py starter
coins = 8

print(f"You have {coins} coins")
```
```py solution
coins = 8
coins = coins - 3
print(f"You have {coins} coins")
```
## extra | What = really does | Was = wirklich macht
[en]
In maths, `x = x + 1` is nonsense. In Python it is an instruction: work out the right side, then stick the name on the result.

So a variable is not a box, but a name tag. Two tags can stick to the same value, and a tag can move on. The value itself does not change.
[de]
In der Mathematik ist `x = x + 1` Unsinn. In Python ist es eine Anweisung: Rechne die rechte Seite aus, dann klebe den Namen an das Ergebnis.

Eine Variable ist also keine Kiste, sondern ein Namensschild. Zwei Schilder können am selben Wert kleben, und ein Schild kann umziehen. Der Wert selbst ändert sich nicht.
```py run
a = 5
b = a
a = a + 1
print(a, b)
```
[en]
`b` still sticks to the 5. Only `a` moved on. In the post office you will meet values that can change, and then this becomes really important.
[de]
`b` klebt noch an der 5. Nur `a` ist umgezogen. Im Postamt triffst du Werte, die sich ändern können, und dann wird das richtig wichtig.

# input
## why
[en]
So far your programs always do the same. A quiz, a calculator, a chat: they are fun because they react to you. For that a program has to ask questions.
[de]
Bisher machen deine Programme immer dasselbe. Ein Quiz, ein Taschenrechner, ein Chat machen Spaß, weil sie auf dich reagieren. Dafür muss ein Programm Fragen stellen.
## lines
```py run input=12
text = input("Age? ")
age = int(text)
print("In 10 years:", age + 10)
```
[en]
- The program shows the question and waits. Here somebody types 12. `text` is now the text `"12"`.
- `int()` turns the text into the number 12.
- With a number, `+` calculates.
[de]
- Das Programm zeigt die Frage und wartet. Hier tippt jemand 12. In `text` steht jetzt der Text `"12"`.
- `int()` macht aus dem Text die Zahl 12.
- Mit einer Zahl rechnet `+`.
## mistakes
[en]
**Calculating with the text.** This is the most common mistake with `input`.
[de]
**Mit dem Text rechnen.** Das ist der häufigste Fehler bei `input`.
```py error input=12
age = input("Age? ")
print(age + 10)
```
[en]
The answer looks like a number, but it is a text. `int(input("Age? "))` does both steps in one line.
[de]
Die Antwort sieht aus wie eine Zahl, ist aber ein Text. `int(input("Age? "))` macht beide Schritte in einer Zeile.
---
[en]
**A decimal number.** `int()` only accepts whole numbers.
[de]
**Eine Kommazahl.** `int()` nimmt nur ganze Zahlen.
```py error input=1.5
height = int(input("Height? "))
```
[en]
`ValueError` means: the type is right, but not this value. Use `float()` here.
[de]
`ValueError` heißt: Der Typ stimmt, aber nicht dieser Wert. Nimm hier `float()`.
## turn
[en]
Read a number with `input()` and print its double. For 6 the program prints 12.
[de]
Lies mit `input()` eine Zahl ein und gib das Doppelte aus. Bei 6 gibt das Programm 12 aus.
```py starter

```
```py solution input=6 input=21
number = int(input())
print(number * 2)
```
## extra | Where does input come from? | Woher kommt die Eingabe?
[en]
`input()` does not really read the keyboard. It reads a line from a place called **standard input**. Normally the keyboard sends its letters there.

But a file or another program can do that as well. This is exactly how the game tests your exercises: it writes the answers into standard input, and your program does not notice any difference.
[de]
`input()` liest eigentlich nicht die Tastatur. Es liest eine Zeile aus der **Standardeingabe**. Normalerweise schickt die Tastatur ihre Buchstaben dorthin.

Aber auch eine Datei oder ein anderes Programm kann das tun. Genau so prüft das Spiel deine Übungen: Es schreibt die Antworten in die Standardeingabe, und dein Programm merkt keinen Unterschied.
```py run input=Mia,7
name = input()
number = int(input())
print(name, number + 1)
```

# outside
## why
[en]
The game is a training ground. Real programs live in files on your computer, and you start them yourself. That way you can write something for your family, your school or just for you.
[de]
Das Spiel ist ein Übungsplatz. Echte Programme liegen als Dateien auf deinem Computer, und du startest sie selbst. So kannst du etwas für deine Familie, die Schule oder nur für dich schreiben.
## lines
```py show
cd Documents
python card.py
python
>>> 2 + 3
>>> exit()
```
[en]
- In the terminal, `cd` goes into a folder. Here it is the folder with your file.
- Python runs the file `card.py` from top to bottom and then ends.
- Without a file name, Python waits for you and shows the prompt `>>>`.
- Every line runs at once. Python answers `5`, even without `print`.
- This leaves Python. You are back in the terminal.
[de]
- Im Terminal wechselt `cd` in einen Ordner. Hier ist es der Ordner mit deiner Datei.
- Python führt die Datei `card.py` von oben nach unten aus und endet dann.
- Ohne Dateinamen wartet Python auf dich und zeigt den Prompt `>>>`.
- Jede Zeile läuft sofort. Python antwortet `5`, sogar ohne `print`.
- So verlässt du Python. Du bist wieder im Terminal.
## mistakes
[en]
**Terminal commands at the Python prompt.** After `>>>`, only Python is understood.
[de]
**Terminalbefehle am Python-Prompt.** Nach `>>>` wird nur Python verstanden.
```py error
python card.py
```
[en]
If you see `>>>`, first type `exit()`. Then start the file from the terminal.
[de]
Wenn du `>>>` siehst, tippe zuerst `exit()`. Starte die Datei dann vom Terminal aus.
---
[en]
**The wrong folder.** The terminal answers with a message like this:
[de]
**Der falsche Ordner.** Das Terminal antwortet mit so einer Meldung:
```py show
python: can't open file 'C:\\Users\\Mia\\card.py':
[Errno 2] No such file or directory
```
[en]
Python looks only in the folder where the terminal is right now. Go to your file with `cd` first.
[de]
Python sucht nur in dem Ordner, in dem das Terminal gerade ist. Geh zuerst mit `cd` zu deiner Datei.
## turn
[en]
At the prompt, `2 + 3` shows its result by itself. In a file it does not. Make this file print the result of both lines.
[de]
Am Prompt zeigt `2 + 3` sein Ergebnis von allein. In einer Datei nicht. Sorge dafür, dass diese Datei das Ergebnis beider Zeilen ausgibt.
```py starter
2 + 3
"ha" * 3
```
```py solution
print(2 + 3)
print("ha" * 3)
```
## extra | Which Python is running? | Welches Python läuft da?
[en]
There can be several Pythons on one computer, for example an old and a new one. Your program can ask which one is running it.
[de]
Auf einem Computer kann es mehrere Pythons geben, zum Beispiel ein altes und ein neues. Dein Programm kann fragen, von welchem es gerade ausgeführt wird.
```py show
>>> import sys
>>> sys.version
'3.14.0 (main, Oct  7 2025)'
```
[en]
On Windows, `py` is a small helper that finds them all: `py --list` shows them, and `py -3.14 card.py` picks one. On a Mac or Linux, the command is often called `python3`.
[de]
Unter Windows findet der kleine Helfer `py` sie alle: `py --list` zeigt sie an, und `py -3.14 card.py` wählt eines aus. Auf dem Mac und unter Linux heißt der Befehl oft `python3`.
