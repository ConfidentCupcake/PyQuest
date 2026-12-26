# noeval | Why not just eval()? | Warum nicht einfach eval()?
[en]
Python can calculate a text with `eval()`:
[de]
Python kann einen Text mit `eval()` ausrechnen:
```py run
print(eval("2 * (3 + 4.5)"))
```
---
[en]
But `eval()` runs **any** Python code. If the text comes from somebody else, that person can read your files or delete them. This harmless example already gets further than a calculator should:
[de]
Aber `eval()` führt **jeden** Python-Code aus. Kommt der Text von jemand anderem, kann diese Person deine Dateien lesen oder löschen. Schon dieses harmlose Beispiel kommt weiter, als ein Taschenrechner es sollte:
```py run
text = "len(__import__('os').listdir('.')) >= 0"
print(eval(text))
```
[en]
Your own calculator understands numbers and `+ - * / ( )`, and nothing else. What it does not know, it cannot do.

For plain data there is a safe way: `ast.literal_eval("[1, 2]")` reads only values such as numbers, texts and lists.
[de]
Dein eigener Rechner versteht Zahlen und `+ - * / ( )`, sonst nichts. Was er nicht kennt, kann er nicht tun.

Für reine Daten gibt es einen sicheren Weg: `ast.literal_eval("[1, 2]")` liest nur Werte wie Zahlen, Texte und Listen.

# grammar | Grammar rules | Grammatikregeln
[en]
A **grammar** says how valid input is built. `*` after a bracket means "any number of times", `|` means "or":
[de]
Eine **Grammatik** sagt, wie gültige Eingaben aufgebaut sind. `*` nach einer Klammer heißt "beliebig oft", `|` heißt "oder":
```py show
sum     =  product ( ("+" | "-") product )*
product =  factor  ( ("*" | "/") factor )*
factor  =  NUMBER | "(" sum ")" | "-" factor
```
[en]
Read it aloud: a sum is made of products, a product of factors, and a factor is a number or a sum in brackets.

That is why `*` binds more tightly than `+`: a product is finished before the sum gets to see it.
[de]
Lies es laut: Eine Summe besteht aus Produkten, ein Produkt aus Faktoren, und ein Faktor ist eine Zahl oder eine Summe in Klammern.

Deshalb bindet `*` stärker als `+`: Ein Produkt ist fertig, bevor die Summe es zu sehen bekommt.

# stream | Looking ahead | Vorausschauen
[en]
The parser has to look at the next token **without** using it up: is there another `+`, or is the sum finished? A small class does that with two methods.
[de]
Der Parser muss das nächste Token ansehen, **ohne** es zu verbrauchen: Kommt noch ein `+`, oder ist die Summe zu Ende? Eine kleine Klasse erledigt das mit zwei Methoden.
```py predict
class Stream:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def peek(self):
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None

    def advance(self):
        token = self.peek()
        self.position += 1
        return token

stream = Stream(["2", "+", "3"])
print(stream.peek(), stream.advance(), stream.peek())
```

# descent | One function per rule | Eine Funktion pro Regel
[en]
Now each grammar rule becomes a function. `(...)*` turns into a `while` loop. This small version calculates directly, with single digits and without brackets:
[de]
Jetzt wird jede Regel zu einer Funktion. Aus `(...)*` wird eine `while`-Schleife. Diese kleine Version rechnet direkt, mit einzelnen Ziffern und ohne Klammern:
```py run
tokens = list("2+3*4")

def peek():
    return tokens[0] if tokens else None

def factor():
    return int(tokens.pop(0))

def product():
    value = factor()
    while peek() == "*":
        tokens.pop(0)
        value *= factor()
    return value

def total():
    value = product()
    while peek() == "+":
        tokens.pop(0)
        value += product()
    return value

print(total())
```
[en]
This technique is called **recursive descent**. With brackets, `factor` calls `total` again: rules that call each other, just like recursion in the observatory.
[de]
Diese Technik heißt **rekursiver Abstieg**. Mit Klammern ruft `factor` wieder `total` auf: Regeln, die sich gegenseitig aufrufen, genau wie die Rekursion in der Sternwarte.

# tree | A tree instead of a number | Ein Baum statt einer Zahl
[en]
Real languages first build a **syntax tree**. Then you can check it, show it or evaluate it as often as you like. `2 + 3 * 4` becomes:
[de]
Echte Sprachen bauen zuerst einen **Syntaxbaum**. Den kannst du dann prüfen, anzeigen oder beliebig oft auswerten. Aus `2 + 3 * 4` wird:
```py run
from dataclasses import dataclass

class Node:
    """The parent of all parts of the tree."""

@dataclass
class Number(Node):
    value: float

@dataclass
class BinOp(Node):
    left: Node
    operator: str
    right: Node

tree = BinOp(Number(2), "+", BinOp(Number(3), "*", Number(4)))
print(tree.operator, tree.right.operator)
```
[en]
What is calculated **first** sits **deepest**. Brackets are not in the tree at all: they only decided its shape.
[de]
Was **zuerst** gerechnet wird, sitzt **am tiefsten**. Klammern kommen im Baum gar nicht vor: Sie haben nur seine Form bestimmt.

# evaluate | Evaluating with match | Auswerten mit match
[en]
`match` can also look at the **class** of an object and take out its attributes. Evaluating is recursive: first both sides, then the operator.
[de]
`match` kann auch auf die **Klasse** eines Objekts schauen und seine Attribute herausholen. Das Auswerten ist rekursiv: erst beide Seiten, dann der Operator.
```py run
from dataclasses import dataclass

@dataclass
class Number:
    value: float

@dataclass
class BinOp:
    left: object
    operator: str
    right: object

def evaluate(node):
    match node:
        case Number(value):
            return value
        case BinOp(left, "+", right):
            return evaluate(left) + evaluate(right)
        case BinOp(left, "*", right):
            return evaluate(left) * evaluate(right)

print(evaluate(BinOp(Number(2), "+", BinOp(Number(3), "*", Number(4)))))
```
---
[en]
Watch out for `10 - 4 - 3`. It must be `(10 - 4) - 3`. The `while` loop does that right: the tree so far becomes the **left** side of the next step.
[de]
Achtung bei `10 - 4 - 3`. Es muss `(10 - 4) - 3` sein. Die `while`-Schleife macht das richtig: Der bisherige Baum wird zur **linken** Seite des nächsten Schritts.
```py show
left = self.product()
while the next token is + or -:
    operator = self.advance().text
    left = BinOp(left, operator, self.product())
return left
```
