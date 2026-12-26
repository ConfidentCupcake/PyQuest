# values | Functions are objects | Funktionen sind Objekte
[en]
A function is a value like any other. You can give it a second name, put it into a list or dictionary, and pass it on. Without brackets nothing is called.
[de]
Eine Funktion ist ein Wert wie jeder andere. Du kannst ihr einen zweiten Namen geben, sie in eine Liste oder ein Dictionary legen und weitergeben. Ohne Klammern wird nichts aufgerufen.
```py predict
def double(n):
    return n * 2

def square(n):
    return n * n

tools = {"d": double, "s": square}
print(tools["s"](5), tools["d"](5))
```

# closures | Functions that remember | Funktionen, die sich erinnern
[en]
A function can build and return another one. The inner function **remembers** the variables around it, even when the outer one has long finished. That is a **closure**.
[de]
Eine Funktion kann eine andere bauen und zurückgeben. Die innere **erinnert sich** an die Variablen um sie herum, auch wenn die äußere längst fertig ist. Das ist eine **Closure**.
```py predict
def times(factor):
    def multiply(n):
        return n * factor
    return multiply

double = times(2)
triple = times(3)
print(double(10), triple(10))
```
---
[en]
To **change** a variable of the outer function, the inner one needs `nonlocal`. It is the little sister of `global`.
[de]
Um eine Variable der äußeren Funktion zu **ändern**, braucht die innere `nonlocal`. Es ist die kleine Schwester von `global`.
```py predict
def counter():
    count = 0
    def press():
        nonlocal count
        count += 1
        return count
    return press

a = counter()
b = counter()
print(a(), a(), b())
```

# star | Any number of arguments | Beliebig viele Argumente
[en]
`*args` collects all extra positional arguments in a tuple, `**kwargs` all extra named ones in a dictionary.
[de]
`*args` sammelt alle übrigen Positionsargumente in einem Tupel, `**kwargs` alle übrigen benannten in einem Dictionary.
```py predict
def show(*args, **kwargs):
    print(args, kwargs)

show(1, 2, color="red")
```
---
[en]
In a **call**, the stars do the opposite: they unpack a list or a dictionary into separate arguments.
[de]
Beim **Aufruf** machen die Sterne das Gegenteil: Sie packen eine Liste oder ein Dictionary in einzelne Argumente aus.
```py run
def box(width, height, *, unit="cm"):
    return f"{width} x {height} {unit}"

size = [30, 20]
extra = {"unit": "mm"}
print(box(*size), "|", box(*size, **extra))
```
[en]
Parameters after a single `*` can only be given **by name**. `box(30, 20, "mm")` would be an error, so nobody has to guess what the third value means.
[de]
Parameter nach einem einzelnen `*` lassen sich nur **mit Namen** angeben. `box(30, 20, "mm")` wäre ein Fehler. So muss niemand raten, was der dritte Wert bedeutet.

# decorators | Decorators | Dekoratoren
[en]
A **decorator** takes a function and returns an improved one. The inner `wrapper` accepts any arguments, does something extra, and calls the original.
[de]
Ein **Dekorator** nimmt eine Funktion und gibt eine verbesserte zurück. Der innere `wrapper` nimmt beliebige Argumente, macht etwas extra und ruft das Original auf.
```py run
def polite(function):
    def wrapper(*args, **kwargs):
        print("With pleasure:")
        return function(*args, **kwargs)
    return wrapper

@polite
def add(a, b):
    return a + b

print(add(2, 3))
```
[en]
`@polite` is only short for `add = polite(add)`.
[de]
`@polite` ist nur kurz für `add = polite(add)`.
---
[en]
Two common mistakes: forgetting to `return` the result, and losing the name of the function. `functools.wraps` copies the name and the docstring over.
[de]
Zwei häufige Fehler: das Ergebnis nicht mit `return` weiterzugeben und den Namen der Funktion zu verlieren. `functools.wraps` überträgt Name und Docstring.
```py run
from functools import wraps

def plain(function):
    def wrapper(*args):
        return function(*args)
    return wrapper

def careful(function):
    @wraps(function)
    def wrapper(*args):
        return function(*args)
    return wrapper

@plain
def saw(): ...

@careful
def drill(): ...

print(saw.__name__, drill.__name__)
```
---
[en]
A decorator **with arguments** needs one more level: a function that builds the decorator.
[de]
Ein Dekorator **mit Argumenten** braucht eine Ebene mehr: eine Funktion, die den Dekorator baut.
```py run
from functools import wraps

def repeat(times):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            for _ in range(times):
                result = function(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(3)
def knock():
    print("knock", end=" ")

knock()
```

# context | Your own with | Dein eigenes with
[en]
`with` calls two methods: `__enter__` at the start, and `__exit__` at the end, **even after an error**. So everything that has to be cleaned up belongs there.
[de]
`with` ruft zwei Methoden auf: `__enter__` am Anfang und `__exit__` am Ende, **auch nach einem Fehler**. Alles, was aufgeräumt werden muss, gehört also dorthin.
```py run
class Door:
    def __enter__(self):
        print("open")
        return self

    def __exit__(self, kind, error, trace):
        print("closed, error:", error)
        return False

try:
    with Door():
        print("inside")
        1 / 0
except ZeroDivisionError:
    print("still an error outside")
```
[en]
Returning `False` (or nothing) lets the error continue. `True` would swallow it.
[de]
`False` (oder gar nichts) lässt den Fehler weiterlaufen. `True` würde ihn verschlucken.
---
[en]
For simple cases, `contextlib` builds it from a generator: before `yield` is the start, after it the end. `finally` takes care of errors.
[de]
Für einfache Fälle baut `contextlib` das aus einem Generator: Vor `yield` ist der Anfang, danach das Ende. `finally` kümmert sich um Fehler.
```py run
from contextlib import contextmanager

@contextmanager
def frame(char):
    print(char * 10)
    try:
        yield
    finally:
        print(char * 10)

with frame("="):
    print("the guild")
```
