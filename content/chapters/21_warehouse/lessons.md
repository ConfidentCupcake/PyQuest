# why | Why a database? | Warum eine Datenbank?
[en]
A CSV file has to be read completely to find one row, and written completely to change one. If the power fails while writing, it is broken. A **database** finds rows quickly, changes them safely, and checks rules for you.

Data lives in **tables** with columns and rows. The **primary key** is a number that identifies each row.
[de]
Eine CSV-Datei muss man ganz lesen, um eine Zeile zu finden, und ganz schreiben, um eine zu ändern. Fällt beim Schreiben der Strom aus, ist sie kaputt. Eine **Datenbank** findet Zeilen schnell, ändert sie sicher und prüft Regeln für dich.

Daten liegen in **Tabellen** mit Spalten und Zeilen. Der **Primärschlüssel** ist eine Nummer, die jede Zeile eindeutig macht.
```py show
goods                      movements
id  name                   id  goods_id  amount
1   rope                   1   1         40
2   coffee                 2   1         -15
                           3   2         200
```

# create | Creating and filling a table | Eine Tabelle anlegen und füllen
[en]
`sqlite3` is part of Python, and a whole database is one file. `":memory:"` exists only in memory, which is good for trying things out. The language for databases is **SQL**.
[de]
`sqlite3` gehört zu Python, und eine ganze Datenbank ist eine Datei. `":memory:"` gibt es nur im Arbeitsspeicher, gut zum Ausprobieren. Die Sprache für Datenbanken heißt **SQL**.
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("""
    CREATE TABLE goods (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        weight INTEGER NOT NULL
    )
""")
db.execute("INSERT INTO goods (name, weight) VALUES (?, ?)", ("rope", 12))
db.executemany("INSERT INTO goods (name, weight) VALUES (?, ?)", [("coffee", 60), ("tea", 8)])
db.commit()

for row in db.execute("SELECT * FROM goods"):
    print(row)
```
[en]
`NOT NULL` forbids gaps, `UNIQUE` forbids duplicates. `commit()` makes the changes permanent.
[de]
`NOT NULL` verbietet Lücken, `UNIQUE` verbietet Doppelte. `commit()` macht die Änderungen dauerhaft.

# select | Asking questions: SELECT | Fragen stellen: SELECT
[en]
`SELECT` columns `FROM` table `WHERE` condition `ORDER BY` column. In SQL, a single `=` compares.
[de]
`SELECT` Spalten `FROM` Tabelle `WHERE` Bedingung `ORDER BY` Spalte. In SQL vergleicht ein einzelnes `=`.
```py predict
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, weight INTEGER)")
db.executemany("INSERT INTO goods VALUES (?, ?)", [("rope", 12), ("coffee", 60), ("tea", 8)])

rows = db.execute("SELECT name FROM goods WHERE weight < 50 ORDER BY weight").fetchall()
print(rows)
```
[en]
Every row is a tuple, even with a single column. `fetchone()` returns only the first row, or `None`.
[de]
Jede Zeile ist ein Tupel, auch bei nur einer Spalte. `fetchone()` liefert nur die erste Zeile oder `None`.
---
[en]
Databases can calculate too: `COUNT(*)`, `SUM(column)`, `MAX(column)`. `GROUP BY` does that separately for each group.
[de]
Datenbanken können auch rechnen: `COUNT(*)`, `SUM(spalte)`, `MAX(spalte)`. `GROUP BY` macht das für jede Gruppe einzeln.
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE movements (name TEXT, amount INTEGER)")
db.executemany("INSERT INTO movements VALUES (?, ?)", [("rope", 40), ("tea", 9), ("rope", -15)])

print(db.execute("SELECT COUNT(*), SUM(amount) FROM movements").fetchone())
print(db.execute("SELECT name, SUM(amount) FROM movements GROUP BY name ORDER BY name").fetchall())
```

# update | Changing and deleting | Ändern und löschen
[en]
`UPDATE` changes rows, `DELETE` removes them. **Never forget** `WHERE`: without it, every row is hit.
[de]
`UPDATE` ändert Zeilen, `DELETE` entfernt sie. **Vergiss nie** `WHERE`: Ohne es trifft es jede Zeile.
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, weight INTEGER)")
db.executemany("INSERT INTO goods VALUES (?, ?)", [("rope", 12), ("coffee", 60), ("tea", 8)])

changed = db.execute("UPDATE goods SET weight = weight + 1 WHERE name = ?", ("tea",))
print("rows changed:", changed.rowcount)
db.execute("DELETE FROM goods WHERE weight > 50")
print(db.execute("SELECT * FROM goods").fetchall())
```

# join | Two tables: JOIN | Zwei Tabellen: JOIN
[en]
Names belong in one place only. The other table stores just the `id`. `JOIN` puts the matching rows together again.
[de]
Namen gehören nur an eine Stelle. Die andere Tabelle speichert nur die `id`. `JOIN` setzt die passenden Zeilen wieder zusammen.
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE goods (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE movements (goods_id INTEGER, amount INTEGER);
    INSERT INTO goods VALUES (1, 'rope'), (2, 'coffee'), (3, 'tea');
    INSERT INTO movements VALUES (1, 40), (1, -15), (2, 200);
""")
query = """
    SELECT goods.name, COALESCE(SUM(movements.amount), 0)
    FROM goods LEFT JOIN movements ON movements.goods_id = goods.id
    GROUP BY goods.id ORDER BY goods.name
"""
for name, stock in db.execute(query):
    print(f"{name:<8}{stock:>5}")
```
[en]
A plain `JOIN` leaves out goods without a movement. `LEFT JOIN` keeps them, with `NULL` (in Python `None`) for the missing values. `COALESCE(x, 0)` turns that into 0.
[de]
Ein einfaches `JOIN` lässt Waren ohne Bewegung weg. `LEFT JOIN` behält sie, mit `NULL` (in Python `None`) für die fehlenden Werte. `COALESCE(x, 0)` macht daraus 0.

# injection | SQL injection | SQL-Injection
[en]
What if you glue a text into the SQL command yourself? Then the text can bring its own SQL. Here a guest finds everything without knowing a name:
[de]
Was passiert, wenn du einen Text selbst in den SQL-Befehl einklebst? Dann kann der Text eigenes SQL mitbringen. Hier findet ein Gast alles, ohne einen Namen zu kennen:
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT)")
db.executemany("INSERT INTO goods VALUES (?)", [("rope",), ("gold",)])

typed = "x' OR '1' = '1"
print("glued:", db.execute(f"SELECT * FROM goods WHERE name = '{typed}'").fetchall())
print("with ?:", db.execute("SELECT * FROM goods WHERE name = ?", (typed,)).fetchall())
```
[en]
With `?`, the value travels separately and is never read as SQL. That is the whole protection, and it costs nothing.
[de]
Mit `?` reist der Wert getrennt und wird nie als SQL gelesen. Das ist der ganze Schutz, und er kostet nichts.

# transaction | All or nothing | Alles oder nichts
[en]
Moving a crate from A to B needs two changes. If only one happens, a crate has vanished. A **transaction** ties them together. `with db:` commits at the end; if an error happens, everything is undone (**rollback**).
[de]
Eine Kiste von A nach B zu bringen, braucht zwei Änderungen. Passiert nur eine, ist eine Kiste verschwunden. Eine **Transaktion** verbindet sie. `with db:` speichert am Ende; bei einem Fehler wird alles rückgängig gemacht (**Rollback**).
```py predict
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE halls (name TEXT, crates INTEGER)")
db.execute("INSERT INTO halls VALUES ('A', 5), ('B', 0)")
db.commit()

try:
    with db:
        db.execute("UPDATE halls SET crates = crates - 1 WHERE name = 'A'")
        raise ValueError("the crane is stuck")
except ValueError:
    pass
print(db.execute("SELECT crates FROM halls WHERE name = 'A'").fetchone())
```
