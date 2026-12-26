# http
## why
[en] You write a letter to an office: address on top, your question inside, and an answer comes back. When you open a website, exactly this happens, only that the letters need a few thousandths of a second.
[de] Du schreibst einen Brief an ein Amt: oben die Adresse, innen deine Frage, und es kommt eine Antwort zurück. Öffnest du eine Website, passiert genau das, nur dass die Briefe wenige Tausendstelsekunden brauchen.
## lines
```py
from urllib.parse import parse_qs, urlencode, urlsplit

query = urlencode({"to": "Gull Island", "max": 3})
url = "https://harbour.example/departures?" + query
parts = urlsplit(url)
print(parts.scheme, parts.hostname)
print(parts.path)
print(parts.query)
print(parse_qs(parts.query))
```
[en]
- Tools for taking addresses apart and building them.
- A dictionary becomes the part behind the question mark.
- The complete address.
- Take it apart again.
- `https` is the language with encryption, then comes the name of the computer.
- The path: which "room" on this computer?
- The question. A space has become a `+`, and `&` separates the entries.
- The server reads it like this. All values are lists, because a name may appear several times.
[de]
- Werkzeuge, um Adressen zu zerlegen und zu bauen.
- Aus einem Dictionary wird der Teil hinter dem Fragezeichen.
- Die vollständige Adresse.
- Und wieder zerlegen.
- `https` ist die Sprache mit Verschlüsselung, dann kommt der Name des Computers.
- Der Pfad: Welches "Zimmer" auf diesem Computer?
- Die Frage. Aus dem Leerzeichen ist ein `+` geworden, und `&` trennt die Einträge.
- So liest es der Server. Alle Werte sind Listen, denn ein Name darf mehrmals vorkommen.
## mistakes
[en] **Gluing the address together yourself.** The `&` in the name is read as a separator, and half of the name is lost.
[de] **Die Adresse selbst zusammenkleben.** Das `&` im Namen wird als Trennzeichen gelesen, und der halbe Name geht verloren.
```py run
from urllib.parse import parse_qs, urlencode
name = "Tea & Co"
print(parse_qs("shop=" + name))
print(parse_qs(urlencode({"shop": name})))
```
---
[en] **Sending secrets with GET.** Addresses end up in logbooks and in the history of the browser. Passwords belong in the body of a `POST` or in a header, and always with `https`.
[de] **Geheimnisse mit GET schicken.** Adressen landen in Logbüchern und im Verlauf des Browsers. Passwörter gehören in den Body eines `POST` oder in einen Header, und immer mit `https`.
## turn
[en] Build the address `https://harbour.example/search?q=big+boat&page=2` with `urlencode`, and print it.
[de] Bau mit `urlencode` die Adresse `https://harbour.example/search?q=big+boat&page=2` und gib sie aus.
```py starter
from urllib.parse import urlencode

base = "https://harbour.example/search"
question = {"q": "big boat", "page": 2}

```
```py solution needs=urlencode(
from urllib.parse import urlencode

base = "https://harbour.example/search"
question = {"q": "big boat", "page": 2}
print(base + "?" + urlencode(question))
```
## extra | What the numbers mean | Was die Zahlen bedeuten
[en] The first digit of the status code tells almost everything:

- **2xx:** it worked
- **3xx:** you will find it somewhere else (redirect)
- **4xx:** **your** request is wrong: 401 log in first, 403 forbidden, 404 not there, 429 too many questions
- **5xx:** the **server** has a problem. Try again later.
[de] Die erste Ziffer des Statuscodes verrät fast alles:

- **2xx:** hat geklappt
- **3xx:** das findest du woanders (Weiterleitung)
- **4xx:** **deine** Anfrage stimmt nicht: 401 erst anmelden, 403 verboten, 404 gibt es nicht, 429 zu viele Fragen
- **5xx:** der **Server** hat ein Problem. Versuch es später noch einmal.
```py run
from http import HTTPStatus

for code in (200, 404, 429, 503):
    print(code, HTTPStatus(code).phrase)
print(HTTPStatus.NOT_FOUND.is_client_error)
```
[en] HTTP knows more verbs than `GET` and `POST`: `PUT` replaces something, `PATCH` changes a part of it, and `DELETE` removes it.
[de] HTTP kennt mehr Verben als `GET` und `POST`: `PUT` ersetzt etwas, `PATCH` ändert einen Teil davon, und `DELETE` entfernt es.

# request
## why
[en] Weather, bus times, exchange rates: somebody out there knows it already, and your program only has to ask. With three lines, it is connected to the whole world.
[de] Wetter, Busfahrzeiten, Wechselkurse: Irgendjemand da draußen weiß es schon, und dein Programm muss nur fragen. Mit drei Zeilen ist es mit der ganzen Welt verbunden.
## lines
```py show
import json
from urllib.request import Request, urlopen

url = "https://harbour.example/letters"
body = json.dumps({"text": "Hello"}).encode("utf-8")
headers = {"Content-Type": "application/json"}
request = Request(url, data=body, headers=headers)
with urlopen(request, timeout=5) as response:
    answer = json.load(response)
print(answer["id"])
```
[en]
- Almost all APIs speak JSON.
- `Request` is the letter, `urlopen` is the postman.
- Where to?
- The content. Only bytes travel over the network, therefore `encode`.
- Notes on the envelope: this is JSON.
- As soon as `data` is there, a `GET` becomes a `POST`.
- Send it and wait for the answer, five seconds at most. `with` closes the connection.
- The answer behaves like an open file.
- And now it is an ordinary dictionary.
[de]
- Fast alle APIs sprechen JSON.
- `Request` ist der Brief, `urlopen` bringt ihn zur Post.
- Wohin?
- Der Inhalt. Durchs Netz reisen nur Bytes, darum `encode`.
- Hinweise auf dem Umschlag: Das hier ist JSON.
- Sobald `data` da ist, wird aus einem `GET` ein `POST`.
- Abschicken und auf die Antwort warten, höchstens fünf Sekunden. `with` schließt die Verbindung.
- Die Antwort verhält sich wie eine offene Datei.
- Und jetzt ist sie ein gewöhnliches Dictionary.
## mistakes
[en] **No timeout.** If the server does not answer, your program may wait for minutes or forever. Always give one.
[de] **Kein timeout.** Antwortet der Server nicht, wartet dein Programm womöglich minutenlang oder ewig. Gib immer eins an.
---
[en] **Bytes instead of text.** `read()` gives bytes, you can tell by the `b`. `decode` turns them into text.
[de] **Bytes statt Text.** `read()` liefert Bytes, das erkennst du am `b`. `decode` macht Text daraus.
```py error
answer = b"Hello from the pier"
print("Answer: " + answer)
```
## turn
[en] This is what a server has sent. Print the temperature of the city.
[de] Das hat ein Server geschickt. Gib die Temperatur der Stadt aus.
```py starter
import json

body = b'{"city": "Kiel", "now": {"temp": 14, "wind": 30}}'

```
```py solution needs=json.loads
import json

body = b'{"city": "Kiel", "now": {"temp": 14, "wind": 30}}'
print(json.loads(body)["now"]["temp"])
```
## extra | Taking data apart carefully | Daten vorsichtig zerlegen
[en] The answer comes from outside, so do not trust it blindly. Put the unpacking into a function of its own. It turns the foreign data into your **own** object, and everything else in the program only knows this object.
[de] Die Antwort kommt von außen, also vertrau ihr nicht blind. Steck das Auspacken in eine eigene Funktion. Sie macht aus den fremden Daten dein **eigenes** Objekt, und der Rest des Programms kennt nur dieses.
```py run
from dataclasses import dataclass

@dataclass
class Weather:
    city: str
    degrees: float

def read_weather(data):
    try:
        return Weather(str(data["city"]), float(data["now"]["temp"]))
    except (KeyError, TypeError, ValueError):
        return None

print(read_weather({"city": "Kiel", "now": {"temp": "14.5"}}))
print(read_weather({"city": "Kiel", "now": None}))
```
[en] If the service changes its answers one day, you only have to repair one place. And you can test this function without any internet.
[de] Ändert der Dienst eines Tages seine Antworten, musst du nur eine Stelle reparieren. Und testen kannst du diese Funktion ganz ohne Internet.

# failure
## why
[en] Your program works at home, but in a train tunnel it crashes. With the network, failure is not the exception but everyday life. A good program expects it and says something helpful.
[de] Zu Hause läuft dein Programm, im Tunnel stürzt es ab. Beim Netz ist Scheitern nicht die Ausnahme, sondern Alltag. Ein gutes Programm rechnet damit und sagt etwas Hilfreiches.
## lines
```py
from urllib.error import HTTPError, URLError

def explain(error):
    try:
        raise error
    except HTTPError as problem:
        return f"server said {problem.code}"
    except URLError as problem:
        return f"no connection: {problem.reason}"
    except TimeoutError:
        return "too slow"

print(explain(HTTPError("url", 404, "Not Found", {}, None)))
print(explain(URLError("no route")), "|", explain(TimeoutError()))
```
[en]
- The two kinds of errors of `urllib`.
- We try out all branches without a network.
- Here `urlopen(...)` would normally stand.
- We raise the error ourselves.
- The special one first: the server has answered, but with a refusal.
- 404: do not try again. 503: perhaps later.
- The general one: nobody was reached.
- `reason` says why.
- Nobody answered in time.
- Trying again can help here.
- An artificial 404.
- The two other cases.
[de]
- Die beiden Fehlerarten von `urllib`.
- Wir probieren alle Zweige ohne Netz aus.
- Hier stünde normalerweise `urlopen(...)`.
- Den Fehler lösen wir selbst aus.
- Der besondere zuerst: Der Server hat geantwortet, aber abgelehnt.
- 404: nicht noch einmal versuchen. 503: vielleicht später.
- Der allgemeine: Niemand war zu erreichen.
- `reason` sagt, warum.
- Niemand hat rechtzeitig geantwortet.
- Hier kann ein neuer Versuch helfen.
- Ein künstlicher 404.
- Die beiden anderen Fälle.
## mistakes
[en] **Trying again whatever happens.** A 404 stays a 404. Trying again only makes sense for timeouts, missing connections and 5xx. And there must be a limit.
[de] **Immer wieder versuchen, egal was ist.** Ein 404 bleibt ein 404. Neue Versuche sind nur bei Timeouts, fehlender Verbindung und 5xx sinnvoll. Und es muss eine Grenze geben.
```py run
def should_retry(code):
    return code == 429 or code >= 500

print([code for code in (400, 404, 429, 500, 503) if should_retry(code)])
```
---
[en] **Showing the user the traceback.** They cannot do anything with it. Better: "No connection. Your data from 14:30 is shown." The details belong in the log.
[de] **Den Traceback anzeigen.** Damit kann niemand etwas anfangen. Besser: "Keine Verbindung. Du siehst die Daten von 14:30 Uhr." Die Einzelheiten gehören ins Log.
## turn
[en] `load` fails sometimes. Write `load_or(default)`: it returns the result of `load()`, or `default` in case of an `OSError`.
[de] `load` scheitert manchmal. Schreib `load_or(default)`: Es liefert das Ergebnis von `load()` oder bei einem `OSError` den Wert `default`.
```py starter
answers = iter(["sunny", None])

def load():
    answer = next(answers)
    if answer is None:
        raise OSError("no line")
    return answer


print(load_or("unknown"), load_or("unknown"))
```
```py solution needs=except+OSError
answers = iter(["sunny", None])

def load():
    answer = next(answers)
    if answer is None:
        raise OSError("no line")
    return answer

def load_or(default):
    try:
        return load()
    except OSError:
        return default

print(load_or("unknown"), load_or("unknown"))
```
## extra | Waiting longer each time | Jedes Mal länger warten
[en] If a server is overloaded, and a thousand programs all come back after exactly one second, it falls over again. So double the time after each attempt, and add a bit of chance, so that not everybody comes at once.
[de] Ist ein Server überlastet und tausend Programme kommen alle nach genau einer Sekunde wieder, fällt er gleich wieder um. Verdopple darum die Zeit nach jedem Versuch und gib etwas Zufall dazu, damit nicht alle gleichzeitig kommen.
```py run
import random

random.seed(1)
for attempt in range(5):
    wait = min(30, 2 ** attempt)
    print(attempt + 1, "wait", wait, "s, really", 1 <= wait * random.uniform(1, 1.5) <= 45)
```
[en] This is called **exponential backoff with jitter**. If the answer contains a header `Retry-After`, obey it: the server tells you itself when you may come back.
[de] Das heißt **exponentielles Backoff mit Jitter**. Enthält die Antwort einen Header `Retry-After`, halte dich daran: Der Server sagt dir selbst, wann du wiederkommen darfst.

# requests
## why
[en] You can mix the dough yourself or buy it ready-made. Both make good bread. `requests` is the ready-made dough: less work for the same thing, but one more package that you have to install and keep up to date.
[de] Den Teig kannst du selbst kneten oder fertig kaufen. Beides ergibt gutes Brot. `requests` ist der fertige Teig: weniger Arbeit für dasselbe, dafür ein Paket mehr, das du installieren und aktuell halten musst.
## lines
```py show
import requests

with requests.Session() as session:
    session.headers["User-Agent"] = "harbour-school/1.0"
    answer = session.get(URL, params={"max": 3}, timeout=5)
    answer.raise_for_status()
    ferries = answer.json()
    answer = session.post(URL, json={"text": "Hi"}, timeout=5)
print(answer.status_code, len(ferries))
```
[en]
- Not part of Python: `python -m pip install requests`.
- A session keeps the connection open for several requests. That is faster.
- Tell the server which program is asking. That is polite.
- `params` builds the question mark part. `timeout` is needed here, too!
- Turns 4xx and 5xx into an exception. Otherwise you would not notice them.
- Directly as a dictionary or a list.
- `json=` converts and also sets the right header.
- 201 means "created".
[de]
- Nicht Teil von Python: `python -m pip install requests`.
- Eine Session hält die Verbindung für mehrere Anfragen offen. Das ist schneller.
- Sag dem Server, welches Programm fragt. Das ist höflich.
- `params` baut den Teil hinter dem Fragezeichen. `timeout` braucht es auch hier!
- Macht aus 4xx und 5xx eine Ausnahme. Sonst würdest du sie nicht bemerken.
- Direkt als Dictionary oder Liste.
- `json=` wandelt um und setzt auch gleich den richtigen Header.
- 201 heißt "angelegt".
## mistakes
[en] **Believing that no error means success.** `requests.get` raises **no** exception for a 404. Either `raise_for_status()`, or check `answer.ok`.
[de] **Glauben, ohne Fehler sei alles gut.** `requests.get` löst bei einem 404 **keine** Ausnahme aus. Nimm `raise_for_status()` oder prüfe `answer.ok`.
```py show
answer = requests.get(url, timeout=5)
print(answer.json()["price"])      # KeyError, far from the cause
```
---
[en] **Naming your own file requests.py.** Then `import requests` finds your file and not the package.
[de] **Die eigene Datei requests.py nennen.** Dann findet `import requests` deine Datei und nicht das Paket.
## turn
[en] A small imitation: complete `raise_for_status`. For codes from 400 on, it raises a `ValueError` with the code as its text.
[de] Eine kleine Nachbildung: Vervollständige `raise_for_status`. Ab Code 400 löst es einen `ValueError` mit dem Code als Text aus.
```py starter
class Answer:
    def __init__(self, status_code):
        self.status_code = status_code

    def raise_for_status(self):
        pass

for code in (200, 404):
    try:
        Answer(code).raise_for_status()
        print("fine")
    except ValueError as error:
        print("error", error)
```
```py solution needs=raise+ValueError
class Answer:
    def __init__(self, status_code):
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise ValueError(self.status_code)

for code in (200, 404):
    try:
        Answer(code).raise_for_status()
        print("fine")
    except ValueError as error:
        print("error", error)
```
## extra | Testing without internet | Testen ohne Internet
[en] Tests should not depend on whether a foreign server is running today. So hand the function that fetches the data in from outside. For the test, you give it a fake one.
[de] Tests sollten nicht davon abhängen, ob heute ein fremder Server läuft. Gib darum die Funktion, die die Daten holt, von außen hinein. Für den Test nimmst du eine falsche.
```py run
def next_ferry(fetch):
    ferries = fetch("/departures")
    return min(ferries, key=lambda f: f["time"])["to"]

def fake_fetch(path):
    return [{"time": "09:30", "to": "Oslo"}, {"time": "08:15", "to": "Kiel"}]

assert next_ferry(fake_fetch) == "Kiel"
print("tested without a network")
```
[en] In the real program you call `next_ferry(real_fetch)`. PyQuest tests its online high scores in the same way, with a small server on your own computer.
[de] Im echten Programm rufst du `next_ferry(real_fetch)` auf. PyQuest testet seine Online-Bestenliste genauso, mit einem kleinen Server auf deinem eigenen Computer.

# manners
## why
[en] The other server belongs to somebody. They pay for electricity and work, and let you in as a guest. Whoever rings the bell every second is soon standing in front of a locked door.
[de] Der andere Server gehört jemandem. Der zahlt Strom und Arbeit und lässt dich als Gast herein. Wer jede Sekunde klingelt, steht bald vor verschlossener Tür.
## lines
```py
import time

class Polite:
    def __init__(self, fetch, keep=60):
        self.fetch, self.keep, self.memory = fetch, keep, {}

    def get(self, path):
        when, answer = self.memory.get(path, (0, None))
        if answer is None or time.time() - when > self.keep:
            answer = self.fetch(path)
            self.memory[path] = (time.time(), answer)
        return answer

api = Polite(lambda path: print("asking", path) or "sunny")
print(api.get("/kiel"), api.get("/kiel"))
```
[en]
- For the time.
- A wrapper around any function that fetches something.
- `keep` says for how many seconds an answer is good.
- A memory from the path to time and answer.
- Whoever uses it notices nothing of the memory.
- Do we have something already? Otherwise begin with 0 and nothing.
- Nothing there, or too old?
- Only then do we really ask.
- Note down when that was.
- From the server or from the memory.
- For trying out: a fake server that reports each request.
- Two questions, but only one request.
[de]
- Für die Uhrzeit.
- Eine Hülle um eine beliebige Funktion, die etwas holt.
- `keep` sagt, wie viele Sekunden eine Antwort gut ist.
- Ein Gedächtnis vom Pfad zu Zeit und Antwort.
- Wer es benutzt, merkt vom Gedächtnis nichts.
- Haben wir schon etwas? Sonst beginne mit 0 und nichts.
- Nichts da oder zu alt?
- Erst dann fragen wir wirklich.
- Notieren, wann das war.
- Vom Server oder aus dem Gedächtnis.
- Zum Ausprobieren: ein falscher Server, der jede Anfrage meldet.
- Zwei Fragen, aber nur eine Anfrage.
## mistakes
[en] **The key in the code.** Then it is on GitHub sooner or later, and somebody else uses it at your expense. Take an environment variable, as in the town hall.
[de] **Der Schlüssel im Code.** Dann liegt er früher oder später auf GitHub, und jemand anders benutzt ihn auf deine Kosten. Nimm eine Umgebungsvariable, wie im Rathaus.
---
[en] **Sending more than necessary.** For the weather, the city is enough. Name, address and exact position are nobody's business. What you do not send cannot be stolen either.
[de] **Mehr schicken als nötig.** Fürs Wetter genügt die Stadt. Name, Adresse und genauer Standort gehen niemanden etwas an. Was du nicht schickst, kann auch nicht gestohlen werden.
```py run
person = {"name": "Mia", "street": "Elm 4", "city": "Kiel"}
allowed = ("city",)
print({key: person[key] for key in allowed})
```
## turn
[en] An API allows only 3 questions. Write `ask(n)`: it returns `ok` as long as questions are left, and then `wait`.
[de] Eine API erlaubt nur 3 Fragen. Schreib `ask(n)`: Es gibt `ok` zurück, solange noch Fragen übrig sind, und danach `wait`.
```py starter
LIMIT = 3
asked = []


print([ask(n) for n in range(5)])
```
```py solution needs=def+ask,LIMIT:
LIMIT = 3
asked = []

def ask(n):
    if len(asked) >= LIMIT:
        return "wait"
    asked.append(n)
    return "ok"

print([ask(n) for n in range(5)])
```
## extra | Reading websites | Websites auslesen
[en] If there is no API, some people take the data directly from the web page ("scraping"). Before that, look at three things: the terms of use, the file `robots.txt`, and whether you would be a burden. Python can read this file for you:
[de] Gibt es keine API, holen manche die Daten direkt aus der Webseite ("Scraping"). Sieh dir vorher drei Dinge an: die Nutzungsbedingungen, die Datei `robots.txt` und ob du zur Last fällst. Diese Datei kann Python für dich lesen:
```py run
from urllib.robotparser import RobotFileParser

rules = RobotFileParser()
rules.parse(["User-agent: *", "Disallow: /private/", "Crawl-delay: 5"])
print(rules.can_fetch("my-bot", "/departures"))
print(rules.can_fetch("my-bot", "/private/list"))
print("seconds between two visits:", rules.crawl_delay("my-bot"))
```
[en] And say who you are, in the header `User-Agent`. Then somebody can write to you instead of locking you out.
[de] Und sag im Header `User-Agent`, wer du bist. Dann kann man dir schreiben, statt dich auszusperren.
