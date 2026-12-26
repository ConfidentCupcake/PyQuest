import sqlite3

TABLES = """
CREATE TABLE IF NOT EXISTS goods (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS movements (
    id INTEGER PRIMARY KEY,
    goods_id INTEGER NOT NULL REFERENCES goods (id),
    amount INTEGER NOT NULL
);
"""


def connect(path):
    """Open the database and create the tables."""
    db = sqlite3.connect(path)
    db.executescript(TABLES)
    return db


def add_goods(db, name):
    """Add a new product."""
    try:
        with db:
            db.execute("INSERT INTO goods (name) VALUES (?)", (name,))
    except sqlite3.IntegrityError:
        raise ValueError(f"{name} already exists") from None


def find(db, name):
    """The id of a product."""
    row = db.execute("SELECT id FROM goods WHERE name = ?", (name,)).fetchone()
    if row is None:
        raise ValueError(f"unknown product: {name}")
    return row[0]


def stock(db, name):
    """How much of a product is there."""
    query = "SELECT COALESCE(SUM(amount), 0) FROM movements WHERE goods_id = ?"
    return db.execute(query, (find(db, name),)).fetchone()[0]


def move_all(db, moves):
    """Carry out all movements, or none of them."""
    with db:
        for name, amount in moves:
            if stock(db, name) + amount < 0:
                raise ValueError(f"not enough {name}")
            db.execute("INSERT INTO movements (goods_id, amount) VALUES (?, ?)", (find(db, name), amount))


def move(db, name, amount):
    """Store one movement: positive arrives, negative leaves."""
    move_all(db, [(name, amount)])


def stock_report(db):
    """Name and stock of every product, sorted by name."""
    return db.execute("""
        SELECT goods.name, COALESCE(SUM(movements.amount), 0)
        FROM goods LEFT JOIN movements ON movements.goods_id = goods.id
        GROUP BY goods.id ORDER BY goods.name
    """).fetchall()


if __name__ == "__main__":
    db = connect(":memory:")
    for name in ("rope", "coffee", "tea"):
        add_goods(db, name)
    move(db, "rope", 40)
    move(db, "rope", -15)
    move(db, "coffee", 200)
    for name, amount in stock_report(db):
        print(f"{name:<10}{amount:>6}")
