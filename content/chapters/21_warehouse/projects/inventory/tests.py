import tempfile
from pathlib import Path

from pq import eq, load, need, raises

EVIL = "x'); DROP TABLE goods;--"


def fresh(*names):
    module = load("inventory")
    db = need(module, "connect")(":memory:")
    for name in names:
        need(module, "add_goods")(db, name)
    return module, db


def report(module, db):
    return [tuple(row) for row in need(module, "stock_report")(db)]


def test_move():
    "Goods arrive and leave | Waren kommen und gehen"
    module, db = fresh("rope")
    move, stock = need(module, "move"), need(module, "stock")
    eq(stock(db, "rope"), 0, "stock before any movement / Bestand vor der ersten Bewegung")
    move(db, "rope", 40)
    move(db, "rope", -15)
    eq(stock(db, "rope"), 25, 'stock(db, "rope")')


def test_report():
    "stock_report() with a stock of 0 | stock_report() mit Bestand 0"
    module, db = fresh("tea", "coffee", "rope")
    need(module, "move")(db, "coffee", 200)
    need(module, "move")(db, "rope", 5)
    need(module, "move")(db, "rope", 5)
    eq(report(module, db), [("coffee", 200), ("rope", 10), ("tea", 0)], "stock_report(db)")


def test_negative():
    "The stock never becomes negative | Der Bestand wird nie negativ"
    module, db = fresh("rope")
    move = need(module, "move")
    move(db, "rope", 10)
    raises(ValueError, move, db, "rope", -11)
    eq(need(module, "stock")(db, "rope"), 10, "stock afterwards / Bestand danach")
    move(db, "rope", -10)
    eq(need(module, "stock")(db, "rope"), 0, "everything taken out / alles entnommen")


def test_unknown():
    "Unknown and double names | Unbekannte und doppelte Namen"
    module, db = fresh("rope")
    raises(ValueError, need(module, "move"), db, "gold", 1)
    raises(ValueError, need(module, "stock"), db, "gold")
    raises(ValueError, need(module, "add_goods"), db, "rope")
    eq(len(report(module, db)), 1, "products / Waren")


def test_injection():
    "A name full of SQL is only a name | Ein Name voller SQL ist nur ein Name"
    module, db = fresh(EVIL, "rope")
    need(module, "move")(db, EVIL, 3)
    eq(report(module, db), [("rope", 0), (EVIL, 3)], "stock_report(db)")


def test_file():
    "Saved after closing | Nach dem Schließen gespeichert"
    module = load("inventory")
    connect = need(module, "connect")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        path = Path(folder) / "harbour.db"
        db = connect(path)
        need(module, "add_goods")(db, "rope")
        need(module, "move")(db, "rope", 7)
        db.close()
        db = connect(path)
        found = report(module, db)
        db.close()
    eq(found, [("rope", 7)], "stock_report(db) after opening again / nach dem erneuten Öffnen")


def stretch_all():
    "move_all(): all or none | move_all(): alle oder keine"
    module, db = fresh("rope", "tea")
    move_all = need(module, "move_all")
    move_all(db, [("rope", 10), ("tea", 4)])
    raises(ValueError, move_all, db, [("rope", -3), ("tea", -5)])
    eq(report(module, db), [("rope", 10), ("tea", 4)], "stock_report(db)")
