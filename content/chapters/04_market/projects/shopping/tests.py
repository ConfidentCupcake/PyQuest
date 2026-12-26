from pq import ok, run


def check(line, *wanted):
    out = run([line]).out
    for want in wanted:
        ok(want in out, f"{line}: `{want}` is missing.", f"{line}: `{want}` fehlt.")


def test_list():
    "Count and order | Anzahl und Reihenfolge"
    check("tea, Milk,egg", "3", "egg, milk, tea")
    check("Salt,oil", "2", "oil, salt")


def test_milk():
    "Is there milk? | Ist Milch dabei?"
    check("tea, Milk,egg", "True")
    check("tea,egg", "False")
    check("milkshake,egg", "False")
