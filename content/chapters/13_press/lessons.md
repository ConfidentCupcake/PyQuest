# idea | How a language is understood | Wie eine Sprache verstanden wird
[en]
In the next three chapters you build what Python itself is made of. `2 * (x + 10)` is processed in steps:

- the **lexer** cuts the text into words, called tokens (this chapter)
- the **parser** finds the structure, and an **interpreter** calculates (chapter 14)
- an editor uses tokens for **colours** (chapter 15)
[de]
In den nächsten drei Kapiteln baust du das, woraus Python selbst besteht. `2 * (x + 10)` wird in Schritten verarbeitet:

- der **Lexer** zerlegt den Text in Wörter, die Tokens (dieses Kapitel)
- der **Parser** findet den Aufbau, ein **Interpreter** rechnet (Kapitel 14)
- ein Editor nutzt Tokens für **Farben** (Kapitel 15)
```py show
2 * (x + 10)

NUMBER    2
OPERATOR  *
LEFT      (
NAME      x
OPERATOR  +
NUMBER    10
RIGHT     )
```

# token | What is a token? | Was ist ein Token?
[en]
A token has a **kind**, its **text**, and its **position**, so that error messages can point to it. The kinds are a fixed choice, so an `Enum` fits, and a data class holds the rest.
[de]
Ein Token hat eine **Art**, seinen **Text** und seine **Position**, damit Fehlermeldungen darauf zeigen können. Die Arten sind eine feste Auswahl, also passt ein `Enum`, und eine Datenklasse hält den Rest.
```py run
from dataclasses import dataclass
from enum import Enum

class Kind(Enum):
    NUMBER = "number"
    NAME = "name"

@dataclass
class Token:
    kind: Kind
    text: str
    position: int

token = Token(Kind.NUMBER, "42", 0)
print(token.kind is Kind.NUMBER, token.text)
print(token)
```

# byhand | A lexer by hand | Ein Lexer von Hand
[en]
Without regular expressions, a lexer is a loop with a position. When it meets a digit, it keeps going while more digits follow.
[de]
Ohne reguläre Ausdrücke ist ein Lexer eine Schleife mit einer Position. Trifft er auf eine Ziffer, läuft er weiter, solange Ziffern folgen.
```py run
def split_tokens(text):
    tokens = []
    position = 0
    while position < len(text):
        start = position
        if text[position].isdigit():
            while position < len(text) and text[position].isdigit():
                position += 1
        else:
            position += 1
        if not text[start].isspace():
            tokens.append(text[start:position])
    return tokens

print(split_tokens("12 + 345*6"))
```

# regex2 | Regular expressions, part 2 | Reguläre Ausdrücke, Teil 2
[en]
`|` means "or". A group can have a **name**: `(?P<name>...)`. After a match, `lastgroup` tells you which one fitted.
[de]
`|` heißt "oder". Eine Gruppe kann einen **Namen** haben: `(?P<name>...)`. Nach einem Treffer verrät `lastgroup`, welche gepasst hat.
```py run
import re

PATTERN = re.compile(r"(?P<number>\d+)|(?P<name>[a-z]+)")

for match in PATTERN.finditer("x 10 abc"):
    print(match.lastgroup, match.group(), match.start())
```
---
[en]
The order matters: the first alternative that fits wins, even if a later one would be longer.
[de]
Die Reihenfolge zählt: Die erste passende Alternative gewinnt, auch wenn eine spätere länger wäre.
```py predict
import re

print(re.findall(r"=|==", "a == b"))
print(re.findall(r"==|=", "a == b"))
```
---
[en]
Some characters have a special meaning. A backslash makes them ordinary: `\+`, `\*`, `\(`, `\.`. Inside square brackets most of them are ordinary anyway.

A number with optional decimals: digits, then maybe a dot with digits. `(?:...)` groups without counting as a group.
[de]
Manche Zeichen haben eine besondere Bedeutung. Ein Backslash macht sie gewöhnlich: `\+`, `\*`, `\(`, `\.`. In eckigen Klammern sind die meisten ohnehin gewöhnlich.

Eine Zahl mit freiwilligen Nachkommastellen: Ziffern, dann vielleicht ein Punkt mit Ziffern. `(?:...)` gruppiert, ohne als Gruppe zu zählen.
```py predict
import re

print(re.findall(r"\d+(?:\.\d+)?", "3 4.5 .7"))
```

# errors | Errors with a position | Fehler mit Position
[en]
What about a character that fits no pattern? `finditer` silently **skips** it. That is dangerous: `2 $ 3` would look fine.

`pattern.match(text, position)` only looks at exactly this position and returns `None` if nothing fits. Then you can report the error.
[de]
Was ist mit einem Zeichen, zu dem kein Muster passt? `finditer` **überspringt** es stillschweigend. Das ist gefährlich: `2 $ 3` sähe in Ordnung aus.

`pattern.match(text, position)` schaut genau an dieser Position nach und liefert `None`, wenn nichts passt. Dann kannst du den Fehler melden.
```py run
import re

class LexError(Exception):
    def __init__(self, message, position):
        super().__init__(message)
        self.position = position

WORD = re.compile(r"\s+|[a-z]+")

def words(text):
    position = 0
    while position < len(text):
        match = WORD.match(text, position)
        if match is None:
            raise LexError(f"unexpected {text[position]!r}", position)
        if match.group().strip():
            yield match.group()
        position = match.end()

text = "ink and pa$per"
try:
    print(list(words(text)))
except LexError as error:
    print(text)
    print(" " * error.position + "^", error)
```
