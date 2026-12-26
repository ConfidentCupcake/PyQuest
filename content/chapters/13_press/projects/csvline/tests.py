from pq import eq, get, ok, raises, source


def test_simple():
    "Simple and empty cells | Einfache und leere Zellen"
    split = get("main", "split_line")
    eq(split("Ann,Ulm,7"), ["Ann", "Ulm", "7"], 'split_line("Ann,Ulm,7")')
    eq(split("a,,b"), ["a", "", "b"], 'split_line("a,,b")')
    eq(split("a,"), ["a", ""], 'split_line("a,")')


def test_quotes():
    "Cells in quotes | Zellen in Anführungszeichen"
    split = get("main", "split_line")
    eq(split('Ann,"Ulm, Bonn",7'), ["Ann", "Ulm, Bonn", "7"], "the cell with a comma")
    eq(split('"say ""hi""",x'), ['say "hi"', "x"], "two quotes inside a cell")


def test_open():
    "A quote that is never closed | Ein Anführungszeichen ohne Ende"
    raises(ValueError, get("main", "split_line"), '"abc')


def test_by_hand():
    "Without the module csv | Ohne das Modul csv"
    ok("import csv" not in source(), "Please do it without csv.", "Bitte ohne csv.")
