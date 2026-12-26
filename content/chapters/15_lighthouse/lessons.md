# colors | From tokens to colours | Von Tokens zu Farben
[en]
An editor colours code in two steps: a lexer finds the tokens, and a table gives every kind a colour. The kinds and the colours stay apart, so you can change a theme without touching the lexer.
[de]
Ein Editor färbt Code in zwei Schritten: Ein Lexer findet die Tokens, und eine Tabelle gibt jeder Art eine Farbe. Arten und Farben bleiben getrennt. So kannst du ein Farbschema ändern, ohne den Lexer anzufassen.
```py run
COLORS = {"keyword": "pink", "number": "orange", "plain": "white"}

pieces = [("if", "keyword"), ("x", "plain"), (">", "operator"), ("5", "number")]
for text, kind in pieces:
    print(text, COLORS.get(kind, COLORS["plain"]))
```

# tokenize | Python's own lexer | Pythons eigener Lexer
[en]
For Python code you do not need your own lexer. The module `tokenize` has the real one. It wants a function that returns line after line; `io.StringIO` makes a file out of a text.
[de]
Für Python-Code brauchst du keinen eigenen Lexer. Das Modul `tokenize` hat den echten. Es will eine Funktion, die Zeile für Zeile liefert; `io.StringIO` macht aus einem Text eine Datei.
```py run
import io
import tokenize

code = "x = 5  # five"
for token in tokenize.generate_tokens(io.StringIO(code).readline):
    name = tokenize.tok_name[token.type]
    print(name, repr(token.string), token.start, token.end)
```
[en]
`start` and `end` are pairs of row and column. Rows count from 1, columns from 0. `NEWLINE` and `ENDMARKER` are invisible, you can ignore them.
[de]
`start` und `end` sind Paare aus Zeile und Spalte. Zeilen zählen ab 1, Spalten ab 0. `NEWLINE` und `ENDMARKER` sind unsichtbar, du kannst sie übergehen.

# names | Which kind of name? | Welche Art von Name?
[en]
For `tokenize`, `if`, `print` and `x` are all a `NAME`. Two modules help to tell them apart:
[de]
Für `tokenize` sind `if`, `print` und `x` alle ein `NAME`. Zwei Module helfen beim Unterscheiden:
```py predict
import builtins
import keyword

for name in ["if", "print", "x"]:
    print(keyword.iskeyword(name), hasattr(builtins, name))
```
[en]
A name directly after `def` or `class` is being defined. For that, remember the previous token.
[de]
Ein Name direkt nach `def` oder `class` wird gerade festgelegt. Merk dir dafür das vorige Token.

# unfinished | Code that is still being typed | Code, der noch getippt wird
[en]
While you type, brackets and quotes are open most of the time. Then `tokenize` raises an error. But it has already handed out the tokens before that place, because it is a generator!
[de]
Während du tippst, sind Klammern und Anführungszeichen meistens offen. Dann löst `tokenize` einen Fehler aus. Die Tokens davor hat es aber schon geliefert, denn es ist ein Generator!
```py run
import io
import tokenize

code = "print(1 + 2"
found = []
try:
    for token in tokenize.generate_tokens(io.StringIO(code).readline):
        found.append(token.string)
except (tokenize.TokenError, SyntaxError) as error:
    print("stopped:", type(error).__name__)
print(found)
```
[en]
So keep what you have and leave the rest plain. `IndentationError` is a kind of `SyntaxError`, so this `except` catches it as well.
[de]
Also behalte, was du hast, und lass den Rest ungefärbt. `IndentationError` ist eine Art `SyntaxError`, dieses `except` fängt ihn also mit ab.

# lines | Tokens over several lines | Tokens über mehrere Zeilen
[en]
A text in triple quotes can span several lines, but an editor draws line by line. So cut such a token into one piece per line: from its start to the end of the first line, whole lines in between, and the beginning of the last line.
[de]
Ein Text in dreifachen Anführungszeichen kann über mehrere Zeilen gehen, aber ein Editor zeichnet zeilenweise. Zerteile so ein Token deshalb in ein Stück pro Zeile: vom Anfang bis zum Ende der ersten Zeile, dazwischen ganze Zeilen, und den Anfang der letzten Zeile.
```py run
lines = ['x = """one', "two", 'three""" + y']
start, end = (1, 4), (3, 8)

for row in range(start[0], end[0] + 1):
    first = start[1] if row == start[0] else 0
    last = end[1] if row == end[0] else len(lines[row - 1])
    print(row, lines[row - 1][first:last])
```
