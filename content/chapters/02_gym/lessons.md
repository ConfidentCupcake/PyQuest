# operators | Calculating | Rechnen
[en]
Python calculates with `+`, `-`, `*` (times) and `/` (divided by). `**` means "to the power of".
[de]
Python rechnet mit `+`, `-`, `*` (mal) und `/` (geteilt). `**` heißt "hoch".
```py run
print(7 + 3, 7 - 3, 7 * 3)
print(2 ** 5)
```
---
[en]
There is an order, as in maths: `**` first, then `*` and `/`, then `+` and `-`.
[de]
Es gibt eine Rangfolge wie in der Mathematik: zuerst `**`, dann `*` und `/`, dann `+` und `-`.
```py predict
print(2 + 3 * 4)
```
[en]
Brackets go before everything else. When in doubt, use brackets: they also help the reader.
[de]
Klammern gehen allem vor. Im Zweifel setz Klammern: Sie helfen auch beim Lesen.
```py predict
print((2 + 3) * 4)
```

# division | Three ways to divide | Dreimal teilen
[en]
`/` always gives a `float`, even if the result is whole.
[de]
`/` ergibt immer einen `float`, auch wenn das Ergebnis ganz ist.
```py predict
print(9 / 3)
```
---
[en]
`//` divides and rounds **down** to a whole number. `%` gives the **remainder**: what is left over.
[de]
`//` teilt und rundet auf eine ganze Zahl **ab**. `%` liefert den **Rest**: was übrig bleibt.
```py predict
print(17 // 5, 17 % 5)
```
[en]
5 fits into 17 three times, and 2 are left over.
[de]
Die 5 passt dreimal in die 17, und 2 bleiben übrig.
---
[en]
What is `%` good for?

- `n % 2` is 0 for even numbers and 1 for odd ones
- `n % 10` is the last digit
- hours on a clock: after 23 comes 0 again
[de]
Wozu ist `%` gut?

- `n % 2` ist 0 bei geraden Zahlen und 1 bei ungeraden
- `n % 10` ist die letzte Ziffer
- Stunden auf der Uhr: Nach 23 kommt wieder 0
```py predict
print(4096 % 10, (22 + 5) % 24)
```
---
[en]
Rounding down means towards the smaller number. With negative numbers that surprises many people:
[de]
Abrunden heißt: zur kleineren Zahl hin. Bei negativen Zahlen überrascht das viele:
```py run
print(7 // 2, -7 // 2)
```

# rounding | Useful functions and rounding | Nützliche Funktionen und Runden
[en]
Some helpers are always there: `abs()` removes the minus sign, `min()` and `max()` find the smallest and the largest value.
[de]
Einige Helfer sind immer da: `abs()` entfernt das Minus, `min()` und `max()` finden den kleinsten und den größten Wert.
```py run
print(abs(-5), min(3, 8, 1), max(3, 8, 1))
```
---
[en]
`round(x)` rounds to a whole number, `round(x, 1)` to one decimal place.
[de]
`round(x)` rundet auf eine ganze Zahl, `round(x, 1)` auf eine Nachkommastelle.
```py predict
print(round(3.14159, 2))
```
---
[en]
A surprise: exactly in the middle, Python rounds to the **even** neighbour.
[de]
Eine Überraschung: Genau in der Mitte rundet Python zum **geraden** Nachbarn.
```py run
print(round(1.5), round(2.5), round(3.5))
```
[en]
That way, rounding many numbers does not always push the sum upwards.
[de]
So schiebt das Runden vieler Zahlen die Summe nicht immer nach oben.

# format | Numbers in texts | Zahlen in Texten
[en]
In an f-string, a colon adds a **format**. `:.1f` shows exactly one decimal place.
[de]
Im f-String fügt ein Doppelpunkt ein **Format** hinzu. `:.1f` zeigt genau eine Nachkommastelle.
```py predict
price = 2.5
print(f"Price: {price:.2f}")
```
[en]
Only the text is rounded. The variable keeps its exact value.
[de]
Gerundet wird nur der Text. Die Variable behält ihren genauen Wert.
---
[en]
For a quick look at a variable, `{name=}` shows the name and the value.
[de]
Für einen schnellen Blick in eine Variable zeigt `{name=}` den Namen und den Wert.
```py run
weight = 70
height = 1.75
print(f"{weight=} {height=}")
```

# assign | Shorter: += | Kürzer: +=
[en]
`x = x + 2` is so common that there is a short form: `x += 2`. The same works with `-=`, `*=` and `/=`.
[de]
`x = x + 2` kommt so oft vor, dass es eine Kurzform gibt: `x += 2`. Genauso gehen `-=`, `*=` und `/=`.
```py predict
x = 10
x += 5
x *= 2
print(x)
```

# floats | Why 0.1 + 0.2 is not 0.3 | Warum 0.1 + 0.2 nicht 0.3 ist
[en]
The computer stores a `float` in binary, and many decimal numbers do not fit exactly. Tiny errors appear.
[de]
Der Computer speichert einen `float` im Zweiersystem, und viele Kommazahlen passen nicht genau hinein. So entstehen winzige Fehler.
```py run
print(0.1 + 0.2)
print(round(0.1 + 0.2, 2))
```
[en]
This is normal in every programming language. For output, round or use a format. For money, count whole cents as `int`.
[de]
Das ist in jeder Programmiersprache so. Runde bei der Ausgabe oder nimm ein Format. Geld zählst du am besten in ganzen Cent als `int`.
