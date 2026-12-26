# noeval
## why
[en] You let somebody into your house to repair the clock. That does not mean they may open every drawer. `eval()` gives strangers the key to the whole house. Your calculator should only let them get to the clock.
[de] Du lässt jemanden ins Haus, um die Uhr zu reparieren. Das heißt nicht, dass jede Schublade offen steht. `eval()` gibt Fremden den Schlüssel zum ganzen Haus. Dein Rechner soll sie nur an die Uhr lassen.
## lines
```py
import ast

secret = "gold under the clock"
print(eval("2 + 3"))
print(eval("secret.upper()"))
print(ast.literal_eval("[1, (2, 'x')]"))
try:
    ast.literal_eval("secret")
except ValueError:
    print("refused")
```
[en]
- The module that reads Python code without running it.
- A variable of your program.
- It looks harmless.
- But the text can reach everything that your program knows.
- `literal_eval` builds only values: numbers, texts, lists and the like.
- Now try the same with the secret.
- A name is no value.
- So it is refused.
- Exactly what we want.
[de]
- Das Modul, das Python-Code liest, ohne ihn auszuführen.
- Eine Variable deines Programms.
- Sieht harmlos aus.
- Aber der Text kommt an alles heran, was dein Programm kennt.
- `literal_eval` baut nur Werte: Zahlen, Texte, Listen und Ähnliches.
- Jetzt dasselbe mit dem Geheimnis.
- Ein Name ist kein Wert.
- Also wird er abgelehnt.
- Genau das wollen wir.
## mistakes
[en] **Forbidding bad words.** Somebody will always find a word that is not on your list. This text contains neither `import` nor `os` nor `open`:
[de] **Böse Wörter verbieten.** Irgendjemand findet immer ein Wort, das nicht auf deiner Liste steht. Dieser Text enthält weder `import` noch `os` noch `open`:
```py run
text = "().__class__.__base__.__name__"
bad = ["import", "os", "open"]
if not any(word in text for word in bad):
    print("allowed:", eval(text))
```
[en] Turn it round: say what is **allowed**, and refuse everything else. A grammar does exactly this.
[de] Dreh es um: Sag, was **erlaubt** ist, und lehne alles andere ab. Genau das tut eine Grammatik.
## turn
[en] Read a list written as a text, without `eval`, and print the sum of its numbers.
[de] Lies eine Liste, die als Text dasteht, ohne `eval` ein und gib die Summe ihrer Zahlen aus.
```py starter
import ast

text = "[4, 9, 2]"

```
```py solution needs=literal_eval
import ast

text = "[4, 9, 2]"
print(sum(ast.literal_eval(text)))
```
## extra | Never trust input | Eingaben nie vertrauen
[en] The rule behind it is one of the most important in the whole of IT: whatever comes from outside is **data**, never a command. You will meet it again:

- In the warehouse, somebody smuggles SQL into a search (SQL injection).
- On a website, somebody writes a program into a comment.
- `pickle.load` runs code from foreign files.

The solution is always similar: keep commands and data apart, and allow only what you know.
[de] Dahinter steckt eine der wichtigsten Regeln der ganzen Informatik: Was von außen kommt, sind **Daten**, nie ein Befehl. Du wirst ihr wieder begegnen:

- Im Lagerhaus schmuggelt jemand SQL in eine Suche (SQL Injection).
- Auf einer Website schreibt jemand ein Programm in einen Kommentar.
- `pickle.load` führt Code aus fremden Dateien aus.

Die Lösung ist immer ähnlich: Befehle und Daten trennen und nur erlauben, was du kennst.

# grammar
## why
[en] "The clock strikes three" is a sentence, "Three clock the strikes" is none, although the words are the same. A grammar decides which rows of words make sense, and which part belongs to which.
[de] "Die Uhr schlägt drei" ist ein Satz, "Drei Uhr die schlägt" ist keiner, obwohl die Wörter gleich sind. Eine Grammatik entscheidet, welche Wortreihen Sinn ergeben und welcher Teil wozu gehört.
## lines
```py show
time    =  hour ":" minute ( ":" second )?
hour    =  DIGIT DIGIT
minute  =  DIGIT DIGIT
second  =  DIGIT DIGIT
list    =  time ( "," time )*
```
[en]
- A time has an hour, a colon and a minute. The `?` means: the seconds may be missing.
- `DIGIT` in capitals is a finished token. It comes from the lexer.
- Each rule has a name that says what it means.
- Looks like `minute`, but has its own name because it means something else.
- The most common pattern of all: one, and then any number more with a separator in between.
[de]
- Eine Uhrzeit hat Stunde, Doppelpunkt und Minute. Das `?` heißt: Die Sekunden dürfen fehlen.
- `DIGIT` in Großbuchstaben ist ein fertiges Token. Es kommt vom Lexer.
- Jede Regel hat einen Namen, der sagt, was gemeint ist.
- Sieht aus wie `minute`, hat aber einen eigenen Namen, weil es etwas anderes bedeutet.
- Das häufigste Muster überhaupt: eins und dann beliebig viele weitere mit einem Trennzeichen dazwischen.
## mistakes
[en] **One rule for everything.** With `sum = NUMBER ( ("+" | "*") NUMBER )*`, all signs are equally strong, and `2 + 3 * 4` becomes 20.
[de] **Eine Regel für alles.** Bei `sum = NUMBER ( ("+" | "*") NUMBER )*` sind alle Zeichen gleich stark, und aus `2 + 3 * 4` wird 20.
```py run
value = 2
for sign, number in [("+", 3), ("*", 4)]:
    value = value + number if sign == "+" else value * number
print(value, 2 + 3 * 4)
```
---
[en] **A rule that begins with itself.** `sum = sum "+" NUMBER` is correct on paper. As a function, `sum()` would call itself at once, before a single token has been used up: `RecursionError`. So use a loop with `*` instead.
[de] **Eine Regel, die mit sich selbst beginnt.** `sum = sum "+" NUMBER` stimmt auf dem Papier. Als Funktion riefe `sum()` sich sofort selbst auf, bevor ein einziges Token verbraucht ist: `RecursionError`. Nimm stattdessen eine Schleife mit `*`.
## turn
[en] The rule is `list = NUMBER ("," NUMBER)*`. Write `valid(tokens)`: numbers at the even places, commas at the odd ones, and at the end a number.
[de] Die Regel ist `list = NUMBER ("," NUMBER)*`. Schreib `valid(tokens)`: Zahlen an den geraden Stellen, Kommas an den ungeraden, und am Ende eine Zahl.
```py starter
def valid(tokens):


print(valid(["1", ",", "2"]))
print(valid(["1", ","]), valid(["1", "2"]), valid(["7"]))
```
```py solution needs=return
def valid(tokens):
    if len(tokens) % 2 == 0:
        return False
    for place, token in enumerate(tokens):
        if place % 2 == 0 and not token.isdigit():
            return False
        if place % 2 == 1 and token != ",":
            return False
    return True

print(valid(["1", ",", "2"]))
print(valid(["1", ","]), valid(["1", "2"]), valid(["7"]))
```
## extra | Python has one, too | Python hat auch eine
[en] The grammar of Python is public. You find it in the documentation under "Full Grammar specification". A piece of it, slightly shortened:
[de] Die Grammatik von Python ist öffentlich. Du findest sie in der Dokumentation unter "Full Grammar specification". Ein Stück davon, etwas gekürzt:
```py show
while_stmt:
    | 'while' named_expression ':' block [else_block]
sum:
    | sum '+' term
    | sum '-' term
    | term
```
[en] Does that surprise you? `sum` really begins with itself here. Python's own tool for building parsers knows a trick for this. For a parser by hand, the loop stays the right way.
[de] Überrascht? `sum` beginnt hier wirklich mit sich selbst. Pythons eigenes Werkzeug zum Bauen von Parsern kennt dafür einen Trick. Für einen Parser von Hand bleibt die Schleife der richtige Weg.

# stream
## why
[en] In a card game you may look at the top card before deciding whether to take it. A parser needs exactly that: look first, then take. Two methods, and no mix-up.
[de] In einem Kartenspiel darfst du die oberste Karte ansehen, bevor du entscheidest, ob du sie nimmst. Genau das braucht ein Parser: erst schauen, dann nehmen. Zwei Methoden und kein Durcheinander.
## lines
```py
class Stream:
    def __init__(self, tokens):
        self.tokens, self.position = tokens, 0

    def peek(self):
        rest = self.tokens[self.position:]
        return rest[0] if rest else None

    def expect(self, wanted):
        found = self.peek()
        if found != wanted:
            raise ValueError(f"{found} is not {wanted}")
        self.position += 1

stream = Stream(["(", "7", ")"])
stream.expect("(")
print(stream.peek(), stream.peek(), stream.position)
```
[en]
- Tokens with a finger on the current one.
- The list comes from the lexer.
- At the beginning, the finger is at the first token.
- Look only.
- Everything that is still to come.
- The first of it, or `None` at the end.
- A useful third method: it **insists** on a certain token.
- First look.
- Is it another one?
- Then there is a clear message.
- If it is right, use it up.
- Three tokens.
- The bracket has to be there, and it is.
- You may look as often as you like: the finger stays where it is.
[de]
- Tokens mit einem Finger auf dem aktuellen.
- Die Liste kommt vom Lexer.
- Am Anfang steht der Finger auf dem ersten Token.
- Nur schauen.
- Alles, was noch kommt.
- Das Erste davon oder am Ende `None`.
- Eine nützliche dritte Methode: Sie **besteht** auf einem bestimmten Token.
- Erst schauen.
- Ist es ein anderes?
- Dann gibt es eine klare Meldung.
- Stimmt es, wird es verbraucht.
- Drei Tokens.
- Die Klammer muss da sein, und sie ist da.
- Schauen darfst du, so oft du willst: Der Finger bleibt stehen.
## mistakes
[en] **advance() in a condition.** `while stream.advance() == "+"` also uses up the token that did **not** fit. It is then missing for the rule that needs it.
[de] **advance() in einer Bedingung.** `while stream.advance() == "+"` verbraucht auch das Token, das **nicht** gepasst hat. Der Regel, die es braucht, fehlt es dann.
```py run
tokens = ["+", "+", ")"]
while tokens.pop(0) == "+":
    pass
print("left over:", tokens)
```
[en] The bracket is gone. Look with `peek()`, and only then call `advance()`.
[de] Die Klammer ist weg. Schau mit `peek()` und ruf erst dann `advance()` auf.
## turn
[en] Add a method `accept(wanted)`: if the next token is `wanted`, use it up and return `True`, otherwise `False`.
[de] Ergänze eine Methode `accept(wanted)`: Ist das nächste Token `wanted`, verbrauch es und gib `True` zurück, sonst `False`.
```py starter
class Stream:
    def __init__(self, tokens):
        self.tokens = tokens


stream = Stream(["-", "5"])
print(stream.accept("-"), stream.accept("-"))
print(stream.tokens)
```
```py solution needs=def+accept
class Stream:
    def __init__(self, tokens):
        self.tokens = tokens

    def accept(self, wanted):
        if self.tokens and self.tokens[0] == wanted:
            self.tokens.pop(0)
            return True
        return False

stream = Stream(["-", "5"])
print(stream.accept("-"), stream.accept("-"))
print(stream.tokens)
```
## extra | A token for the end | Ein Token für das Ende
[en] Many lexers add a special token at the end, `END`. Then `peek()` never has to return `None`, and the check "is anything left over?" becomes an ordinary comparison. Do not forget this check: without it, `2 + 3 4` calculates 5 and silently ignores the 4.
[de] Viele Lexer hängen ans Ende ein besonderes Token an, `END`. Dann muss `peek()` nie `None` liefern, und die Prüfung "Ist noch etwas übrig?" wird ein gewöhnlicher Vergleich. Vergiss diese Prüfung nicht: Ohne sie ergibt `2 + 3 4` einfach 5, und die 4 wird stillschweigend ignoriert.
```py run
tokens = ["2", "+", "3", "4", "END"]
value = int(tokens.pop(0))
while tokens[0] == "+":
    tokens.pop(0)
    value += int(tokens.pop(0))
print(value)
if tokens[0] != "END":
    print("not expected here:", tokens[0])
```

# descent
## why
[en] A big clock consists of wheels, and each wheel only knows its neighbours. A parser is the same: a function per rule, and each one trusts the others to do their part.
[de] Ein großes Uhrwerk besteht aus Rädern, und jedes Rad kennt nur seine Nachbarn. Ein Parser ist genauso: eine Funktion pro Regel, und jede verlässt sich darauf, dass die anderen ihren Teil erledigen.
## lines
```py
def factor():
    token = tokens.pop(0)
    if token != "(":
        return int(token)
    value = total()
    tokens.pop(0)
    return value

def total():
    value = factor()
    while tokens and tokens[0] == "-":
        tokens.pop(0)
        value -= factor()
    return value

tokens = list("9-(5-2)")
print(total())
```
[en]
- The lowest rule: a number, or something in brackets.
- Take the next token.
- No bracket?
- Then it is a number.
- Inside there can be a whole calculation again. This is the recursion.
- Take away the closing bracket.
- For the caller, the bracket is now just a number.
- The upper rule.
- It begins with a factor.
- As long as another minus follows. The `)` stops this loop, and that is why the brackets work.
- Take the sign away.
- And subtract the next factor.
- The result of this level.
- For the sake of brevity, there is only minus here.
- First the bracket with 3, then 9 minus 3.
[de]
- Die unterste Regel: eine Zahl oder etwas in Klammern.
- Das nächste Token nehmen.
- Keine Klammer?
- Dann ist es eine Zahl.
- Innen kann wieder eine ganze Rechnung stehen. Das ist die Rekursion.
- Die schließende Klammer wegnehmen.
- Für den Aufrufer ist die Klammer jetzt nur eine Zahl.
- Die obere Regel.
- Sie beginnt mit einem Faktor.
- Solange ein weiteres Minus folgt. Das `)` hält diese Schleife an, und darum funktionieren die Klammern.
- Das Zeichen wegnehmen.
- Und den nächsten Faktor abziehen.
- Das Ergebnis dieser Ebene.
- Zur Vereinfachung gibt es hier nur Minus.
- Erst die Klammer mit 3, dann 9 minus 3.
## mistakes
[en] **if instead of while.** Then only the first plus is noticed.
[de] **if statt while.** Dann wird nur das erste Plus beachtet.
```py run
tokens = list("1+2+3")
value = int(tokens.pop(0))
if tokens and tokens[0] == "+":
    tokens.pop(0)
    value += int(tokens.pop(0))
print(value, "left over:", tokens)
```
---
[en] **The wrong function on the right side.** In `total`, both sides have to call `product`. If you call `total` for the right side, `10 - 4 - 3` is calculated from the right: `10 - (4 - 3)` gives 9 instead of 3.
[de] **Die falsche Funktion auf der rechten Seite.** In `total` müssen beide Seiten `product` aufrufen. Rufst du rechts `total` auf, wird `10 - 4 - 3` von rechts gerechnet: `10 - (4 - 3)` ergibt 9 statt 3.
## turn
[en] Complete `product`, so that `*` is calculated before `+`. The two other rules are ready.
[de] Vervollständige `product`, damit `*` vor `+` gerechnet wird. Die beiden anderen Regeln sind fertig.
```py starter
tokens = list("2+3*4")

def factor():
    return int(tokens.pop(0))

def product():
    value = factor()

    return value

def total():
    value = product()
    while tokens and tokens[0] == "+":
        tokens.pop(0)
        value += product()
    return value

print(total(), tokens)
```
```py solution needs=while+tokens+and+tokens[0]+==+"*"
tokens = list("2+3*4")

def factor():
    return int(tokens.pop(0))

def product():
    value = factor()
    while tokens and tokens[0] == "*":
        tokens.pop(0)
        value *= factor()
    return value

def total():
    value = product()
    while tokens and tokens[0] == "+":
        tokens.pop(0)
        value += product()
    return value

print(total(), tokens)
```
## extra | From the right | Von rechts
[en] Almost all signs are calculated from the left. One important exception is the power: `2 ** 3 ** 2` is `2 ** 9`. For such signs, the rule calls **itself** on the right side, and no loop is needed.
[de] Fast alle Zeichen werden von links gerechnet. Eine wichtige Ausnahme ist die Potenz: `2 ** 3 ** 2` ist `2 ** 9`. Bei solchen Zeichen ruft die Regel auf der rechten Seite **sich selbst** auf, und eine Schleife braucht es nicht.
```py run
tokens = ["2", "**", "3", "**", "2"]

def power():
    base = int(tokens.pop(0))
    if tokens and tokens[0] == "**":
        tokens.pop(0)
        return base ** power()
    return base

print(power(), 2 ** 3 ** 2, (2 ** 3) ** 2)
```

# tree
## why
[en] A recipe that you have written down can be cooked again tomorrow, translated or checked for nuts. If you had only cooked it, all that would be left is an empty plate. The tree is the written recipe of a calculation.
[de] Ein aufgeschriebenes Rezept kannst du morgen wieder kochen, übersetzen oder auf Nüsse prüfen. Hättest du nur gekocht, bliebe ein leerer Teller. Der Baum ist das aufgeschriebene Rezept einer Rechnung.
## lines
```py
from dataclasses import dataclass

@dataclass
class Num:
    value: int

@dataclass
class Op:
    left: object
    sign: str
    right: object

inner = Op(Num(2), "+", Num(3))
tree = Op(inner, "*", Num(4))
print(tree.sign, tree.left.sign, tree.right.value)
print(tree.left)
```
[en]
- Data classes are made for trees.
- The leaves of the tree:
- a number.
- It has nothing below it.
- The branches:
- a calculation with two sides.
- On the left there is a number or another calculation.
- What is calculated.
- And the same on the right.
- 2 + 3 is a small tree.
- This is `(2 + 3) * 4`. The small tree hangs on the left side.
- At the top stands `*`, because it is calculated last.
- The bracket itself is nowhere to be found. It has become the shape.
[de]
- Datenklassen sind wie gemacht für Bäume.
- Die Blätter des Baums:
- eine Zahl.
- Darunter hängt nichts mehr.
- Die Äste:
- eine Rechnung mit zwei Seiten.
- Links steht eine Zahl oder wieder eine Rechnung.
- Was gerechnet wird.
- Und rechts dasselbe.
- 2 + 3 ist ein kleiner Baum.
- Das ist `(2 + 3) * 4`. Der kleine Baum hängt an der linken Seite.
- Ganz oben steht `*`, weil es zuletzt gerechnet wird.
- Die Klammer selbst findest du nirgends. Aus ihr ist die Form geworden.
## mistakes
[en] **Reading the tree from the top.** What stands at the top is calculated **last**. In `2 + 3 * 4`, the `+` stands at the top, although `*` comes first.
[de] **Den Baum von oben lesen.** Was oben steht, wird **zuletzt** gerechnet. Bei `2 + 3 * 4` steht das `+` oben, obwohl `*` zuerst drankommt.
```py run
import ast
print(ast.dump(ast.parse("2 + 3 * 4", mode="eval").body, indent=1)[:75])
```
---
[en] **A bare number as a branch.** `Op(2, "+", 3)` can be created, since Python does not check type hints. It only fails later when somebody asks for `tree.left.value`. So put every number into a `Num`.
[de] **Eine nackte Zahl als Ast.** `Op(2, "+", 3)` lässt sich bauen, denn Python prüft Type Hints nicht. Es scheitert erst später, wenn jemand nach `tree.left.value` fragt. Pack also jede Zahl in ein `Num`.
## turn
[en] Build the tree for `1 + 2 * 3` as `tree`. The output should be `+ 1 *`.
[de] Bau den Baum für `1 + 2 * 3` als `tree`. Die Ausgabe soll `+ 1 *` sein.
```py starter
from dataclasses import dataclass

@dataclass
class Num:
    value: int

@dataclass
class Op:
    left: object
    sign: str
    right: object


print(tree.sign, tree.left.value, tree.right.sign)
```
```py solution needs=tree+=
from dataclasses import dataclass

@dataclass
class Num:
    value: int

@dataclass
class Op:
    left: object
    sign: str
    right: object

tree = Op(Num(1), "+", Op(Num(2), "*", Num(3)))
print(tree.sign, tree.left.value, tree.right.sign)
```
## extra | Drawing a tree | Einen Baum zeichnen
[en] A tree in one line is hard to read. A small recursive function draws it with indentation: one level deeper, two spaces more.
[de] Ein Baum in einer Zeile ist schwer zu lesen. Eine kleine rekursive Funktion zeichnet ihn mit Einrückung: eine Ebene tiefer, zwei Leerzeichen mehr.
```py run
def draw(node, depth=0):
    if isinstance(node, tuple):
        left, sign, right = node
        draw(left, depth + 1)
        print("  " * depth + sign)
        draw(right, depth + 1)
    else:
        print("  " * depth + str(node))

draw(((2, "+", 3), "*", 4))
```
[en] Turn your head to the left, and you see the tree. Files in folders, comments with answers and the elements of a website are trees, too.
[de] Leg den Kopf nach links, dann siehst du den Baum. Auch Dateien in Ordnern, Kommentare mit Antworten und die Elemente einer Website sind Bäume.

# evaluate
## why
[en] The tree is finished, but it does nothing yet. Now somebody walks through it and carries the numbers from the leaves up to the top. That is an interpreter, and you are about to write one.
[de] Der Baum ist fertig, aber noch tut er nichts. Jetzt geht jemand hindurch und trägt die Zahlen von den Blättern nach oben. Das ist ein Interpreter, und du schreibst gleich einen.
## lines
```py
def evaluate(node):
    match node:
        case int():
            return node
        case (left, "+", right):
            return evaluate(left) + evaluate(right)
        case (left, "-", right):
            return evaluate(left) - evaluate(right)
        case _:
            raise ValueError(f"unknown: {node}")

print(evaluate(((10, "-", 4), "-", 3)))
```
[en]
- Called once for each node of the tree. For brevity, the nodes are tuples here.
- Which shape does this node have?
- A whole number: a leaf.
- It is its own value.
- Three parts with a plus in the middle. `left` and `right` are filled at the same time.
- First work out both sides, then add.
- The same with a minus.
- The order matters here: left minus right.
- Everything else
- is reported and not silently ignored.
- `10 - 4 - 3` as a tree that leans to the left.
[de]
- Wird für jeden Knoten des Baums einmal aufgerufen. Zur Vereinfachung sind die Knoten hier Tupel.
- Welche Form hat dieser Knoten?
- Eine ganze Zahl: ein Blatt.
- Sie ist ihr eigener Wert.
- Drei Teile mit einem Plus in der Mitte. `left` und `right` werden dabei gleich gefüllt.
- Erst beide Seiten ausrechnen, dann addieren.
- Dasselbe mit Minus.
- Hier kommt es auf die Reihenfolge an: links minus rechts.
- Alles andere
- wird gemeldet und nicht stillschweigend übergangen.
- `10 - 4 - 3` als Baum, der sich nach links neigt.
## mistakes
[en] **Forgetting to evaluate a side.** Then the branch itself is added and not its value.
[de] **Eine Seite nicht ausrechnen.** Dann wird der Ast selbst addiert und nicht sein Wert.
```py error
def evaluate(node):
    if isinstance(node, int):
        return node
    left, sign, right = node
    return evaluate(left) + right

print(evaluate((1, "+", (2, "+", 3))))
```
---
[en] **No case fits.** A `match` without `case _` does nothing then. The function returns `None`, and the error appears somewhere quite different.
[de] **Kein Fall passt.** Ein `match` ohne `case _` tut dann nichts. Die Funktion liefert `None`, und der Fehler taucht ganz woanders auf.
## turn
[en] Add the cases for `*` and for a minus in front of a number: `("-", node)` with only two parts.
[de] Ergänze die Fälle für `*` und für ein Minus vor einer Zahl: `("-", node)` mit nur zwei Teilen.
```py starter
def evaluate(node):
    match node:
        case int():
            return node
        case (left, "+", right):
            return evaluate(left) + evaluate(right)


print(evaluate((2, "*", (3, "+", 4))))
print(evaluate((10, "+", ("-", 3))))
```
```py solution needs=-evaluate
def evaluate(node):
    match node:
        case int():
            return node
        case (left, "+", right):
            return evaluate(left) + evaluate(right)
        case (left, "*", right):
            return evaluate(left) * evaluate(right)
        case ("-", inner):
            return -evaluate(inner)

print(evaluate((2, "*", (3, "+", 4))))
print(evaluate((10, "+", ("-", 3))))
```
## extra | One tree, many uses | Ein Baum, viele Zwecke
[en] The parser stays the same, and you only write a new walk through the tree. This one simplifies: times 1 and plus 0 can go.
[de] Der Parser bleibt gleich, und du schreibst nur einen neuen Rundgang durch den Baum. Dieser hier vereinfacht: mal 1 und plus 0 können weg.
```py run
def simplify(node):
    match node:
        case (left, sign, right):
            left, right = simplify(left), simplify(right)
            if (sign, right) in [("+", 0), ("*", 1)]:
                return left
            return (left, sign, right)
    return node

print(simplify((("x", "*", 1), "+", 0)))
print(simplify((("x", "+", 2), "*", 1)))
```
[en] Real compilers do hundreds of such walks, and so your programs become faster. Tools such as `ruff` walk through the tree of your code and look for mistakes.
[de] Echte Compiler machen Hunderte solcher Rundgänge, und so werden Programme schneller. Werkzeuge wie `ruff` gehen durch den Baum deines Codes und suchen nach Fehlern.
