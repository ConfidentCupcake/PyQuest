# why
## why
[en] A notebook is enough for ten crates. With a hundred thousand crates and five people writing in it at the same time, it is not. A database is a warehouse with a keeper who knows where everything is and makes sure that the rules are obeyed.
[de] Für zehn Kisten reicht ein Notizbuch. Bei hunderttausend Kisten und fünf Leuten, die gleichzeitig hineinschreiben, reicht es nicht. Eine Datenbank ist ein Lager mit einer Aufsicht, die weiß, wo alles steht, und auf die Regeln achtet.
## lines
```py
goods = {1: "rope", 2: "coffee"}
movements = [(1, 40), (1, -15), (2, 200)]

stock = {}
for goods_id, amount in movements:
    stock[goods_id] = stock.get(goods_id, 0) + amount
for goods_id, total in stock.items():
    print(goods[goods_id], total)
```
[en]
- The first table: number and name. The number is the **primary key**.
- The second table remembers only the number, not the name.
- What is in stock follows from the movements.
- One movement after the other: in is plus, out is minus.
- Add up for each number.
- Now for the output,
- the name is looked up. If `rope` is renamed, a single place has to be changed.
[de]
- Die erste Tabelle: Nummer und Name. Die Nummer ist der **Primärschlüssel**.
- Die zweite Tabelle merkt sich nur die Nummer, nicht den Namen.
- Der Bestand ergibt sich aus den Bewegungen.
- Eine Bewegung nach der anderen: hinein ist plus, hinaus ist minus.
- Pro Nummer zusammenzählen.
- Für die Ausgabe
- wird jetzt der Name nachgeschlagen. Wird `rope` umbenannt, ändert sich nur eine einzige Stelle.
## mistakes
[en] **The same thing in many places.** If the name is in every movement, there will soon be `rope`, `Rope` and `ropes`, and the sums are wrong. The rule is: every fact is stored **once**.
[de] **Dasselbe an vielen Stellen.** Steht der Name in jeder Bewegung, gibt es bald `rope`, `Rope` und `ropes`, und die Summen stimmen nicht. Die Regel lautet: Jede Tatsache steht nur **einmal** da.
```py run
movements = [("rope", 40), ("Rope", 10), ("rope", -5)]
print(sum(amount for name, amount in movements if name == "rope"))
```
---
[en] **A name as the key.** Names change, and two people can have the same one. A plain number without any meaning never has to be changed.
[de] **Ein Name als Schlüssel.** Namen ändern sich, und zwei Leute können denselben haben. Eine schlichte Nummer ohne Bedeutung muss nie geändert werden.
## turn
[en] Print the name of each product that has **no** movement at all.
[de] Gib den Namen jeder Ware aus, die **gar keine** Bewegung hat.
```py starter
goods = {1: "rope", 2: "coffee", 3: "tea"}
movements = [(1, 40), (1, -15), (3, 8)]

```
```py solution needs=not+in
goods = {1: "rope", 2: "coffee", 3: "tea"}
movements = [(1, 40), (1, -15), (3, 8)]
moved = {goods_id for goods_id, amount in movements}
for goods_id, name in goods.items():
    if goods_id not in moved:
        print(name)
```
## extra | Which database? | Welche Datenbank?
[en] - **SQLite** is a single file and comes with Python. It is in your phone, your browser and in aeroplanes. Good for one program with one computer.
- **PostgreSQL** and **MySQL** are servers. Many programs talk to them at the same time over the network.
- **NoSQL** databases such as Firebase store something like JSON instead of tables. PyQuest uses it for the online high scores.

The language SQL is almost the same in all the table databases. Whatever you learn here stays useful.
[de] - **SQLite** ist eine einzige Datei und bei Python dabei. Es steckt in deinem Handy, deinem Browser und in Flugzeugen. Gut für ein Programm auf einem Computer.
- **PostgreSQL** und **MySQL** sind Server. Viele Programme sprechen gleichzeitig über das Netz mit ihnen.
- **NoSQL**-Datenbanken wie Firebase speichern statt Tabellen etwas Ähnliches wie JSON. PyQuest nutzt das für die Online-Bestenliste.

Die Sprache SQL ist bei allen Tabellen-Datenbanken fast gleich. Was du hier lernst, bleibt nützlich.

# create
## why
[en] Before the first crate arrives, somebody paints the lines on the floor: heavy things here, tea there, no crate without a label. `CREATE TABLE` paints these lines, and later the database insists on them.
[de] Bevor die erste Kiste kommt, malt jemand Linien auf den Boden: Schweres hierhin, Tee dorthin, keine Kiste ohne Etikett. `CREATE TABLE` malt diese Linien, und später besteht die Datenbank darauf.
## lines
```py
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("""CREATE TABLE ships (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE)""")
add = "INSERT INTO ships (name) VALUES (?)"
new = db.execute(add, ("Anna",))
db.commit()
print(new.lastrowid)
print(db.execute("SELECT * FROM ships").fetchall())
```
[en]
- SQLite comes with Python.
- In memory only. With `"harbour.db"` it would be a file that is still there tomorrow.
- `execute` sends one command. Three quotation marks allow several lines.
- A whole number that the database assigns itself.
- A text that must not be missing and must not appear twice.
- The `?` is a gap for a value.
- The tuple fills the gap. The comma in `("Anna",)` has to be there.
- Now it is stored for good.
- Which number did the new row get?
- Everything, as a list of tuples.
[de]
- SQLite ist bei Python dabei.
- Nur im Arbeitsspeicher. Mit `"harbour.db"` wäre es eine Datei, die morgen noch da ist.
- `execute` schickt einen Befehl. Drei Anführungszeichen erlauben mehrere Zeilen.
- Eine ganze Zahl, die die Datenbank selbst vergibt.
- Ein Text, der nicht fehlen und nicht doppelt vorkommen darf.
- Das `?` ist eine Lücke für einen Wert.
- Das Tupel füllt die Lücke. Das Komma in `("Anna",)` muss sein.
- Jetzt ist es endgültig gespeichert.
- Welche Nummer hat die neue Zeile bekommen?
- Alles, als Liste von Tupeln.
## mistakes
[en] **The comma in the tuple is missing.** Then Python hands over the text itself, and each letter counts as one value.
[de] **Das Komma im Tupel fehlt.** Dann übergibt Python den Text selbst, und jeder Buchstabe zählt als ein Wert.
```py error
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE ships (name TEXT)")
db.execute("INSERT INTO ships VALUES (?)", ("Anna"))
```
---
[en] **commit is forgotten.** Then everything looks right while the program is running, and next time it is gone.
[de] **commit ist vergessen.** Dann sieht alles richtig aus, solange das Programm läuft, und beim nächsten Mal ist es weg.
```py run
import sqlite3
db = sqlite3.connect("harbour.db")
db.execute("CREATE TABLE ships (name TEXT)")
db.execute("INSERT INTO ships VALUES ('Anna')")
db.close()
db = sqlite3.connect("harbour.db")
print(db.execute("SELECT * FROM ships").fetchall())
```
## turn
[en] Create a table `crates` with the columns `content` (TEXT) and `weight` (INTEGER), and insert the two rows from `rows`.
[de] Leg eine Tabelle `crates` mit den Spalten `content` (TEXT) und `weight` (INTEGER) an und füge die beiden Zeilen aus `rows` ein.
```py starter
import sqlite3

db = sqlite3.connect(":memory:")
rows = [("tea", 8), ("rope", 12)]

print(db.execute("SELECT content, weight FROM crates").fetchall())
```
```py solution needs=CREATE+TABLE,INSERT
import sqlite3

db = sqlite3.connect(":memory:")
rows = [("tea", 8), ("rope", 12)]
db.execute("CREATE TABLE crates (content TEXT, weight INTEGER)")
db.executemany("INSERT INTO crates VALUES (?, ?)", rows)
print(db.execute("SELECT content, weight FROM crates").fetchall())
```
## extra | Rules in the table | Regeln in der Tabelle
[en] The more the table checks itself, the less nonsense can get in, no matter which program writes into it. `CHECK` takes any condition, `DEFAULT` fills in missing values.
[de] Je mehr die Tabelle selbst prüft, desto weniger Unsinn kommt hinein, egal welches Programm hineinschreibt. `CHECK` nimmt eine beliebige Bedingung, `DEFAULT` ergänzt fehlende Werte.
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("""CREATE TABLE crates (
    content TEXT NOT NULL,
    weight INTEGER NOT NULL CHECK (weight > 0),
    hall TEXT NOT NULL DEFAULT 'A')""")
db.execute("INSERT INTO crates (content, weight) VALUES ('tea', 8)")
print(db.execute("SELECT * FROM crates").fetchone())
try:
    db.execute("INSERT INTO crates (content, weight) VALUES ('air', -1)")
except sqlite3.IntegrityError as error:
    print(error)
```

# select
## why
[en] In Python you describe **how** something is found: loop, condition, append. In SQL you only say **what** you want, and the database looks for the best way. You will like it.
[de] In Python beschreibst du, **wie** etwas gefunden wird: Schleife, Bedingung, anhängen. In SQL sagst du nur, **was** du willst, und die Datenbank sucht den besten Weg. Das wird dir gefallen.
## lines
```py
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, kg INTEGER)")
rows = [("rope", 12), ("coffee", 60), ("tea", 8), ("rum", 90)]
db.executemany("INSERT INTO goods VALUES (?, ?)", rows)
query = """SELECT name, kg * 1000 FROM goods
    WHERE kg > ? ORDER BY kg DESC LIMIT 2"""
for name, grams in db.execute(query, (10,)):
    print(name, grams)
print(db.execute("SELECT AVG(kg) FROM goods").fetchone()[0])
```
[en]
- The database module.
- In memory.
- A small table.
- Four rows,
- inserted all at once.
- Which columns? You may calculate with them, too.
- Which rows? In which order? `DESC` means downwards, and `LIMIT 2` keeps only the first two.
- The result can be looped over. The value for the `?` comes along as a tuple.
- The two heaviest.
- One number for the whole table. It comes as a tuple with one element, therefore `[0]`.
[de]
- Das Datenbankmodul.
- Im Arbeitsspeicher.
- Eine kleine Tabelle.
- Vier Zeilen,
- alle auf einmal eingefügt.
- Welche Spalten? Rechnen darfst du damit auch.
- Welche Zeilen? In welcher Reihenfolge? `DESC` heißt abwärts, und `LIMIT 2` behält nur die ersten zwei.
- Über das Ergebnis kann man laufen. Der Wert für das `?` kommt als Tupel mit.
- Die beiden schwersten.
- Eine Zahl für die ganze Tabelle. Sie kommt als Tupel mit einem Element, darum `[0]`.
## mistakes
[en] **Comparing with NULL.** `= NULL` is never true, not even for `NULL` itself. It is called `IS NULL`.
[de] **Mit NULL vergleichen.** `= NULL` ist nie wahr, nicht einmal bei `NULL` selbst. Es heißt `IS NULL`.
```py run
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, kg INTEGER)")
db.execute("INSERT INTO goods VALUES ('fog', NULL)")
print(db.execute("SELECT name FROM goods WHERE kg = NULL").fetchall())
print(db.execute("SELECT name FROM goods WHERE kg IS NULL").fetchall())
```
---
[en] **Relying on an order.** Without `ORDER BY`, the database may give you the rows in any order, even if it looks sorted by chance today.
[de] **Sich auf eine Reihenfolge verlassen.** Ohne `ORDER BY` darf die Datenbank die Zeilen beliebig liefern, auch wenn es heute zufällig sortiert aussieht.
## turn
[en] Fetch the names of all goods below 50 kg, sorted by name, and print one per line.
[de] Hol die Namen aller Waren unter 50 kg, nach Namen sortiert, und gib sie aus, einen pro Zeile.
```py starter
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, kg INTEGER)")
rows = [("tea", 8), ("rope", 12), ("rum", 90), ("corn", 40)]
db.executemany("INSERT INTO goods VALUES (?, ?)", rows)

```
```py solution needs=WHERE,ORDER+BY
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, kg INTEGER)")
rows = [("tea", 8), ("rope", 12), ("rum", 90), ("corn", 40)]
db.executemany("INSERT INTO goods VALUES (?, ?)", rows)
for (name,) in db.execute("SELECT name FROM goods WHERE kg < 50 ORDER BY name"):
    print(name)
```
## extra | Rows with names | Zeilen mit Namen
[en] With many columns, `row[4]` is hard to read. If you set `row_factory`, you can use the column names as in a dictionary.
[de] Bei vielen Spalten ist `row[4]` schwer zu lesen. Setzt du `row_factory`, kannst du die Spaltennamen benutzen wie bei einem Dictionary.
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE goods (name TEXT, hall TEXT, kg INTEGER)")
rows = [("tea", "A", 8), ("rum", "B", 90), ("corn", "A", 40)]
db.executemany("INSERT INTO goods VALUES (?, ?, ?)", rows)
query = """SELECT hall, COUNT(*) AS number, SUM(kg) AS total
    FROM goods WHERE name LIKE '%r%' OR kg < 10 GROUP BY hall"""
for row in db.execute(query):
    print(row["hall"], row["number"], row["total"])
```
[en] `AS` gives a column a name, and `LIKE '%r%'` finds texts with an r in them: `%` stands for anything.
[de] `AS` gibt einer Spalte einen Namen, und `LIKE '%r%'` findet Texte mit einem r darin: `%` steht für alles Mögliche.

# update
## why
[en] In a warehouse, one wrong sign on the wrong door can clear out the whole hall. `UPDATE` and `DELETE` are just as powerful. They work on **all** the rows that match, whether that is one or a million.
[de] Im Lager kann ein falsches Schild an der falschen Tür die ganze Halle leeren. `UPDATE` und `DELETE` sind genauso mächtig. Sie treffen **alle** Zeilen, die passen, ob das eine ist oder eine Million.
## lines
```py
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, stock INTEGER)")
rows = [("tea", 3), ("rope", 0), ("rum", 7)]
db.executemany("INSERT INTO goods VALUES (?, ?)", rows)
change = "UPDATE goods SET stock = stock - ? WHERE name = ?"
print(db.execute(change, (2, "rum")).rowcount)
print(db.execute(change, (2, "gold")).rowcount)
db.execute("DELETE FROM goods WHERE stock = 0")
print(db.execute("SELECT * FROM goods").fetchall())
```
[en]
- The database module.
- In memory.
- A table with the stock.
- Three products, one of which has run out.
- Insert them.
- Calculate the new value directly in the database. The gaps are filled in this order.
- `rowcount` tells how many rows were hit: one.
- There is no gold. This is **no** error, just 0 rows. So check the number!
- Clear out what is empty.
- Two are left, and the rum has become less.
[de]
- Das Datenbankmodul.
- Im Arbeitsspeicher.
- Eine Tabelle mit dem Bestand.
- Drei Waren, eine davon ist ausgegangen.
- Einfügen.
- Den neuen Wert direkt in der Datenbank berechnen. Die Lücken werden in dieser Reihenfolge gefüllt.
- `rowcount` verrät, wie viele Zeilen getroffen wurden: eine.
- Gold gibt es nicht. Das ist **kein** Fehler, nur 0 Zeilen. Also prüfe die Zahl!
- Ausräumen, was leer ist.
- Zwei sind übrig, und der Rum ist weniger geworden.
## mistakes
[en] **WHERE is forgotten.**
[de] **WHERE ist vergessen.**
```py run
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, stock INTEGER)")
db.executemany("INSERT INTO goods VALUES (?, ?)", [("tea", 3), ("rum", 7)])
print(db.execute("UPDATE goods SET stock = 0").rowcount, "rows changed")
print(db.execute("SELECT * FROM goods").fetchall())
```
[en] Professionals first write a `SELECT` with the same `WHERE` and look at which rows come. Only then do they turn it into `DELETE`.
[de] Profis schreiben zuerst ein `SELECT` mit demselben `WHERE` und sehen nach, welche Zeilen kommen. Erst dann machen sie ein `DELETE` daraus.
## turn
[en] All goods in hall `A` move to hall `C`. Print how many rows were changed.
[de] Alle Waren aus Halle `A` ziehen in Halle `C` um. Gib aus, wie viele Zeilen geändert wurden.
```py starter
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, hall TEXT)")
rows = [("tea", "A"), ("rum", "B"), ("corn", "A")]
db.executemany("INSERT INTO goods VALUES (?, ?)", rows)

print(db.execute("SELECT * FROM goods").fetchall())
```
```py solution needs=UPDATE,rowcount
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, hall TEXT)")
rows = [("tea", "A"), ("rum", "B"), ("corn", "A")]
db.executemany("INSERT INTO goods VALUES (?, ?)", rows)
done = db.execute("UPDATE goods SET hall = 'C' WHERE hall = 'A'")
print(done.rowcount)
print(db.execute("SELECT * FROM goods").fetchall())
```
## extra | Insert or change | Einfügen oder ändern
[en] "If the product exists, add to it, otherwise create it." With two commands, something could happen in between. SQLite can do it in one:
[de] "Gibt es die Ware, zähl dazu, sonst leg sie an." Bei zwei Befehlen könnte dazwischen etwas passieren. SQLite kann es in einem:
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT UNIQUE, stock INTEGER)")
command = """INSERT INTO goods VALUES (?, ?)
    ON CONFLICT (name) DO UPDATE SET stock = stock + excluded.stock"""
for delivery in [("tea", 5), ("rum", 1), ("tea", 20)]:
    db.execute(command, delivery)
print(db.execute("SELECT * FROM goods").fetchall())
```
[en] `excluded` is the row that would have been inserted. This is often called an **upsert**. Instead of deleting, many programs only set a column such as `deleted_at`. Then a mistake can be undone.
[de] `excluded` ist die Zeile, die eingefügt worden wäre. Das heißt oft **Upsert**. Statt zu löschen, setzen viele Programme nur eine Spalte wie `deleted_at`. Dann lässt sich ein Irrtum rückgängig machen.

# join
## why
[en] On one list there are numbers and names, on the other numbers and amounts. You put your finger on the same number in both lists and read across. `JOIN` does that for all rows at once.
[de] Auf einer Liste stehen Nummern und Namen, auf der anderen Nummern und Mengen. Du legst den Finger in beiden Listen auf dieselbe Nummer und liest hinüber. `JOIN` macht das für alle Zeilen auf einmal.
## lines
```py
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE ships (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE trips (ship_id INTEGER, port TEXT);
    INSERT INTO ships VALUES (1, 'Anna'), (2, 'Bella');
    INSERT INTO trips VALUES (1, 'Oslo'), (1, 'Riga');""")
query = """SELECT ships.name, trips.port FROM ships
    {} JOIN trips ON trips.ship_id = ships.id"""
print(db.execute(query.format("")).fetchall())
print(db.execute(query.format("LEFT")).fetchall())
```
[en]
- The database module.
- In memory.
- `executescript` runs several commands, separated by semicolons.
- Every ship exists once.
- A trip knows only the number of its ship.
- Two ships.
- Two trips, both by ship 1.
- With two tables, you write `table.column`.
- `ON` says which rows belong together. The gap is only for our comparison.
- `JOIN`: only pairs that fit. Bella has never sailed and is missing.
- `LEFT JOIN`: every row of the left table stays. For Bella, the port is `None`.
[de]
- Das Datenbankmodul.
- Im Arbeitsspeicher.
- `executescript` führt mehrere Befehle aus, getrennt durch Semikolons.
- Jedes Schiff gibt es einmal.
- Eine Fahrt kennt nur die Nummer ihres Schiffs.
- Zwei Schiffe.
- Zwei Fahrten, beide von Schiff 1.
- Bei zwei Tabellen schreibst du `tabelle.spalte`.
- `ON` sagt, welche Zeilen zusammengehören. Die Lücke ist nur für unseren Vergleich da.
- `JOIN`: nur Paare, die passen. Bella ist nie gefahren und fehlt.
- `LEFT JOIN`: Jede Zeile der linken Tabelle bleibt. Bei Bella ist der Hafen `None`.
## mistakes
[en] **ON is forgotten.** Then every row is combined with every other: 2 times 3 gives 6 rows, and with a thousand each, it is a million.
[de] **ON ist vergessen.** Dann wird jede Zeile mit jeder verbunden: 2 mal 3 ergibt 6 Zeilen, und bei je tausend ist es eine Million.
```py run
import sqlite3
db = sqlite3.connect(":memory:")
db.executescript("""CREATE TABLE a (x); INSERT INTO a VALUES (1), (2);
    CREATE TABLE b (y); INSERT INTO b VALUES (1), (2), (3);""")
print(db.execute("SELECT COUNT(*) FROM a JOIN b").fetchone())
```
---
[en] **Counting with LEFT JOIN.** `COUNT(*)` counts the empty row of Bella, too, and gives 1. `COUNT(trips.port)` counts only real values and gives 0.
[de] **Zählen mit LEFT JOIN.** `COUNT(*)` zählt auch die leere Zeile von Bella mit und ergibt 1. `COUNT(trips.port)` zählt nur echte Werte und ergibt 0.
## turn
[en] Print the name of each ship with the port of its trip, sorted by port, for example `Anna Oslo`.
[de] Gib den Namen jedes Schiffs mit dem Hafen seiner Fahrt aus, nach Hafen sortiert, zum Beispiel `Anna Oslo`.
```py starter
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE ships (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE trips (ship_id INTEGER, port TEXT);
    INSERT INTO ships VALUES (1, 'Anna'), (2, 'Bella');
    INSERT INTO trips VALUES (1, 'Oslo'), (2, 'Kiel'), (1, 'Riga');""")

```
```py solution needs=JOIN,ON+
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE ships (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE trips (ship_id INTEGER, port TEXT);
    INSERT INTO ships VALUES (1, 'Anna'), (2, 'Bella');
    INSERT INTO trips VALUES (1, 'Oslo'), (2, 'Kiel'), (1, 'Riga');""")
query = """SELECT ships.name, trips.port FROM trips
    JOIN ships ON ships.id = trips.ship_id ORDER BY trips.port"""
for name, port in db.execute(query):
    print(name, port)
```
## extra | Foreign keys | Fremdschlüssel
[en] What if somebody enters a trip for ship 99, which does not exist? With `REFERENCES`, the database refuses. In SQLite, you have to switch this check on for each connection.
[de] Was, wenn jemand eine Fahrt für Schiff 99 einträgt, das es nicht gibt? Mit `REFERENCES` lehnt die Datenbank ab. In SQLite musst du diese Prüfung bei jeder Verbindung einschalten.
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.execute("CREATE TABLE ships (id INTEGER PRIMARY KEY, name TEXT)")
db.execute("CREATE TABLE trips (ship_id INTEGER REFERENCES ships(id))")
db.execute("INSERT INTO ships VALUES (1, 'Anna')")
db.execute("INSERT INTO trips VALUES (1)")
try:
    db.execute("INSERT INTO trips VALUES (99)")
except sqlite3.IntegrityError as error:
    print(error)
```
[en] And if each ship can carry many goods, and each product can be on many ships? Then you need a third table in between, with two numbers per row: `ship_id` and `goods_id`.
[de] Und wenn jedes Schiff viele Waren trägt und jede Ware auf vielen Schiffen sein kann? Dann brauchst du eine dritte Tabelle dazwischen, mit zwei Nummern pro Zeile: `ship_id` und `goods_id`.

# injection
## why
[en] You dictate a letter: "Dear Ann, comma, see you soon". If the secretary cannot tell what is text and what is an instruction, strange things happen. A database that gets glued-together SQL has exactly this problem.
[de] Du diktierst einen Brief: "Liebe Ann Komma bis bald". Kann die Person am Schreibtisch nicht unterscheiden, was Text und was Anweisung ist, passieren seltsame Dinge. Genau dieses Problem hat eine Datenbank, die zusammengeklebtes SQL bekommt.
## lines
```py
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (name TEXT, pin TEXT)")
db.execute("INSERT INTO users VALUES ('ann', '4711')")
name, pin = "ann' --", "wrong"
glued = f"""SELECT * FROM users
    WHERE name = '{name}' AND pin = '{pin}'"""
print(glued[24:])
print(db.execute(glued).fetchall())
safe = "SELECT * FROM users WHERE name = ? AND pin = ?"
print(db.execute(safe, (name, pin)).fetchall())
```
[en]
- The database module.
- In memory.
- A table of your **own** for a login.
- One user with a PIN.
- What somebody types in: a name with a quotation mark and two dashes.
- The beginning of the command.
- The typed text is glued right into it.
- The quotation mark ends the name, and `--` turns the rest into a comment. The PIN is not checked any more!
- Logged in without knowing the PIN.
- With `?`, the command is fixed.
- The database looks for somebody who is really called `ann' --`. There is no such person.
[de]
- Das Datenbankmodul.
- Im Arbeitsspeicher.
- Eine **eigene** Tabelle für eine Anmeldung.
- Ein Benutzer mit PIN.
- Was jemand eintippt: ein Name mit Anführungszeichen und zwei Strichen.
- Der Anfang des Befehls.
- Der getippte Text wird mitten hineingeklebt.
- Das Anführungszeichen beendet den Namen, und `--` macht den Rest zum Kommentar. Die PIN wird nicht mehr geprüft!
- Angemeldet, ohne die PIN zu kennen.
- Mit `?` steht der Befehl fest.
- Die Datenbank sucht jemanden, der wirklich `ann' --` heißt. So jemanden gibt es nicht.
## mistakes
[en] **Quotation marks around the question mark.** Then it is an ordinary question mark in a text and no longer a gap.
[de] **Anführungszeichen um das Fragezeichen.** Dann ist es ein gewöhnliches Fragezeichen im Text und keine Lücke mehr.
```py error
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT)")
db.execute("SELECT * FROM goods WHERE name = '?'", ("tea",))
```
---
[en] **Table and column names.** The `?` only works for values. If a user may choose the column for sorting, compare the choice with a list of allowed names.
[de] **Tabellen- und Spaltennamen.** Das `?` geht nur für Werte. Darf jemand die Spalte zum Sortieren wählen, vergleiche die Wahl mit einer Liste erlaubter Namen.
```py show
if column not in ("name", "weight"):
    raise ValueError("unknown column")
```
## turn
[en] The search breaks as soon as a name contains a quotation mark, as in `O'Hara`. Rewrite it with `?`.
[de] Die Suche geht kaputt, sobald ein Name ein Anführungszeichen enthält, wie `O'Hara`. Schreib sie mit `?` um.
```py starter
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE people (name TEXT, age INTEGER)")
db.execute("INSERT INTO people VALUES (?, ?)", ("O'Hara", 41))

name = "O'Hara"
query = f"SELECT age FROM people WHERE name = '{name}'"
print(db.execute(query).fetchone())
```
```py solution needs=name+=+?
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE people (name TEXT, age INTEGER)")
db.execute("INSERT INTO people VALUES (?, ?)", ("O'Hara", 41))

name = "O'Hara"
query = "SELECT age FROM people WHERE name = ?"
print(db.execute(query, (name,)).fetchone())
```
## extra | Gaps with names | Lücken mit Namen
[en] With many values, question marks are easy to mix up. Named gaps begin with a colon and are filled from a dictionary.
[de] Bei vielen Werten verwechselt man Fragezeichen leicht. Benannte Lücken beginnen mit einem Doppelpunkt und werden aus einem Dictionary gefüllt.
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, kg INTEGER)")
db.execute("INSERT INTO goods VALUES (:name, :kg)", {"kg": 8, "name": "tea"})
print(db.execute("SELECT * FROM goods").fetchall())
```
[en] SQL injection has been known since 1998, and it still happens. Test only your **own** programs with such inputs. With other people's websites, it is a crime, even out of curiosity.
[de] SQL Injection ist seit 1998 bekannt und kommt immer noch vor. Teste mit solchen Eingaben nur deine **eigenen** Programme. Bei fremden Websites ist es strafbar, auch aus Neugier.

# transaction
## why
[en] You send 50 euros to a friend. Your account goes down, and then the power fails. Is the money gone? Banks have solved this for a long time: either both steps happen, or neither.
[de] Du überweist 50 Euro. Von deinem Konto geht das Geld ab, und dann fällt der Strom aus. Ist es jetzt weg? Banken haben das längst gelöst: Entweder passieren beide Schritte oder keiner.
## lines
```py
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE halls (name TEXT, n INTEGER CHECK (n >= 0))")
db.execute("INSERT INTO halls VALUES ('A', 3), ('B', 0)")
db.commit()
move = "UPDATE halls SET n = n + ? WHERE name = ?"
for amount in (2, 5):
    try:
        with db:
            db.execute(move, (amount, "B"))
            db.execute(move, (-amount, "A"))
    except sqlite3.IntegrityError:
        print("not enough")
print(db.execute("SELECT * FROM halls").fetchall())
```
[en]
- The database module.
- In memory.
- Two halls. The number of crates must never fall below 0.
- Three crates in A.
- This state is fixed.
- One command for adding and taking away.
- First move 2, then 5.
- It may go wrong.
- From here on, everything belongs together.
- B gets more.
- A gives them away. With 5, the `CHECK` fails here, and B has already been changed!
- The `with` has undone the change to B, then we land here.
- And say what happened.
- Only the first move counts: together there are still three crates.
[de]
- Das Datenbankmodul.
- Im Arbeitsspeicher.
- Zwei Hallen. Die Zahl der Kisten darf nie unter 0 fallen.
- Drei Kisten in A.
- Dieser Stand ist fest.
- Ein Befehl fürs Dazugeben und Wegnehmen.
- Erst 2 umlagern, dann 5.
- Es darf schiefgehen.
- Ab hier gehört alles zusammen.
- B bekommt mehr.
- A gibt sie ab. Bei 5 scheitert hier das `CHECK`, und B ist schon geändert!
- Das `with` hat die Änderung an B zurückgenommen, dann landen wir hier.
- Und sagen, was passiert ist.
- Nur die erste Umlagerung zählt: Zusammen sind es immer noch drei Kisten.
## mistakes
[en] **Catching the error inside the block.** Then `with` notices nothing and stores the half-finished work.
[de] **Den Fehler im Block fangen.** Dann merkt `with` nichts und speichert die halbe Arbeit.
```py run
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE log (text TEXT)")
with db:
    try:
        db.execute("INSERT INTO log VALUES ('half')")
        raise ValueError
    except ValueError:
        pass
print(db.execute("SELECT * FROM log").fetchall())
```
[en] The `try` belongs **around** the `with`.
[de] Das `try` gehört **um** das `with` herum.
---
[en] **with db closes nothing.** Unlike with files, the connection stays open afterwards. For closing there is `db.close()`.
[de] **with db schließt nichts.** Anders als bei Dateien bleibt die Verbindung danach offen. Zum Schließen gibt es `db.close()`.
## turn
[en] Both `INSERT` commands should count only together. Put them into a transaction, so that at the end nothing is stored.
[de] Beide `INSERT` sollen nur zusammen gelten. Setz sie in eine Transaktion, damit am Ende nichts gespeichert ist.
```py starter
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE seats (number INTEGER UNIQUE)")
db.commit()

try:
    db.execute("INSERT INTO seats VALUES (1)")
    db.execute("INSERT INTO seats VALUES (1)")
except sqlite3.IntegrityError:
    print("taken")
print(db.execute("SELECT COUNT(*) FROM seats").fetchone()[0])
```
```py solution needs=with+db
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE seats (number INTEGER UNIQUE)")
db.commit()

try:
    with db:
        db.execute("INSERT INTO seats VALUES (1)")
        db.execute("INSERT INTO seats VALUES (1)")
except sqlite3.IntegrityError:
    print("taken")
print(db.execute("SELECT COUNT(*) FROM seats").fetchone()[0])
```
## extra | ACID, and an index | ACID und ein Index
[en] Good databases promise four things, known as **ACID**:

- **Atomic:** all or nothing
- **Consistent:** the rules always hold
- **Isolated:** nobody sees half-finished work
- **Durable:** what has been committed survives a power cut

And when a table grows large, an **index** makes the search fast, like the index of a book. You can ask the database how it searches:
[de] Gute Datenbanken versprechen vier Dinge, bekannt als **ACID**:

- **Atomic:** alles oder nichts
- **Consistent:** die Regeln gelten immer
- **Isolated:** niemand sieht halb fertige Arbeit
- **Durable:** was gespeichert ist, übersteht einen Stromausfall

Und wird eine Tabelle groß, macht ein **Index** die Suche schnell, wie das Register eines Buchs. Du kannst die Datenbank fragen, wie sie sucht:
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE goods (name TEXT, kg INTEGER)")
question = "EXPLAIN QUERY PLAN SELECT * FROM goods WHERE name = 'tea'"
print(db.execute(question).fetchone()[3])
db.execute("CREATE INDEX by_name ON goods (name)")
print(db.execute(question).fetchone()[3])
```
[en] `SCAN` reads everything, O(n). `SEARCH` uses the index, O(log n).
[de] `SCAN` liest alles, O(n). `SEARCH` benutzt den Index, O(log n).
