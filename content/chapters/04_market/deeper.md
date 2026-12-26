# modules
## why
[en] Nobody builds a hammer before hanging up a picture. For dates, chance, maths and hundreds of other things, somebody has already written good tools. You only have to fetch them.
[de] Niemand baut erst einen Hammer, um ein Bild aufzuhängen. Für Datum, Zufall, Mathematik und hundert andere Dinge hat schon jemand gute Werkzeuge geschrieben. Du musst sie nur holen.
## lines
```py
import math
from math import floor
radius = 2
area = math.pi * radius ** 2
print(round(area, 1))
print(floor(area))
```
[en]
- Fetch the whole toolbox. Its name is now `math`.
- Fetch a single tool. It is called just `floor`.
- A round table with a radius of 2.
- `math.pi` means: the `pi` that lies in the box `math`.
- The area with one decimal place.
- `floor` needs no dot, because it was fetched by name.
[de]
- Hol die ganze Werkzeugkiste. Sie heißt jetzt `math`.
- Hol ein einzelnes Werkzeug. Es heißt einfach `floor`.
- Ein runder Tisch mit dem Radius 2.
- `math.pi` heißt: das `pi`, das in der Kiste `math` liegt.
- Die Fläche mit einer Nachkommastelle.
- `floor` braucht keinen Punkt, weil es mit Namen geholt wurde.
## mistakes
[en] **The import is missing.** Python does not know the box yet.
[de] **Das import fehlt.** Python kennt die Kiste noch nicht.
```py error
print(math.sqrt(9))
```
[en] Newer versions of Python even ask whether you forgot the import.
[de] Neuere Python-Versionen fragen sogar, ob du das import vergessen hast.
---
[en] **The wrong way to call it.** After `import math` you need the dot. After `from math import sqrt` you must not write it.
[de] **Der falsche Aufruf.** Nach `import math` brauchst du den Punkt. Nach `from math import sqrt` darfst du ihn nicht schreiben.
```py error
import math
print(sqrt(9))
```
## turn
[en] Read a number and print its square root. Use `math.sqrt`. For 49 the program prints 7.0.
[de] Lies eine Zahl ein und gib ihre Quadratwurzel aus. Nimm `math.sqrt`. Bei 49 kommt 7.0.
```py starter

number = int(input())

```
```py solution input=49 input=2 needs=math.sqrt
import math
number = int(input())
print(math.sqrt(number))
```
## extra | Where do modules live? | Wo wohnen Module?
[en] A module is nothing secret: most of them are normal Python files on your computer. `__file__` tells you where. You may open and read them, but do not change them.
[de] Ein Modul ist nichts Geheimes: Die meisten sind ganz normale Python-Dateien auf deinem Computer. `__file__` verrät dir, wo. Du darfst sie öffnen und lesen, aber ändere sie nicht.
```py run
import random
print(random.__file__[-9:])
import this
```
[en] The second import is an Easter egg: a poem about good Python code. You can also give a long name a short one: `import statistics as st`.
[de] Das zweite import ist ein Osterei: ein Gedicht über guten Python-Code. Lange Namen kannst du auch abkürzen: `import statistics as st`.

# lists
## why
[en] Your shopping list has ten things on it. Ten variables `thing1` to `thing10` would be awful. A list keeps them all under one name, in order.
[de] Auf deinem Einkaufszettel stehen zehn Dinge. Zehn Variablen `thing1` bis `thing10` wären furchtbar. Eine Liste hält alle unter einem Namen fest, der Reihe nach.
## lines
```py
queue = ["Ann", "Ben", "Cem"]
print(queue[0])
print(queue[-1])
queue[1] = "Bea"
print(queue, len(queue))
```
[en]
- Three names in one list. Their numbers are 0, 1 and 2.
- Number 0 is the first one.
- Number -1 is the last one, no matter how long the list is.
- Place 1 gets a new value. The others stay.
- `len()` counts the elements: 3. The last index is always one less.
[de]
- Drei Namen in einer Liste. Ihre Nummern sind 0, 1 und 2.
- Nummer 0 ist der erste.
- Nummer -1 ist der letzte, egal wie lang die Liste ist.
- Platz 1 bekommt einen neuen Wert. Die anderen bleiben.
- `len()` zählt die Elemente: 3. Der letzte Index ist immer eins kleiner.
## mistakes
[en] **One too far.** A list with 3 elements ends at index 2, because counting starts at 0.
[de] **Eins zu weit.** Eine Liste mit 3 Elementen endet bei Index 2, denn gezählt wird ab 0.
```py error
queue = ["Ann", "Ben", "Cem"]
print(queue[len(queue)])
```
[en] For the last one, write `queue[-1]`.
[de] Für den letzten schreib `queue[-1]`.
---
[en] **A text as an index.** Places have numbers. `input()` gives you a text, so convert it first.
[de] **Ein Text als Index.** Plätze haben Nummern. `input()` liefert einen Text, also wandle ihn erst um.
```py error input=1
queue = ["Ann", "Ben", "Cem"]
place = input("Which? ")
print(queue[place])
```
## turn
[en] Print the first and the last fruit in one line. It has to work for longer lists, too, so use `-1`.
[de] Gib die erste und die letzte Frucht in einer Zeile aus. Das soll auch bei längeren Listen klappen, also nimm `-1`.
```py starter
fruits = ["fig", "kiwi", "lime", "plum"]

```
```py solution needs=[-1]
fruits = ["fig", "kiwi", "lime", "plum"]
print(fruits[0], fruits[-1])
```
## extra | Why start at 0? | Warum bei 0 anfangen?
[en] Think of the index as a distance: how many steps is the element away from the start? The first one is 0 steps away. For the computer this is practical: it knows where the list begins in memory and adds the distance.

It also makes borders simple. The numbers 0 up to, but not including, `len(list)` are exactly the valid places.
[de] Stell dir den Index als Abstand vor: Wie viele Schritte ist das Element vom Anfang entfernt? Beim ersten sind es 0 Schritte. Für den Computer ist das praktisch: Er weiß, wo die Liste im Speicher beginnt, und zählt den Abstand dazu.

Auch Grenzen werden dadurch einfach. Die Zahlen von 0 bis vor `len(list)` sind genau die gültigen Plätze.
```py run
mixed = [1, "two", 3.0, True, ["a", "b"]]
print(len(mixed), mixed[4][1])
```
[en] A list may even mix types and contain other lists.
[de] Eine Liste darf sogar Typen mischen und andere Listen enthalten.

# change
## why
[en] A queue gets longer and shorter, a basket fills and empties. Lists live: you can add, insert and take away while the program is running.
[de] Eine Schlange wird länger und kürzer, ein Korb füllt und leert sich. Listen leben: Du kannst anhängen, einfügen und wegnehmen, während das Programm läuft.
## lines
```py
basket = ["egg"]
basket.append("tea")
basket.insert(0, "bread")
last = basket.pop()
basket.remove("egg")
print(basket, last, "egg" in basket)
```
[en]
- One egg in the basket.
- `append` puts the tea at the end.
- `insert(0, ...)` puts the bread at the very front. Everything else moves back.
- `pop` takes out the last element and hands it to you.
- `remove` looks for the value and throws it out.
- What is left, what was taken out, and a check with `in`.
[de]
- Ein Ei im Korb.
- `append` legt den Tee ans Ende.
- `insert(0, ...)` legt das Brot ganz nach vorn. Alles andere rückt nach hinten.
- `pop` nimmt das letzte Element heraus und gibt es dir.
- `remove` sucht den Wert und wirft ihn hinaus.
- Was übrig ist, was entnommen wurde, und eine Prüfung mit `in`.
## mistakes
[en] **Storing the result of append.** `append` changes the list and gives back nothing, that is `None`.
[de] **Das Ergebnis von append speichern.** `append` ändert die Liste und gibt nichts zurück, also `None`.
```py error
basket = ["egg"]
basket = basket.append("tea")
print(basket)
basket.append("milk")
```
[en] The list is lost. Just write `basket.append("tea")`.
[de] Die Liste ist weg. Schreib einfach `basket.append("tea")`.
---
[en] **Removing something that is not there.** Ask with `in` first.
[de] **Etwas entfernen, das nicht da ist.** Frag vorher mit `in`.
```py error
basket = ["egg"]
basket.remove("tea")
```
## turn
[en] Ben leaves the queue, and Dora comes to the end. Use `remove` and `append`.
[de] Ben verlässt die Schlange, und Dora stellt sich hinten an. Nimm `remove` und `append`.
```py starter
queue = ["Ann", "Ben", "Cem"]

print(queue)
```
```py solution needs=remove,append
queue = ["Ann", "Ben", "Cem"]
queue.remove("Ben")
queue.append("Dora")
print(queue)
```
## extra | append or extend? | append oder extend?
[en] What if you want to add several things? `append` puts the whole list in as **one** element. `extend` adds them one by one, and so does `+=`.
[de] Und wenn du mehrere Dinge hinzufügen willst? `append` legt die ganze Liste als **ein** Element hinein. `extend` fügt sie einzeln an, und `+=` auch.
```py run
a = [1]
a.append([2, 3])
b = [1]
b.extend([2, 3])
print(a, len(a))
print(b, len(b))
```
[en] `pop(0)` takes the first element. In a very long list this is slow, because all the others have to move up. For real queues there is `deque`, and you will meet it later.
[de] `pop(0)` nimmt das erste Element. Bei sehr langen Listen ist das langsam, weil alle anderen aufrücken müssen. Für echte Schlangen gibt es `deque`, das triffst du später.

# strings
## why
[en] People type names with spaces, in capitals or in small letters. Before a program can work with a text, it often has to be cleaned up, cut apart or searched.
[de] Menschen tippen Namen mit Leerzeichen, groß oder klein. Bevor ein Programm mit einem Text arbeiten kann, muss es ihn oft säubern, zerlegen oder durchsuchen.
## lines
```py
line = "  Fig, kiwi "
clean = line.strip().lower()
parts = clean.split(", ")
print(parts)
print(" + ".join(parts))
print(clean[0], line[0] == " ")
```
[en]
- A line as people type it, with spaces around it.
- `strip()` cuts the spaces off both ends, then `lower()` makes small letters.
- `split(", ")` cuts wherever comma and space stand. The result is a list.
- Two parts.
- `join` is the opposite. The text before the dot is the glue.
- The new text begins with `f`. The old one never changed.
[de]
- Eine Zeile, wie Menschen sie tippen, mit Leerzeichen drumherum.
- `strip()` schneidet die Leerzeichen an beiden Enden ab, dann macht `lower()` alles klein.
- `split(", ")` schneidet überall, wo Komma und Leerzeichen stehen. Das Ergebnis ist eine Liste.
- Zwei Teile.
- `join` ist das Gegenteil. Der Text vor dem Punkt ist der Klebstoff.
- Der neue Text beginnt mit `f`. Der alte hat sich nie verändert.
## mistakes
[en] **The new text is not kept.** Methods of a text never change it.
[de] **Der neue Text wird nicht behalten.** Methoden eines Textes ändern ihn nie.
```py run
name = "mia"
name.upper()
print(name)
name = name.upper()
print(name)
```
---
[en] **join with numbers.** It only glues texts together.
[de] **join mit Zahlen.** Es klebt nur Texte zusammen.
```py error
print("-".join([1, 2, 3]))
```
[en] Turn each number into a text with `str()` first.
[de] Mach aus jeder Zahl vorher mit `str()` einen Text.
## turn
[en] Read a line with three words. Print the words in capital letters, joined by `/`. For `red green blue` print `RED/GREEN/BLUE`.
[de] Lies eine Zeile mit drei Wörtern ein. Gib die Wörter in Großbuchstaben aus, verbunden mit `/`. Aus `red green blue` wird `RED/GREEN/BLUE`.
```py starter
line = input()

```
```py solution input=red+green+blue input=a+b+c needs=join
line = input()
print("/".join(line.upper().split()))
```
## extra | Immutable | Unveränderlich
[en] Texts cannot be changed. That sounds like a disadvantage, but it gives safety: if you hand a text to another part of the program, nobody can secretly change it.

A chain of methods is read from left to right. Each one works with the result of the one before.
[de] Texte lassen sich nicht ändern. Das klingt nach einem Nachteil, gibt aber Sicherheit: Wenn du einen Text an einen anderen Teil des Programms weitergibst, kann ihn dort niemand heimlich ändern.

Eine Kette von Methoden liest du von links nach rechts. Jede arbeitet mit dem Ergebnis der vorherigen.
```py run
text = " A--B "
print(text.strip().replace("--", "+").lower().center(9, "."))
```

# slicing
## why
[en] The first three winners, the last four digits of a card, every second page: often you need only a piece. Slicing cuts it out in one step.
[de] Die ersten drei Gewinner, die letzten vier Ziffern einer Karte, jede zweite Seite: Oft brauchst du nur ein Stück. Slicing schneidet es in einem Schritt heraus.
## lines
```py
days = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
print(days[:5])
print(days[5:])
print(days[1:4])
print(days[-2:])
print(days[::3])
```
[en]
- Seven days, places 0 to 6.
- From the start up to, but not including, place 5: the school days.
- From place 5 to the end: the weekend. No day is missing and none appears twice.
- Places 1, 2 and 3. The length is 4 minus 1.
- The last two, counted from the end.
- Every third day: places 0, 3 and 6.
[de]
- Sieben Tage, Plätze 0 bis 6.
- Vom Anfang bis vor Platz 5: die Schultage.
- Von Platz 5 bis zum Ende: das Wochenende. Kein Tag fehlt, und keiner kommt doppelt.
- Die Plätze 1, 2 und 3. Die Länge ist 4 minus 1.
- Die letzten zwei, vom Ende gezählt.
- Jeder dritte Tag: die Plätze 0, 3 und 6.
## mistakes
[en] **The end is not included.** `[1:3]` gives two elements, not three.
[de] **Das Ende zählt nicht mit.** `[1:3]` liefert zwei Elemente, nicht drei.
```py run
letters = "abcde"
print(letters[1:3])
print(letters[1:4])
```
---
[en] **A comma instead of a colon.** `[1, 3]` is no slice.
[de] **Ein Komma statt Doppelpunkt.** `[1, 3]` ist kein Slice.
```py error
letters = ["a", "b", "c", "d"]
print(letters[1, 3])
```
## turn
[en] Read a card number. Print only the last four characters. Then print the whole number backwards.
[de] Lies eine Kartennummer ein. Gib nur die letzten vier Zeichen aus. Gib danach die ganze Nummer rückwärts aus.
```py starter
number = input()

```
```py solution input=12345678 input=9004711 needs=[-4:],[::-1]
number = input()
print(number[-4:])
print(number[::-1])
```
## extra | Cuts between the elements | Schnitte zwischen den Elementen
[en] Imagine that the numbers of a slice do not stand on the elements but **between** them, like cuts in a cake. Cut 0 is before the first piece, cut 1 behind it. `[1:3]` then means: everything between cut 1 and cut 3.
[de] Stell dir vor, die Zahlen eines Slice stehen nicht auf den Elementen, sondern **dazwischen**, wie Schnitte in einem Kuchen. Schnitt 0 liegt vor dem ersten Stück, Schnitt 1 dahinter. `[1:3]` heißt dann: alles zwischen Schnitt 1 und Schnitt 3.
```py run
word = "cake"
print(word[:2] + word[2:] == word)
numbers = [1, 2, 3, 4]
numbers[1:3] = [9]
print(numbers)
```
[en] With a list you can even replace a slice. It may become longer or shorter.
[de] Bei einer Liste kannst du einen Slice sogar ersetzen. Sie darf dabei länger oder kürzer werden.

# lookup
## why
[en] Even people who have written Python for twenty years look things up every day. It is no weakness: knowing **where** something is written is more useful than learning everything by heart.
[de] Auch wer seit zwanzig Jahren Python schreibt, schlägt jeden Tag etwas nach. Das ist keine Schwäche: Zu wissen, **wo** etwas steht, nützt mehr, als alles auswendig zu können.
## lines
```py
word = "market"
print("count" in dir(word))
print(word.count("a"))
help(word.count)
```
[en]
- A text to try things with.
- `dir()` lists all methods of a value. `count` is one of them.
- Now try it: how often does `a` appear?
- `help()` explains a method. It shows what you may put into the brackets, and what comes back.
[de]
- Ein Text zum Ausprobieren.
- `dir()` listet alle Methoden eines Wertes auf. `count` ist dabei.
- Jetzt ausprobieren: Wie oft kommt `a` vor?
- `help()` erklärt eine Methode. Es zeigt, was in die Klammern darf und was zurückkommt.
## mistakes
[en] **Calling the function inside help.** `help(len())` first tries to run `len` without anything.
[de] **Die Funktion in help aufrufen.** `help(len())` versucht erst, `len` ohne Inhalt auszuführen.
```py error
help(len())
```
[en] Give `help` only the name, without brackets: `help(len)`.
[de] Gib `help` nur den Namen, ohne Klammern: `help(len)`.
---
[en] **Copying without understanding.** Code from the internet can be old, wrong or meant for something else. Run a small example first and change one thing. If you can say beforehand what will happen, you have understood it.
[de] **Kopieren, ohne zu verstehen.** Code aus dem Internet kann alt, falsch oder für etwas anderes gedacht sein. Probiere erst ein kleines Beispiel und ändere eine Sache. Wenn du vorher sagen kannst, was passiert, hast du es verstanden.
## turn
[en] Texts have a method `title()`. Find out what it does by trying it: print `line.title()`.
[de] Texte haben eine Methode `title()`. Finde durch Ausprobieren heraus, was sie tut: Gib `line.title()` aus.
```py starter
line = "the old market"

```
```py solution needs=title
line = "the old market"
print(line.title())
```
## extra | Reading a signature | Eine Signatur lesen
[en] The line with the brackets in a help text is called the **signature**. For `print` it looks like this:
[de] Die Zeile mit den Klammern im Hilfetext heißt **Signatur**. Bei `print` sieht sie so aus:
```py show
print(*args, sep=' ', end='\n', file=None, flush=False)
```
[en]
- `*args`: any number of values
- `sep=' '`: may be left out, then it is a space
- a `/` in a signature: what stands before it is given without a name

So the help tells you even the extras that you have never seen in an example.
[de]
- `*args`: beliebig viele Werte
- `sep=' '`: darf fehlen, dann ist es ein Leerzeichen
- ein `/` in einer Signatur: Was davor steht, wird ohne Namen angegeben

Die Hilfe verrät dir also auch die Extras, die du noch in keinem Beispiel gesehen hast.
