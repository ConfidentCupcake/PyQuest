from pq import ok, run


def check(name, age):
    out = run([name, age]).out
    want = f"Next year you will be {int(age) + 1}"
    ok(f"Hip Hip Hip {name}" in out, f"The line for {name} is missing.", f"Die Zeile für {name} fehlt.")
    ok(want in out, f"The line `{want}` is missing.", f"Die Zeile `{want}` fehlt.")


def test_mia():
    "Mia, 9 | Mia, 9"
    check("Mia", "9")


def test_others():
    "Other names and ages | Andere Namen und Alter"
    check("Ali", "41")
    check("Zoe", "99")
