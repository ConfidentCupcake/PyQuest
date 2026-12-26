# idea
## why
[en] How can a computer understand a sentence like `2 * (x + 10)`? The same way as you do: first you recognise the words, then how they belong together, and only then what they mean.
[de] Wie kann ein Computer einen Satz wie `2 * (x + 10)` verstehen? So wie du: Erst erkennst du die Wörter, dann, wie sie zusammengehören, und erst dann, was sie bedeuten.
## lines
```py
text = "price = 2 * 10"
words = text.split()
kinds = []
for word in words:
    if word.isdigit():
        kinds.append("NUMBER")
    elif word.isidentifier():
        kinds.append("NAME")
    else:
        kinds.append("SIGN")
print(list(zip(words, kinds)))
```
[en]
- For the computer, just a row of 14 characters.
- The simplest lexer in the world: cut at the spaces.
- Here we collect what each word is.
- One word after the other.
- Only digits?
- Then it is a number.
- Could it be the name of a variable?
- Then it is a name.
- Everything else
- is a sign here.
- Each word with its kind: these are tokens.
[de]
- Für den Computer nur eine Reihe von 14 Zeichen.
- Der einfachste Lexer der Welt: an den Leerzeichen schneiden.
- Hier sammeln wir, was jedes Wort ist.
- Ein Wort nach dem anderen.
- Nur Ziffern?
- Dann ist es eine Zahl.
- Könnte es der Name einer Variablen sein?
- Dann ist es ein Name.
- Alles andere
- ist hier ein Zeichen.
- Jedes Wort mit seiner Art: Das sind Tokens.
## mistakes
[en] **Relying on spaces.** Nobody has to write any, and then `split` finds only one word.
[de] **Sich auf Leerzeichen verlassen.** Niemand muss welche schreiben, und dann findet `split` nur ein Wort.
```py run
print("2*(x+10)".split())
print("2 * ( x + 10 )".split())
```
[en] That is why a real lexer looks at every single character. You will write one in this chapter.
[de] Darum schaut ein echter Lexer jedes einzelne Zeichen an. So einen schreibst du in diesem Kapitel.
## turn
[en] Print the kind of every word: `NUMBER` if it consists of digits, otherwise `OTHER`. One per line.
[de] Gib die Art jedes Wortes aus: `NUMBER`, wenn es aus Ziffern besteht, sonst `OTHER`. Eine pro Zeile.
```py starter
text = "12 + x * 7"

```
```py solution needs=isdigit
text = "12 + x * 7"
for word in text.split():
    print("NUMBER" if word.isdigit() else "OTHER")
```
## extra | What does Python do with it? | Was macht Python daraus?
[en] You can watch Python at each of these steps. The module `ast` shows the structure, `dis` shows the small commands that are run in the end, the **bytecode**.
[de] Du kannst Python bei jedem dieser Schritte zusehen. Das Modul `ast` zeigt den Aufbau, `dis` die kleinen Befehle, die am Ende ausgeführt werden, den **Bytecode**.
```py run
import ast
import dis

tree = ast.parse("2 * x", mode="eval")
print(ast.dump(tree.body))
print([step.opname for step in dis.get_instructions("2 * x")][-3:])
```
[en] The files in the folders `__pycache__` contain exactly this bytecode. So Python does not have to translate your modules again each time.
[de] Die Dateien in den Ordnern `__pycache__` enthalten genau diesen Bytecode. So muss Python deine Module nicht jedes Mal neu übersetzen.

# token
## why
[en] In a printing shop, every letter lies in its own compartment, with a label. A token is such a labelled piece: what is it, what is written on it, where was it?
[de] In einer Druckerei liegt jeder Buchstabe in seinem eigenen Fach, mit einem Schild. Ein Token ist so ein beschriftetes Stück: Was ist es, was steht darauf, wo stand es?
## lines
```py
from dataclasses import dataclass

@dataclass
class Token:
    kind: str
    text: str
    position: int

code = "ab + 7"
token = Token("NUMBER", code[5], 5)
print(token)
print(code)
print(" " * token.position + "^", token.kind)
```
[en]
- Data classes save us the `__init__`.
- One decorator, and the class is complete.
- A small box for three values.
- What is it? For simplicity a text here, in your project an `Enum`.
- What exactly was written there?
- Where did it begin, counted from 0?
- The program that is to be cut up.
- The digit stands at place 5.
- The readable output comes for free.
- First show the line,
- then move an arrow under the right place with spaces.
[de]
- Datenklassen ersparen uns das `__init__`.
- Ein Dekorator, und die Klasse ist vollständig.
- Eine kleine Schachtel für drei Werte.
- Was ist es? Hier zur Vereinfachung ein Text, in deinem Projekt ein `Enum`.
- Was stand dort genau?
- Wo begann es, von 0 an gezählt?
- Das Programm, das zerlegt wird.
- Die Ziffer steht an Stelle 5.
- Die lesbare Ausgabe gibt es gratis dazu.
- Erst die Zeile zeigen,
- dann mit Leerzeichen einen Pfeil unter die richtige Stelle rücken.
## mistakes
[en] **Turning the text into a number too early.** If you store `int(text)`, you no longer know what was there: `007` and `7` look the same, and the length is wrong for the arrow. Convert it only in the parser.
[de] **Den Text zu früh in eine Zahl umwandeln.** Speicherst du `int(text)`, weißt du nicht mehr, was dort stand: `007` und `7` sehen gleich aus, und für den Pfeil stimmt die Länge nicht. Wandle erst im Parser um.
```py run
print(len("007"), len(str(int("007"))))
```
## turn
[en] Add a method `end()` to `Token`. It returns the position directly behind the token.
[de] Ergänze bei `Token` eine Methode `end()`. Sie liefert die Position direkt hinter dem Token.
```py starter
from dataclasses import dataclass

@dataclass
class Token:
    text: str
    position: int


print(Token("price", 0).end())
print(Token("42", 8).end())
```
```py solution needs=def+end
from dataclasses import dataclass

@dataclass
class Token:
    text: str
    position: int

    def end(self):
        return self.position + len(self.text)

print(Token("price", 0).end())
print(Token("42", 8).end())
```
## extra | Named tuples | Benannte Tupel
[en] There is another way to build such small boxes: `NamedTuple`. It is a tuple whose places have names. You can unpack it, and it cannot be changed.
[de] Es gibt noch einen Weg, solche kleinen Schachteln zu bauen: `NamedTuple`. Das ist ein Tupel, dessen Plätze Namen haben. Man kann es auspacken, und es lässt sich nicht ändern.
```py run
from typing import NamedTuple

class Token(NamedTuple):
    kind: str
    text: str

token = Token("NAME", "x")
kind, text = token
print(token.kind, text, token == ("NAME", "x"))
```
[en] For fixed little values it is a good choice. If it needs methods, default lists or changeable values, take the data class. Python's own lexer uses a named tuple.
[de] Für kleine, feste Werte ist es eine gute Wahl. Braucht es Methoden, Listen als Standardwert oder veränderliche Werte, nimm die Datenklasse. Pythons eigener Lexer benutzt ein benanntes Tupel.

# byhand
## why
[en] When you read aloud, your finger moves along the line. At a space you know: the word is finished. A lexer by hand does exactly this, and its finger is a number, the position.
[de] Beim Vorlesen wandert dein Finger die Zeile entlang. Bei einem Leerzeichen weißt du: Das Wort ist zu Ende. Genau das macht ein Lexer von Hand, und sein Finger ist eine Zahl, die Position.
## lines
```py
def number_at(text, place):
    start = place
    while place < len(text) and text[place].isdigit():
        place += 1
    return text[start:place], place

text = "x=345+1"
number, place = number_at(text, 2)
print(number, place)
print(text[place])
```
[en]
- The finger points at the first digit.
- Remember where the number begins.
- First check whether there is still any text, then look at the character.
- The finger moves on by one.
- The piece in between, and where to go on.
- A program without spaces.
- At place 2 there is a digit.
- The number is read completely, and the finger is behind it.
- So the next character is the plus.
[de]
- Der Finger zeigt auf die erste Ziffer.
- Merken, wo die Zahl beginnt.
- Erst prüfen, ob noch Text da ist, dann das Zeichen ansehen.
- Der Finger rückt eins weiter.
- Das Stück dazwischen und wo es weitergeht.
- Ein Programm ohne Leerzeichen.
- An Stelle 2 steht eine Ziffer.
- Die Zahl ist ganz gelesen, und der Finger steht dahinter.
- Das nächste Zeichen ist also das Plus.
## mistakes
[en] **The conditions in the wrong order.** At the end of the text, Python looks at the character first and crashes. `and` stops at the first false part, so the check of the length has to come first.
[de] **Die Bedingungen in falscher Reihenfolge.** Am Ende des Textes schaut Python zuerst das Zeichen an und stürzt ab. `and` hört beim ersten falschen Teil auf, also muss die Längenprüfung zuerst kommen.
```py error
text, position = "42", 0
while text[position].isdigit() and position < len(text):
    position += 1
```
---
[en] **The finger stands still.** If no branch increases `position`, the loop runs forever. Every way through the loop has to eat at least one character.
[de] **Der Finger bleibt stehen.** Erhöht kein Zweig `position`, läuft die Schleife ewig. Jeder Weg durch die Schleife muss mindestens ein Zeichen verbrauchen.
## turn
[en] Write `word_at(text, position)`: it returns all letters from this position on, up to the first character that is no letter.
[de] Schreib `word_at(text, position)`: Es liefert alle Buchstaben ab dieser Stelle, bis zum ersten Zeichen, das kein Buchstabe ist.
```py starter
def word_at(text, position):


print(word_at("print(x)", 0))
print(word_at("2+abc", 2))
```
```py solution needs=isalpha
def word_at(text, position):
    start = position
    while position < len(text) and text[position].isalpha():
        position += 1
    return text[start:position]

print(word_at("print(x)", 0))
print(word_at("2+abc", 2))
```
## extra | Texts in quotes | Texte in Anführungszeichen
[en] The most interesting token is a text. Between the quotes, everything is allowed: spaces, digits, signs. The lexer has to change its behaviour until the closing quote comes.
[de] Das spannendste Token ist ein Text. Zwischen den Anführungszeichen ist alles erlaubt: Leerzeichen, Ziffern, Zeichen. Der Lexer muss sein Verhalten ändern, bis das schließende Zeichen kommt.
```py run
def text_at(code, position):
    end = code.find('"', position + 1)
    if end == -1:
        raise ValueError(f"text from {position} never ends")
    return code[position : end + 1]

print(text_at('say "2 + 2" now', 4))
try:
    text_at('say "oops', 4)
except ValueError as error:
    print(error)
```
[en] You know this message from Python itself: "unterminated string literal".
[de] Diese Meldung kennst du von Python selbst: "unterminated string literal".

# regex2
## why
[en] The lexer by hand needs ten lines for each kind of token. With named groups, one line per kind is enough: the pattern describes what a token looks like, and `re` does the searching.
[de] Der Lexer von Hand braucht zehn Zeilen für jede Art von Token. Mit benannten Gruppen genügt eine Zeile pro Art: Das Muster beschreibt, wie ein Token aussieht, und das Suchen erledigt `re`.
## lines
```py
import re

KINDS = [
    ("number", r"\d+"),
    ("name", r"[a-z]+"),
    ("sign", r"[-+*/=]"),
]
PATTERN = "|".join(f"(?P<{k}>{p})" for k, p in KINDS)
print(PATTERN[:30])
for match in re.finditer(PATTERN, "x=10"):
    print(match.lastgroup, match.group())
```
[en]
- The module for patterns.
- A table: one line per kind of token.
- One or more digits.
- One or more small letters.
- One of these signs. The minus stands in front, otherwise it would mean "from ... to".
- A further kind would be just one more line.
- Out of each line comes a named group, with "or" in between.
- This is what the beginning looks like.
- One match after the other.
- `lastgroup` tells the kind, `group()` the text.
[de]
- Das Modul für Muster.
- Eine Tabelle: eine Zeile pro Art von Token.
- Eine oder mehr Ziffern.
- Ein oder mehr Kleinbuchstaben.
- Eines dieser Zeichen. Das Minus steht vorn, sonst hieße es "von ... bis".
- Eine weitere Art wäre nur eine Zeile mehr.
- Aus jeder Zeile wird eine benannte Gruppe, mit "oder" dazwischen.
- So sieht der Anfang aus.
- Ein Treffer nach dem anderen.
- `lastgroup` nennt die Art, `group()` den Text.
## mistakes
[en] **An unescaped sign.** `+` alone means "repeat the thing before", and before it there is nothing.
[de] **Ein Zeichen ohne Backslash.** `+` allein heißt "wiederhole das davor", und davor steht nichts.
```py error
import re
re.compile(r"+|-")
```
[en] Write `\+` or `[+-]`. If a text comes from a variable, `re.escape(text)` does it for you.
[de] Schreib `\+` oder `[+-]`. Kommt der Text aus einer Variablen, erledigt das `re.escape(text)`.
---
[en] **The short one before the long one.** With `<|<=`, the `<=` can never win.
[de] **Das Kurze vor dem Langen.** Bei `<|<=` kann `<=` nie gewinnen.
```py run
import re
print(re.findall(r"<|<=", "a <= b"), re.findall(r"<=|<", "a <= b"))
```
## turn
[en] Complete the pattern, so that numbers and words are found. The output should be `number 12` and `word tea`, one per line.
[de] Vervollständige das Muster, damit Zahlen und Wörter gefunden werden. Ausgabe: `number 12` und `word tea`, je eine Zeile.
```py starter
import re

PATTERN = r"(?P<number>\d+)"

for match in re.finditer(PATTERN, "12 tea"):
    print(match.lastgroup, match.group())
```
```py solution needs=?P<word>
import re

PATTERN = r"(?P<number>\d+)|(?P<word>[a-z]+)"

for match in re.finditer(PATTERN, "12 tea"):
    print(match.lastgroup, match.group())
```
## extra | Readable patterns | Lesbare Muster
[en] With `re.VERBOSE`, spaces and line breaks in the pattern do not count, and comments are allowed. That turns a riddle into something you still understand next year.
[de] Mit `re.VERBOSE` zählen Leerzeichen und Zeilenumbrüche im Muster nicht, und Kommentare sind erlaubt. So wird aus einem Rätsel etwas, das du auch nächstes Jahr noch verstehst.
```py run
import re

NUMBER = re.compile(r"""
    \d+          # digits
    (?:\.\d+)?   # maybe a dot and more digits
""", re.VERBOSE)
print(NUMBER.findall("3 4.5 100"))
```
[en] Not everything can be done with a pattern, by the way. Brackets within brackets of any depth are beyond it. For those you need a parser, and that is the next chapter.
[de] Übrigens geht mit einem Muster nicht alles. Klammern in Klammern beliebiger Tiefe schafft es nicht. Dafür braucht es einen Parser, und das ist das nächste Kapitel.

# errors
## why
[en] "Something is wrong" helps nobody. "Unexpected `$` at place 11", with an arrow below it, helps at once. You know from your own experience how much a good message is worth.
[de] "Irgendetwas stimmt nicht" hilft niemandem. "Unerwartetes `$` an Stelle 11", mit einem Pfeil darunter, hilft sofort. Du weißt aus eigener Erfahrung, wie viel eine gute Meldung wert ist.
## lines
```py
def point(text, position, message):
    before = text[:position]
    row = before.count("\n") + 1
    column = position - (before.rfind("\n") + 1)
    line = text.splitlines()[row - 1]
    print(f"line {row}: {message}")
    print(line)
    print(" " * column + "^")

point("ink = 1\npa$per = 2", 10, "unexpected '$'")
```
[en]
- Out of a bare position, make a message for people.
- Everything before the error.
- Each line break before it means one row more. People count from 1.
- Where did this row begin? `rfind` finds the last line break, or gives -1.
- Only the row with the error is shown.
- First say what is wrong and where.
- Then the row itself.
- And the arrow, moved to the right by spaces.
- The error is in the second row, at its third character.
[de]
- Aus einer bloßen Position eine Meldung für Menschen machen.
- Alles vor dem Fehler.
- Jeder Zeilenumbruch davor bedeutet eine Zeile mehr. Menschen zählen ab 1.
- Wo begann diese Zeile? `rfind` findet den letzten Zeilenumbruch oder liefert -1.
- Nur die Zeile mit dem Fehler wird gezeigt.
- Erst sagen, was wo falsch ist.
- Dann die Zeile selbst.
- Und der Pfeil, mit Leerzeichen nach rechts gerückt.
- Der Fehler steckt in der zweiten Zeile, beim dritten Zeichen.
## mistakes
[en] **Not noticing the gap.** `finditer` jumps over whatever it does not know.
[de] **Die Lücke nicht bemerken.** `finditer` springt über alles, was es nicht kennt.
```py run
import re
print([m.group() for m in re.finditer(r"\d+", "2 $ 3")])
```
---
[en] **An empty match.** A pattern such as `\d*` also fits "nothing". Then `match.end()` is the old position, and your loop runs forever. Every token needs at least one character, so use `+`.
[de] **Ein leerer Treffer.** Ein Muster wie `\d*` passt auch auf "nichts". Dann ist `match.end()` die alte Position, und deine Schleife läuft ewig. Jedes Token braucht mindestens ein Zeichen, also nimm `+`.
```py run
import re
match = re.compile(r"\d*").match("abc", 0)
print(repr(match.group()), match.end())
```
## turn
[en] Write `check(text)`: for the first character that is neither a digit nor a space, raise a `ValueError` with the text `unexpected ? at 3` (with the right character and place).
[de] Schreib `check(text)`: Beim ersten Zeichen, das weder Ziffer noch Leerzeichen ist, löse einen `ValueError` mit dem Text `unexpected ? at 3` aus (mit richtigem Zeichen und richtiger Stelle).
```py starter
def check(text):

    return "ok"

print(check("1 2 3"))
try:
    check("1 2 x 3")
except ValueError as error:
    print(error)
```
```py solution needs=raise
def check(text):
    for place, char in enumerate(text):
        if not char.isdigit() and char != " ":
            raise ValueError(f"unexpected {char} at {place}")
    return "ok"

print(check("1 2 3"))
try:
    check("1 2 x 3")
except ValueError as error:
    print(error)
```
## extra | More than one error | Mehr als ein Fehler
[en] Stopping at the first error is simple. A friendly tool collects them, skips the bad character and goes on. Then you can repair everything in one go.
[de] Beim ersten Fehler anzuhalten ist einfach. Ein freundliches Werkzeug sammelt sie, überspringt das falsche Zeichen und macht weiter. Dann kannst du alles auf einmal verbessern.
```py run
import re

def lex(text):
    tokens, errors, position = [], [], 0
    while position < len(text):
        match = re.compile(r"\s+|\w+").match(text, position)
        if match is None:
            errors.append((position, text[position]))
            position += 1
            continue
        if match.group().strip():
            tokens.append(match.group())
        position = match.end()
    return tokens, errors

print(lex("ink $ and ? paper"))
```
