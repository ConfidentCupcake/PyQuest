# server | How a website works | Wie eine Website funktioniert
[en]
When you open a page, two programs talk to each other. Your browser sends a **request**: "GET /menu". Somewhere a **server** waits for it and sends a **response**: a status such as `200` and a text. The browser paints that text on the screen.

At the telegraph office you were the one who asks. Now you build the other side: the program that answers.
[de]
Wenn du eine Seite öffnest, reden zwei Programme miteinander. Dein Browser schickt eine **Anfrage** (*request*): „GET /menu“. Irgendwo wartet ein **Server** darauf und schickt eine **Antwort** (*response*): einen Status wie `200` und einen Text. Diesen Text malt der Browser auf den Bildschirm.

Im Telegrafenamt warst du die Seite, die fragt. Jetzt baust du die andere: das Programm, das antwortet.
```py run
def answer(path):
    if path == "/":
        return 200, "Welcome to the radio house"
    if path == "/news":
        return 200, "It is raining"
    return 404, "Nothing here"

for path in ["/", "/news", "/cats"]:
    print(path, *answer(path))
```
[en]
That is the heart of every web server: an address goes in, a status and a text come out.
[de]
Das ist das Herz jedes Webservers: Eine Adresse geht hinein, ein Status und ein Text kommen heraus.
---
[en]
Nobody writes the listening and the sending again every time. **Flask** is a small library that does it for you. It is not part of Python: install it in the terminal with `pip install flask`.
[de]
Das Lauschen und Senden schreibt niemand jedes Mal neu. **Flask** ist eine kleine Bibliothek, die dir das abnimmt. Sie gehört nicht zu Python: Installiere sie im Terminal mit `pip install flask`.
```py show
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Welcome to the radio house"

if __name__ == "__main__":
    app.run(debug=True)
```
[en]
Start the program and open `http://127.0.0.1:5000` in your browser. `127.0.0.1` always means "this computer", and `5000` is the number of the door, the **port**. Only you can see the page.

With `debug=True` the server restarts by itself when you save the file.
[de]
Starte das Programm und öffne `http://127.0.0.1:5000` im Browser. `127.0.0.1` heißt immer „dieser Computer“, und `5000` ist die Nummer der Tür, der **Port**. Nur du kannst die Seite sehen.

Mit `debug=True` startet der Server von selbst neu, wenn du die Datei speicherst.

# routes | Addresses and functions | Adressen und Funktionen
[en]
`@app.route("/news")` is a decorator. It writes into a list: "For this address, call this function." Here is a tiny Flask in ten lines, so that you see there is no magic in it:
[de]
`@app.route("/news")` ist ein Dekorator. Er schreibt in eine Liste: „Für diese Adresse ruf diese Funktion auf.“ Hier ist ein winziges Flask in zehn Zeilen, damit du siehst, dass keine Magie dahintersteckt:
```py run
routes = {}

def route(path):
    def remember(function):
        routes[path] = function
        return function
    return remember

@route("/")
def home():
    return "Welcome"

@route("/news")
def news():
    return "It is raining"

print(routes["/news"]())
```
---
[en]
An address may contain a gap. Whatever stands there arrives as a parameter. `<int:number>` only accepts whole numbers and converts them at once.
[de]
Eine Adresse darf eine Lücke haben. Was dort steht, kommt als Parameter an. `<int:number>` nimmt nur ganze Zahlen an und wandelt sie gleich um.
```py show
@app.route("/song/<int:number>")
def song(number):
    if number >= len(SONGS):
        return "No such song", 404
    return SONGS[number]

@app.route("/hello/<name>")
def hello(name):
    return f"Hello {name}!"
```
[en]
`/song/3` calls `song(3)`. For `/song/abc` no address fits, and Flask answers `404` by itself. With a second value after the text, you choose the status yourself.
[de]
`/song/3` ruft `song(3)` auf. Zu `/song/abc` passt keine Adresse, und Flask antwortet von selbst mit `404`. Mit einem zweiten Wert hinter dem Text bestimmst du den Status selbst.

# templates | Pages from templates | Seiten aus Vorlagen
[en]
A page is written in **HTML**: text with tags such as `<h1>` for a heading and `<p>` for a paragraph. If you glue HTML together in Python, it soon looks terrible. So the page gets a file of its own in the folder `templates`, with gaps in it.
[de]
Eine Seite wird in **HTML** geschrieben: Text mit Tags wie `<h1>` für eine Überschrift und `<p>` für einen Absatz. Klebst du HTML in Python zusammen, sieht das bald schrecklich aus. Deshalb bekommt die Seite eine eigene Datei im Ordner `templates`, mit Lücken darin.
```py show
<!-- templates/songs.html -->
<h1>{{ title }}</h1>
<ul>
  {% for song in songs %}
    <li>{{ song }}</li>
  {% endfor %}
</ul>
```
```py show
from flask import render_template

@app.route("/songs")
def songs():
    return render_template("songs.html", title="Our songs", songs=SONGS)
```
[en]
`{{ }}` puts a value in, `{% %}` is for `for` and `if`. The language of these templates is called **Jinja**.
[de]
`{{ }}` setzt einen Wert ein, `{% %}` ist für `for` und `if` da. Die Sprache dieser Vorlagen heißt **Jinja**.
---
[en]
Python has a simple kind of template, too. It shows the idea: one page, many values.
[de]
Auch Python selbst hat einfache Vorlagen. Sie zeigen die Idee: eine Seite, viele Werte.
```py predict
from string import Template

page = Template("<h1>$name</h1><p>$count songs</p>")
print(page.substitute(name="Mia", count=3))
print(page.substitute(name="Tom", count=0))
```

# forms | Forms: the visitor answers | Formulare: Jetzt antwortet der Besuch
[en]
A form in HTML has input fields with a `name`. A click on the button sends them to the server, usually with the method `POST`. `GET` fetches something, `POST` changes something.
[de]
Ein Formular in HTML hat Eingabefelder mit einem `name`. Ein Klick auf den Knopf schickt sie an den Server, meistens mit der Methode `POST`. `GET` holt etwas, `POST` ändert etwas.
```py show
<form method="post">
  <input name="visitor">
  <input name="message">
  <button>Send</button>
</form>
```
```py show
from flask import redirect, request

@app.route("/guests", methods=["GET", "POST"])
def guests():
    if request.method == "POST":
        entries.append(request.form["message"])
        return redirect("/guests")
    return render_template("guests.html", entries=entries)
```
[en]
After saving, `redirect` sends the browser back to the normal page. Without it, pressing F5 would send the form a second time.
[de]
Nach dem Speichern schickt `redirect` den Browser zur normalen Seite zurück. Ohne das würde F5 das Formular ein zweites Mal abschicken.
---
[en]
On its way a form looks like this: `visitor=Mia&message=Nice+day%21`. The standard library can read it. Notice that every value is a **list**, because a name may appear several times, and that all values are text.
[de]
Unterwegs sieht ein Formular so aus: `visitor=Mia&message=Nice+day%21`. Die Standardbibliothek kann das lesen. Beachte, dass jeder Wert eine **Liste** ist, weil ein Name mehrmals vorkommen darf, und dass alles Text ist.
```py run
from urllib.parse import parse_qs

body = "visitor=Mia&message=Nice+day%21&stars=5"
form = parse_qs(body)
print(form["message"])
print(int(form["stars"][0]) + 1)
```

# saving | Remembering things | Sich etwas merken
[en]
`entries = []` lives in the memory. When the server restarts, all of it is gone. A website belongs together with a database, and you already know one from the warehouse: SQLite.
[de]
`entries = []` lebt im Arbeitsspeicher. Startet der Server neu, ist alles weg. Zu einer Website gehört eine Datenbank, und eine kennst du schon aus dem Lagerhaus: SQLite.
```py run
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE guests (id INTEGER PRIMARY KEY, name TEXT, message TEXT)")

def add_guest(name, message):
    with db:
        db.execute("INSERT INTO guests (name, message) VALUES (?, ?)", (name, message))

def all_guests():
    return db.execute("SELECT name, message FROM guests ORDER BY id DESC").fetchall()

add_guest("Mia", "Lovely place")
add_guest("Tom", "It's raining")
print(all_guests())
```
[en]
Not a word about Flask in it. The website only calls `add_guest` and `all_guests`. So you can test the two functions without any browser.
[de]
Von Flask steht darin kein Wort. Die Website ruft nur `add_guest` und `all_guests` auf. So kannst du die beiden Funktionen ganz ohne Browser testen.
---
[en]
In a real server, several visitors may come at the same time. That is why every request opens its own connection and closes it afterwards.
[de]
In einem echten Server kommen vielleicht mehrere Leute gleichzeitig. Deshalb öffnet jede Anfrage ihre eigene Verbindung und schließt sie danach wieder.
```py show
from contextlib import closing

def all_guests():
    with closing(sqlite3.connect("guests.db")) as db:
        return db.execute("SELECT name, message FROM guests ORDER BY id DESC").fetchall()
```

# security | Never trust a visitor | Trau niemandem, der zu Besuch kommt
[en]
Everything that comes from outside can be anything. Somebody writes `<script>` into your guest book. If you put that into the page as it is, the browser of **every** visitor runs it. This attack is called **cross-site scripting**, XSS.

The cure: turn the special characters into harmless ones. Jinja does that by itself in every `{{ }}`.
[de]
Was von außen kommt, kann alles Mögliche sein. Jemand schreibt `<script>` in dein Gästebuch. Setzt du das unverändert in die Seite, führt es der Browser **jeder** Person aus, die sie öffnet. Dieser Angriff heißt **Cross-Site-Scripting**, kurz XSS.

Das Gegenmittel: Mach aus den Sonderzeichen harmlose. Jinja tut das in jedem `{{ }}` von selbst.
```py run
from html import escape

message = "<script>alert('gotcha')</script>"
print(escape(message))
```
---
[en]
A short list for every website:

- **Values** go into SQL only through `?`, and into HTML only through `{{ }}`.
- **Check on the server.** What the page checks in the browser can be left out by anybody.
- **Never store passwords** as they are, only a hash with a salt. Better still: leave the login to somebody who does nothing else.
- **`debug=True` never on the internet.** The error page of Flask lets a visitor run Python on your computer.
- **Secrets do not belong in the code**, and never on GitHub.
[de]
Eine kurze Liste für jede Website:

- **Werte** kommen in SQL nur über `?` und in HTML nur über `{{ }}`.
- **Prüfe auf dem Server.** Was die Seite im Browser prüft, kann jeder weglassen.
- **Speichere nie Passwörter**, wie sie sind, nur einen Hash mit Salt. Noch besser: Überlass die Anmeldung jemandem, der nichts anderes macht.
- **`debug=True` nie im Internet.** Über die Fehlerseite von Flask kann ein Besucher auf deinem Computer Python ausführen.
- **Geheimnisse gehören nicht in den Code** und nie auf GitHub.
```py run
import hashlib
import secrets

def store(password):
    salt = secrets.token_bytes(16)
    return salt, hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)

def right(password, salt, saved):
    new = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return secrets.compare_digest(new, saved)

salt, saved = store("rainbow")
print(right("rainbow", salt, saved), right("Rainbow", salt, saved))
```
