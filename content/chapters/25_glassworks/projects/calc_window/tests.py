import tkinter as tk

from pq import eq, get, ok, source


def window():
    root = tk.Tk()
    root.withdraw()  # the test needs no window on the screen
    return root


def pressed(keys):
    calculator = get("main", "Calculator")(window())
    for key in keys:
        ok(key in calculator.buttons, f"There is no button {key}.", f"Es gibt keinen Knopf {key}.")
        calculator.buttons[key].invoke()
    return calculator.display["text"]


def test_calculate():
    "calculate() without a window | calculate() ohne Fenster"
    calculate = get("main", "calculate")
    for text, want in (("7*6", "42"), ("10/4", "2.5"), ("2+3*4", "14"), ("9/3", "3"), ("-3+1", "-2")):
        eq(str(calculate(text)), want, f"calculate({text!r})")


def test_nonsense():
    "Nonsense gives Error | Unsinn ergibt Error"
    calculate = get("main", "calculate")
    for text in ("5/0", "3+*", "7+", "print(1)", "a+1", ""):
        eq(calculate(text), "Error", f"calculate({text!r})")


def test_keys():
    "The buttons build the calculation | Die Knöpfe bauen die Rechnung auf"
    eq(pressed(""), "0", "at the start / am Anfang")
    eq(pressed("7*6"), "7*6", "7 * 6")
    eq(pressed("1234567890"), "1234567890", "1 2 3 4 5 6 7 8 9 0")


def test_equals():
    "= and C | = und C"
    eq(pressed("7*6="), "42", "7 * 6 =")
    eq(pressed("1.5+1.5="), "3", "1.5 + 1.5 =")
    eq(pressed("12C"), "0", "1 2 C")
    eq(pressed("5/0="), "Error", "5 / 0 =")
    eq(pressed("5/0=8"), "8", "5 / 0 = 8")


def stretch_keyboard():
    "The keyboard works | Die Tastatur funktioniert"
    root = window()
    get("main", "Calculator")(root)
    ok(root.bind(), "The window listens to no key.", "Das Fenster lauscht auf keine Taste.")
    ok("Return" in " ".join(root.bind()), "Return should calculate.", "Return soll rechnen.")
