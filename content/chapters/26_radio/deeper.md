# server
## why
[en] A restaurant has a kitchen and tables. The guest does not walk into the kitchen; the order goes in through a hatch, and a plate comes out. The guest does not know how it was cooked. The hatch is the network, the kitchen is your server.
[de] Ein Restaurant hat eine Küche und Tische. Der Gast geht nicht in die Küche; durch eine Durchreiche geht die Bestellung hinein, und ein Teller kommt heraus. Wie gekocht wurde, weiß der Gast nicht. Die Durchreiche ist das Netz, die Küche dein Server.
## lines
```py
def answer(request):
    method, path = request.split(" ")
    if method != "GET":
        return "405 Method Not Allowed"
    if path != "/":
        return "404 Not Found"
    return "200 OK"
for request in ["GET /", "GET /tea", "POST /"]:
    print(answer(request))
```
[en]
- The server gets the first line of a request.
- It consists of a method and an address.
- This server only gives things out.
- 405: the address may be right, but not what you want to do with it.
- There is only the start page.
- 404 is the most famous number of the web.
- Everything went well.
- Three visitors,
- three answers.
[de]
- Der Server bekommt die erste Zeile einer Anfrage.
- Sie besteht aus einer Methode und einer Adresse.
- Dieser Server gibt nur Dinge heraus.
- 405: Die Adresse stimmt vielleicht, aber nicht, was du damit tun willst.
- Es gibt nur die Startseite.
- 404 ist die berühmteste Zahl im Web.
- Alles hat geklappt.
- Drei Anfragen,
- drei Antworten.
## mistakes
[en] **Printing instead of returning.** `print` writes into the console of the server. The visitor sees nothing of it, and Flask complains that the function returned `None`.
[de] **Ausgeben statt zurückgeben.** `print` schreibt in die Konsole des Servers. Wer die Seite besucht, sieht davon nichts, und Flask beschwert sich, dass die Funktion `None` zurückgibt.
```py run
def home():
    print("Welcome")

page = home()
print("The visitor gets:", page)
```
---
[en] **The port is taken.** If the program is started twice, the second one says that the address is already in use. End the first one with Ctrl+C in its terminal.
[de] **Der Port ist belegt.** Startest du das Programm zweimal, meldet das zweite, dass die Adresse schon benutzt wird. Beende das erste mit Strg+C in seinem Terminal.
## turn
[en] Write `answer(path)`: it returns the text of the page from `pages`, or `404`. Print the answers for `/tea` and for `/coffee`.
[de] Schreib `answer(path)`: Die Funktion gibt den Text der Seite aus `pages` zurück, sonst `404`. Gib die Antworten für `/tea` und für `/coffee` aus.
```py starter
pages = {"/": "Welcome", "/tea": "Green or black?"}

```
```py solution needs=def,return
pages = {"/": "Welcome", "/tea": "Green or black?"}
def answer(path):
    return pages.get(path, 404)
print(answer("/tea"))
print(answer("/coffee"))
```
## extra | How do others get to my website? | Wie kommen andere auf meine Website?
[en] `app.run()` is made for trying things out. For a real website three things are missing:

- a computer that is always on: a **host**. Some have a free plan for small projects.
- a server program that copes with many visitors, such as `gunicorn` or `waitress`. It calls your `app`.
- a name such as `my-page.org` and the lock in the address bar, **HTTPS**.

Your code stays the same.
[de] `app.run()` ist zum Ausprobieren da. Für eine echte Website fehlen drei Dinge:

- ein Computer, der immer an ist: ein **Hoster**. Manche haben ein kostenloses Angebot für kleine Projekte.
- ein Serverprogramm, das mit vielen Leuten zurechtkommt, etwa `gunicorn` oder `waitress`. Es ruft deine `app` auf.
- ein Name wie `meine-seite.org` und das Schloss in der Adresszeile, **HTTPS**.

Dein Code bleibt derselbe.

# routes
## why
[en] At the reception of a big house somebody sits with a list: "Dentist: second floor. Lawyer: first floor." People name where they want to go and are sent to the right door. The list is the routes.
[de] Am Empfang eines großen Hauses sitzt jemand mit einer Liste: „Zahnarzt: zweiter Stock. Anwältin: erster Stock.“ Die Leute sagen, wohin sie wollen, und werden zur richtigen Tür geschickt. Die Liste sind die Routen.
## lines
```py
import re
def song(number):
    return f"Song {number}"
rule = "/song/<int:number>"
pattern = re.sub(r"<int:(\w+)>", r"(?P<\1>[0-9]+)", rule)
print(pattern)
for path in ["/song/3", "/song/x"]:
    found = re.fullmatch(pattern, path)
    print(song(int(found["number"])) if found else "404")
```
[en]
- Regular expressions, as in the lighthouse.
- The function that belongs to the address.
- It gets the number and returns the page.
- The address with a gap.
- The gap becomes a group with the same name that only takes digits. Flask works in this way, too.
- `/song/(?P<number>[0-9]+)`
- One address that fits and one that does not.
- `fullmatch`: the whole address has to fit.
- The group goes to the function as a number, or there is a 404.
[de]
- Reguläre Ausdrücke, wie im Leuchtturm.
- Die Funktion, die zur Adresse gehört.
- Sie bekommt die Nummer und gibt die Seite zurück.
- Die Adresse mit einer Lücke.
- Aus der Lücke wird eine Gruppe mit demselben Namen, die nur Ziffern nimmt. So macht es auch Flask.
- `/song/(?P<number>[0-9]+)`
- Eine Adresse, die passt, und eine, die nicht passt.
- `fullmatch`: Die ganze Adresse muss passen.
- Die Gruppe geht als Zahl an die Funktion, oder es gibt 404.
## mistakes
[en] **The gap and the parameter have different names.** Flask hands the value over by name.
[de] **Lücke und Parameter heißen verschieden.** Flask übergibt den Wert mit seinem Namen.
```py error
def hello(name):
    return f"Hello {name}"

values = {"visitor": "Mia"}
print(hello(**values))
```
---
[en] **Two functions with the same name.** The second replaces the first. Flask notices that and stops with an error when the program starts.
[de] **Zwei Funktionen mit demselben Namen.** Die zweite ersetzt die erste. Flask merkt das und bricht schon beim Start mit einem Fehler ab.
```py run
def page():
    return "first"

def page():
    return "second"

print(page())
```
## turn
[en] Finish the decorator, so that every function lands in `routes` under its address. Then print `routes["/tea"]()`.
[de] Vervollständige den Dekorator, damit jede Funktion unter ihrer Adresse in `routes` landet. Gib danach `routes["/tea"]()` aus.
```py starter
routes = {}

def route(path):
    def remember(function):
        return function
    return remember

@route("/tea")
def tea():
    return "Green or black?"

```
```py solution needs=routes[path],print
routes = {}

def route(path):
    def remember(function):
        routes[path] = function
        return function
    return remember

@route("/tea")
def tea():
    return "Green or black?"

print(routes["/tea"]())
```
## extra | Good addresses | Gute Adressen
[en] An address is read by people, too. `/songs/3` says more than `/page.php?id=3&mode=x`. Some habits:

- nouns, not commands: `/songs`, not `/show_songs`. What to do is said by the method: `GET`, `POST`, `DELETE`.
- the list without a number, one entry with it: `/songs` and `/songs/3`
- An address that has once been public should keep working. Other people have linked to it.

For links **inside** your site there is `url_for("song", number=3)`. It builds the address from the name of the function, so you may change the address later.
[de] Eine Adresse wird auch von Menschen gelesen. `/songs/3` sagt mehr als `/page.php?id=3&mode=x`. Ein paar Gewohnheiten:

- Hauptwörter statt Befehle: `/songs`, nicht `/show_songs`. Was passieren soll, sagt die Methode: `GET`, `POST`, `DELETE`.
- die Liste ohne Nummer, ein Eintrag mit: `/songs` und `/songs/3`
- Eine Adresse, die einmal öffentlich war, sollte weiter funktionieren. Andere haben darauf verlinkt.

Für Links **innerhalb** deiner Seite gibt es `url_for("song", number=3)`. Das baut die Adresse aus dem Namen der Funktion, du kannst sie also später ändern.

# templates
## why
[en] A certificate is printed once, with an empty line for the name. Nobody paints the frame again for every child. The template is the printed sheet, and your program only fills in the name.
[de] Eine Urkunde wird einmal gedruckt, mit einer leeren Zeile für den Namen. Niemand malt den Rahmen für jedes Kind neu. Die Vorlage ist das gedruckte Blatt, dein Programm trägt nur den Namen ein.
## lines
```py
from html import escape
def songs_page(title, songs):
    items = "".join(f"<li>{escape(s)}</li>" for s in songs)
    if not songs:
        items = "<li>Nothing yet</li>"
    return f"<h1>{escape(title)}</h1><ul>{items}</ul>"
print(songs_page("New", ["Rain & Wind", "Sun"]))
print(songs_page("Old", []))
```
[en]
- `escape` makes special characters harmless.
- This is what a template does, written in Python.
- The `{% for %}`: one line for each song.
- The `{% if %}` for an empty list. An empty page only confuses people.
- (That is the text in this case.)
- The `{{ title }}`.
- `&` becomes `&amp;`. The browser shows it as `&` again.
- The second page has the same shape with other values.
[de]
- `escape` macht Sonderzeichen harmlos.
- Das macht eine Vorlage, in Python geschrieben.
- Das `{% for %}`: eine Zeile pro Lied.
- Das `{% if %}` für eine leere Liste. Eine leere Seite verwirrt nur.
- (Das ist in diesem Fall der Text.)
- Das `{{ title }}`.
- Aus `&` wird `&amp;`. Der Browser zeigt es wieder als `&`.
- Die zweite Seite hat dieselbe Form mit anderen Werten.
## mistakes
[en] **A gap without a value.** `string.Template` complains. Careful: Jinja does **not**. It silently puts in nothing, so look at your page.
[de] **Eine Lücke ohne Wert.** `string.Template` beschwert sich. Vorsicht: Jinja tut das **nicht**. Es setzt still nichts ein, schau also deine Seite an.
```py error
from string import Template

page = Template("Hello $name, you have $count letters")
print(page.substitute(name="Mia"))
```
---
[en] **The file is in the wrong place.** Flask looks for templates only in the folder `templates` next to your program. The error is called `TemplateNotFound`.
[de] **Die Datei liegt am falschen Ort.** Flask sucht Vorlagen nur im Ordner `templates` neben deinem Programm. Der Fehler heißt `TemplateNotFound`.
```py show
my_site/
    app.py
    templates/
        songs.html
    static/
        style.css
```
## turn
[en] Write `page(name, points)`. It returns `<h1>Mia</h1><p>12 points</p>`, and for 0 points `<h1>Tom</h1><p>no points yet</p>`. Print both pages.
[de] Schreib `page(name, points)`. Die Funktion gibt `<h1>Mia</h1><p>12 points</p>` zurück, und bei 0 Punkten `<h1>Tom</h1><p>no points yet</p>`. Gib beide Seiten aus.
```py starter
players = [("Mia", 12), ("Tom", 0)]

```
```py solution needs=def,return
players = [("Mia", 12), ("Tom", 0)]
def page(name, points):
    text = f"{points} points" if points else "no points yet"
    return f"<h1>{name}</h1><p>{text}</p>"
for name, points in players:
    print(page(name, points))
```
## extra | One frame for all pages | Ein Rahmen für alle Seiten
[en] Every page of a site has the same menu. With Jinja it stands only once, in `base.html`, with a gap called a **block**. The other pages say from whom they inherit and fill the block. That is inheritance, as with classes, only for pages.

Colours and fonts live in a CSS file in the folder `static`.
[de] Jede Seite einer Website hat dasselbe Menü. Mit Jinja steht es nur einmal da, in `base.html`, mit einer Lücke, die **Block** heißt. Die anderen Seiten sagen, von wem sie erben, und füllen den Block. Das ist Vererbung wie bei Klassen, nur für Seiten.

Farben und Schriften stehen in einer CSS-Datei im Ordner `static`.
```py show
<!-- templates/base.html -->
<nav><a href="/">Home</a> <a href="/songs">Songs</a></nav>
{% block content %}{% endblock %}

<!-- templates/songs.html -->
{% extends "base.html" %}
{% block content %}<h1>Songs</h1>{% endblock %}
```

# forms
## why
[en] So far your website is a poster: everybody can read it, nobody can answer. A form is a letterbox next to the poster.
[de] Bisher ist deine Website ein Plakat: Alle können es lesen, niemand kann antworten. Ein Formular ist ein Briefkasten neben dem Plakat.
## lines
```py
from urllib.parse import parse_qs
def check(body):
    form = parse_qs(body)
    name = form.get("name", [""])[0].strip()
    message = form.get("message", [""])[0].strip()
    if not name or not message:
        return 400, "Please fill in both fields"
    return 303, f"{name}: {message}"
print(check("name=Mia&message=Hello+there"))
print(check("name=Mia&message=++"))
```
[en]
- The standard library takes the form apart.
- One function that only checks. It needs no browser.
- `{'name': ['Mia'], 'message': ['Hello there']}`
- Missing fields count as empty. `strip` removes spaces at both ends.
- The same for the message.
- Something is missing:
- 400 means "your request makes no sense". And the text says what to do.
- 303 means "done, now look over there". That is the number of `redirect` after a form.
- A good form.
- Two spaces are not a message.
[de]
- Die Standardbibliothek zerlegt das Formular.
- Eine Funktion, die nur prüft. Sie braucht keinen Browser.
- `{'name': ['Mia'], 'message': ['Hello there']}`
- Fehlende Felder zählen als leer. `strip` entfernt Leerzeichen an beiden Enden.
- Dasselbe für die Nachricht.
- Etwas fehlt:
- 400 heißt „deine Anfrage ergibt keinen Sinn“. Und der Text sagt, was zu tun ist.
- 303 heißt „erledigt, schau jetzt dort“. Das ist die Zahl von `redirect` nach einem Formular.
- Ein gutes Formular.
- Zwei Leerzeichen sind keine Nachricht.
## mistakes
[en] **Forgetting that everything is text.** `"5" > "10"` is true, because letters are compared.
[de] **Vergessen, dass alles Text ist.** `"5" > "10"` ist wahr, weil Buchstaben verglichen werden.
```py run
form = {"age": "5"}
print(form["age"] > "10", int(form["age"]) > 10)
```
---
[en] **Changing things with GET.** If `/delete/3` works as a normal link, a search engine that follows all links deletes your guest book. Whatever changes something needs `POST`.
[de] **Mit GET etwas ändern.** Funktioniert `/delete/3` als normaler Link, löscht eine Suchmaschine, die allen Links folgt, dein Gästebuch. Was etwas ändert, braucht `POST`.
## turn
[en] Read the form and print the name and the age in one year, for example `Mia 13`.
[de] Lies das Formular und gib den Namen und das Alter in einem Jahr aus, zum Beispiel `Mia 13`.
```py starter
from urllib.parse import parse_qs

body = "name=Mia&age=12"

```
```py solution needs=int
from urllib.parse import parse_qs

body = "name=Mia&age=12"
form = parse_qs(body)
print(form["name"][0], int(form["age"][0]) + 1)
```
## extra | How does the website know who I am? | Woher weiß die Website, wer ich bin?
[en] HTTP forgets everything after each answer. So the server gives your browser a small note, a **cookie**, and the browser shows it again with every request. In Flask you use `session["name"] = "Mia"` like a dictionary.

The note is signed with `app.secret_key`, so nobody can change it. Everybody can **read** it, though. Do not write secrets into it.
[de] HTTP vergisst nach jeder Antwort alles. Deshalb gibt der Server deinem Browser einen kleinen Zettel, ein **Cookie**, und der Browser zeigt ihn bei jeder Anfrage wieder vor. In Flask benutzt du `session["name"] = "Mia"` wie ein Dictionary.

Der Zettel ist mit `app.secret_key` unterschrieben, also kann ihn niemand ändern. **Lesen** kann ihn aber jeder. Schreib keine Geheimnisse hinein.

# saving
## why
[en] A guest book on loose sheets is lost with the first gust of wind. A server is restarted all the time: for an update, after a power cut, by its host. Only what is in a file or a database survives.
[de] Ein Gästebuch aus losen Blättern ist beim ersten Windstoß weg. Ein Server wird ständig neu gestartet: für ein Update, nach einem Stromausfall, vom Hoster. Nur was in einer Datei oder Datenbank steht, überlebt das.
## lines
```py
import sqlite3
from contextlib import closing
def save(path, name):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS guests (name)")
        db.execute("INSERT INTO guests VALUES (?)", (name,))
        rows = db.execute("SELECT * FROM guests").fetchall()
    return len(rows)
print(save("guests.db", "Mia"))
print(save("guests.db", "Tom"))
```
[en]
- The database from the warehouse.
- `closing` closes something at the end of `with`.
- The function gets everything it needs. No global variables.
- Two in one: `closing` closes the connection, `db` itself saves the changes.
- Only the very first time is there something to create.
- A value, given separately as always.
- Everybody who is in the table.
- How many are there now?
- `1`
- `2`: the first entry has survived, although the connection was closed in between.
[de]
- Die Datenbank aus dem Lagerhaus.
- `closing` schließt etwas am Ende von `with`.
- Die Funktion bekommt alles, was sie braucht. Keine globalen Variablen.
- Zwei auf einmal: `closing` schließt die Verbindung, `db` selbst speichert die Änderungen.
- Nur beim allerersten Mal gibt es etwas anzulegen.
- Ein Wert, wie immer getrennt übergeben.
- Alle, die in der Tabelle stehen.
- Wie viele sind es jetzt?
- `1`
- `2`: Der erste Eintrag hat überlebt, obwohl die Verbindung dazwischen geschlossen war.
## mistakes
[en] **Forgetting to save.** Without `commit()` or `with db:` the change is gone when the connection closes.
[de] **Das Speichern vergessen.** Ohne `commit()` oder `with db:` ist die Änderung weg, sobald die Verbindung geschlossen wird.
```py run
import sqlite3

db = sqlite3.connect("test.db")
db.execute("CREATE TABLE IF NOT EXISTS guests (name TEXT)")
db.commit()
db.execute("INSERT INTO guests VALUES ('Mia')")
db.close()
db = sqlite3.connect("test.db")
print(db.execute("SELECT * FROM guests").fetchall())
db.close()
```
---
[en] **SQL in the middle of the page functions.** If the table changes, you have to search the whole website. Keep the database in a file of its own.
[de] **SQL mitten in den Seitenfunktionen.** Ändert sich die Tabelle, musst du die ganze Website durchsuchen. Halte die Datenbank in einer eigenen Datei.
## turn
[en] Write `newest(db, count)`. It returns the names of the last guests, the newest first, as a list. Print `newest(db, 2)`.
[de] Schreib `newest(db, count)`. Die Funktion gibt die Namen der letzten Gäste als Liste zurück, die neuesten zuerst. Gib `newest(db, 2)` aus.
```py starter
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE guests (id INTEGER PRIMARY KEY, name TEXT)")
for name in ("Mia", "Tom", "Ann"):
    db.execute("INSERT INTO guests (name) VALUES (?)", (name,))

```
```py solution needs=def,LIMIT
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE guests (id INTEGER PRIMARY KEY, name TEXT)")
for name in ("Mia", "Tom", "Ann"):
    db.execute("INSERT INTO guests (name) VALUES (?)", (name,))
def newest(db, count):
    sql = "SELECT name FROM guests ORDER BY id DESC LIMIT ?"
    rows = db.execute(sql, (count,))
    return [name for (name,) in rows]
print(newest(db, 2))
```
## extra | Answers for programs: an API | Antworten für Programme: eine API
[en] Not only people visit websites. If a function returns a dictionary, Flask sends it as **JSON**. Such an address is called an **API**, and other programs can read it, for example your own from the telegraph office.
[de] Nicht nur Menschen besuchen Websites. Gibt eine Funktion ein Dictionary zurück, schickt Flask es als **JSON**. So eine Adresse heißt **API**, und andere Programme können sie lesen, zum Beispiel deine eigenen aus dem Telegrafenamt.
```py show
@app.route("/api/guests")
def api_guests():
    return {"guests": all_guests()}
```

# security
## why
[en] You lock your front door although nearly everybody is honest. A website has a door to the whole world, and some of the visitors are not even people but programs that try every handle, day and night.
[de] Du schließt deine Haustür ab, obwohl fast alle ehrlich sind. Eine Website hat eine Tür zur ganzen Welt, und ein Teil des Besuchs sind nicht einmal Menschen, sondern Programme, die Tag und Nacht an jeder Klinke rütteln.
## lines
```py
from html import escape
LIMIT = 20
def clean(name, message):
    name, message = name.strip(), message.strip()
    if not name or not message:
        raise ValueError("both fields are needed")
    if len(message) > LIMIT:
        raise ValueError("too long")
    return f"<b>{escape(name)}</b>: {escape(message)}"
print(clean("Mia", "I <3 radio"))
```
[en]
- For the way **out**, into the page.
- Limits belong at the top, with a name.
- One place through which everything has to go.
- Spaces at both ends are never wanted.
- Rule one: nothing empty.
- An error with a text that can be shown to the visitor.
- Rule two: nothing endless. Somebody **will** try a million letters.
- That is an error, too.
- Only the fixed parts are HTML. What the visitor wrote is made harmless.
- `<b>Mia</b>: I &lt;3 radio`
[de]
- Für den Weg **hinaus**, in die Seite.
- Grenzen gehören nach oben, mit einem Namen.
- Eine einzige Stelle, durch die alles muss.
- Leerzeichen an beiden Enden will niemand.
- Regel eins: nichts Leeres.
- Ein Fehler mit einem Text, den man den Leuten zeigen kann.
- Regel zwei: nichts Endloses. Irgendwer **wird** es mit einer Million Buchstaben versuchen.
- Auch das ist ein Fehler.
- Nur die festen Teile sind HTML. Was von außen kommt, wird harmlos gemacht.
- `<b>Mia</b>: I &lt;3 radio`
## mistakes
[en] **Escaping twice or too early.** Store the text as it was written, and escape it only when it goes into the page. Otherwise strange characters appear.
[de] **Doppelt oder zu früh entschärfen.** Speichere den Text so, wie er geschrieben wurde, und entschärfe ihn erst auf dem Weg in die Seite. Sonst tauchen seltsame Zeichen auf.
```py run
from html import escape

print(escape(escape("Tom & Mia")))
```
---
[en] **Hiding instead of checking.** A button that is not shown can still be "pressed": anybody can send the request by hand. The server has to ask every time whether this person is allowed to do it.
[de] **Verstecken statt prüfen.** Auch ein Knopf, den man nicht sieht, lässt sich „drücken“: Jeder kann die Anfrage von Hand schicken. Der Server muss jedes Mal fragen, ob diese Person das darf.
## turn
[en] Print each message so that it is harmless in a page, and at most **10** letters long. Shorten it **before** you escape it.
[de] Gib jede Nachricht so aus, dass sie in einer Seite harmlos ist, und höchstens **10** Zeichen lang. Kürze **vor** dem Entschärfen.
```py starter
messages = ["<b>Hi</b>", "Fish & chips for everybody"]

```
```py solution needs=escape,print
from html import escape
messages = ["<b>Hi</b>", "Fish & chips for everybody"]
for message in messages:
    print(escape(message[:10]))
```
## extra | What is a hash with a salt? | Was ist ein Hash mit Salt?
[en] A **hash** turns every text into a number that looks like chance. From the text to the number is easy, back again is impossible. So the server can check a password without knowing it: it hashes the typed word and compares.

But the word `123456` has the same hash everywhere, and there are lists of the hashes of all common words. That is why every person gets a random **salt** that is mixed in. And `scrypt` is slow on purpose: one attempt costs nothing, a thousand million attempts take years.
[de] Ein **Hash** macht aus jedem Text eine Zahl, die wie Zufall aussieht. Vom Text zur Zahl ist es leicht, zurück geht es nicht. So kann der Server ein Passwort prüfen, ohne es zu kennen: Er hasht das getippte Wort und vergleicht.

Aber `123456` hat überall denselben Hash, und es gibt Listen mit den Hashes aller gängigen Wörter. Deshalb bekommt jede Person ein zufälliges **Salt**, das hineingemischt wird. Und `scrypt` ist absichtlich langsam: Ein Versuch kostet nichts, eine Milliarde Versuche dauern Jahre.
