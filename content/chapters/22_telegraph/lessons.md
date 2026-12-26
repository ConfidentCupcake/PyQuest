# http | Question and answer | Frage und Antwort
[en]
The web works with letters. Your program sends a **request** to an address (URL), a server sends a **response**. The language of these letters is **HTTP**.

- `GET` asks for something, `POST` sends something
- the **status code** says how it went: 200 fine, 404 not found, 500 the server has a problem
- the **body** contains the answer
[de]
Das Web arbeitet mit Briefen. Dein Programm schickt eine **Anfrage** (Request) an eine Adresse (URL), ein Server schickt eine **Antwort** (Response). Die Sprache dieser Briefe heißt **HTTP**.

- `GET` fragt nach etwas, `POST` schickt etwas
- der **Statuscode** sagt, wie es lief: 200 gut, 404 nicht gefunden, 500 der Server hat ein Problem
- der **Body** enthält die Antwort
```py show
GET /departures?to=Gull+Island HTTP/1.1
Host: harbour.example

HTTP/1.1 200 OK
Content-Type: application/json

[{"time": "08:15", "to": "Gull Island"}]
```
---
[en]
An **API** is a web address made for programs instead of people. It mostly answers with **JSON**, which you know from the archive.

Do not glue special characters into an address yourself. `urlencode` does it correctly:
[de]
Eine **API** ist eine Webadresse für Programme statt für Menschen. Sie antwortet meistens mit **JSON**, das du aus dem Archiv kennst.

Kleb Sonderzeichen nicht selbst in eine Adresse. `urlencode` macht das richtig:
```py run
from urllib.parse import urlencode

print("https://harbour.example/departures?" + urlencode({"to": "Gull Island", "max": 3}))
```

# request | Your first request | Deine erste Anfrage
[en]
`urllib.request` is part of Python. So that this works without internet, the example starts its own tiny server on your computer. `127.0.0.1` always means "this computer".
[de]
`urllib.request` gehört zu Python. Damit das ohne Internet klappt, startet das Beispiel einen eigenen winzigen Server auf deinem Computer. `127.0.0.1` bedeutet immer "dieser Computer".
```py run
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen

class Office(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({"message": "Hello from " + self.path}).encode())

    def log_message(self, *args):
        pass

server = HTTPServer(("127.0.0.1", 0), Office)
threading.Thread(target=server.serve_forever, daemon=True).start()

with urlopen(f"http://127.0.0.1:{server.server_port}/pier", timeout=5) as response:
    print(response.status)
    print(json.load(response)["message"])
```

# failure | What can go wrong | Was schiefgehen kann
[en]
Everything! The three kinds of errors:

- `HTTPError`: the server answered, but with 404 or 500. The number is in `error.code`.
- `URLError`: no connection at all, or a wrong address
- `TimeoutError`: the answer takes too long

`HTTPError` is a child of `URLError`, and both are children of `OSError`. So catch the special one first.
[de]
Alles! Die drei Arten von Fehlern:

- `HTTPError`: Der Server hat geantwortet, aber mit 404 oder 500. Die Zahl steht in `error.code`.
- `URLError`: gar keine Verbindung oder eine falsche Adresse
- `TimeoutError`: Die Antwort dauert zu lange

`HTTPError` ist ein Kind von `URLError`, und beide sind Kinder von `OSError`. Fang den speziellen also zuerst ab.
```py run
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

try:
    urlopen("http://127.0.0.1:9/nobody", timeout=3)
except HTTPError as error:
    print("The server says", error.code)
except (URLError, TimeoutError):
    print("No connection")
```
---
[en]
And even an answer with status 200 can be broken. `json.loads` then raises a `ValueError`. Missing keys are a `KeyError`.

Trying again often helps, but **wait** in between, longer every time. Otherwise a thousand programs hit a server that is already struggling.
[de]
Und selbst eine Antwort mit Status 200 kann kaputt sein. `json.loads` löst dann einen `ValueError` aus. Fehlende Schlüssel sind ein `KeyError`.

Noch einmal versuchen hilft oft, aber **warte** dazwischen, jedes Mal länger. Sonst stürzen sich tausend Programme auf einen Server, der ohnehin schon kämpft.
```py run
import time

def with_retry(action, tries=3, wait=0.05):
    for attempt in range(tries):
        try:
            return action()
        except OSError as error:
            print("attempt", attempt + 1, "failed:", error)
            if attempt == tries - 1:
                raise
            time.sleep(wait * 2 ** attempt)

answers = iter([OSError("no line"), OSError("busy"), "Hello!"])

def call():
    answer = next(answers)
    if isinstance(answer, OSError):
        raise answer
    return answer

print(with_retry(call))
```

# requests | The package requests | Das Paket requests
[en]
Many people prefer the package `requests`, because it needs less writing. The ideas are the same:
[de]
Viele nehmen lieber das Paket `requests`, weil man weniger schreiben muss. Die Ideen sind dieselben:
```py show
import requests      # python -m pip install requests

response = requests.get("https://harbour.example/departures", params={"to": "Gull Island"}, timeout=5)
response.raise_for_status()      # 404 and 500 become an exception
for ferry in response.json():
    print(ferry["time"], ferry["to"])
```

# manners | Keys and good manners | Schlüssel und gutes Benehmen
[en]
Many APIs want a **key**, so that they know who is asking. It works like a password: it belongs in an environment variable, never in the code.

- Read the rules of the API: how often may you ask?
- Remember answers instead of asking for the same thing every second.
- Send only data that the service really needs, and nothing private.
[de]
Viele APIs wollen einen **Schlüssel**, damit sie wissen, wer fragt. Er ist wie ein Passwort: Er gehört in eine Umgebungsvariable, nie in den Code.

- Lies die Regeln der API: Wie oft darfst du fragen?
- Merk dir Antworten, statt jede Sekunde dasselbe zu fragen.
- Schick nur Daten, die der Dienst wirklich braucht, und nichts Privates.
```py show
import os

key = os.environ["WEATHER_KEY"]
headers = {"Authorization": f"Bearer {key}"}
```
