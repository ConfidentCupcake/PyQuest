# threads
## why
[en] You put the pasta on the stove, and while the water is getting hot, you lay the table. You do not stand there waiting. A thread is a second pair of hands that does something useful in the meantime.
[de] Du setzt Nudelwasser auf, und während es heiß wird, deckst du den Tisch. Du stehst nicht wartend daneben. Ein Thread ist ein zweites Paar Hände, das in der Zwischenzeit etwas Nützliches tut.
## lines
```py show
import threading
import time

def boil(name):
    time.sleep(2)
    print(name, "is ready")

helper = threading.Thread(target=boil, args=("Pasta",))
helper.start()
print("laying the table")
helper.join()
print("dinner!")
```
[en]
- Threads are in the standard library.
- Only for waiting here.
- An ordinary function. It does not know that it runs in a thread.
- Waiting: the other thread may work now.
- After two seconds.
- `target` without brackets, the arguments as a tuple. Mind the comma!
- Only now does it begin, and the program goes on immediately.
- So this appears **first**.
- Wait here until the helper has finished.
- That is why this certainly comes last.
[de]
- Threads gibt es in der Standardbibliothek.
- Hier nur zum Warten.
- Eine gewöhnliche Funktion. Sie weiß nicht, dass sie in einem Thread läuft.
- Warten: Jetzt darf der andere Thread arbeiten.
- Nach zwei Sekunden.
- `target` ohne Klammern, die Argumente als Tupel. Achte auf das Komma!
- Erst jetzt geht es los, und das Programm läuft sofort weiter.
- Das hier erscheint darum **zuerst**.
- Hier warten, bis die Hilfe fertig ist.
- Darum kommt das hier sicher zuletzt.
## mistakes
[en] **Brackets behind the function.** Then it runs here and now in the main program, and the thread gets only its result `None`.
[de] **Klammern hinter der Funktion.** Dann läuft sie hier und jetzt im Hauptprogramm, und der Thread bekommt nur ihr Ergebnis `None`.
```py run
import threading

def work():
    print("in the main thread:", threading.current_thread() is threading.main_thread())

helper = threading.Thread(target=work())
helper.start()
helper.join()
```
---
[en] **Relying on an order.** Two threads without `join` or a lock can overtake each other, and sometimes it only goes wrong on somebody else's computer.
[de] **Sich auf eine Reihenfolge verlassen.** Zwei Threads ohne `join` oder Sperre können sich überholen, und manchmal geht es erst auf einem fremden Computer schief.
## turn
[en] Start `work` in a thread and wait for its end, **before** `end` is printed.
[de] Starte `work` in einem Thread und warte auf sein Ende, **bevor** `end` ausgegeben wird.
```py starter
import threading
import time

def work():
    time.sleep(0.05)
    print("work")

print("begin")

print("end")
```
```py solution needs=Thread(,join()
import threading
import time

def work():
    time.sleep(0.05)
    print("work")

print("begin")
helper = threading.Thread(target=work)
helper.start()
helper.join()
print("end")
```
## extra | Errors in a thread | Fehler in einem Thread
[en] If a thread crashes, the main program simply goes on. The message appears in the terminal, but no `try` around `start()` or `join()` catches it. So catch errors **inside** the thread, and pass them on.
[de] Stürzt ein Thread ab, läuft das Hauptprogramm einfach weiter. Die Meldung erscheint im Terminal, aber kein `try` um `start()` oder `join()` fängt sie. Fang Fehler darum **im** Thread und gib sie weiter.
```py run
import threading

problems = []

def work():
    try:
        1 / 0
    except ZeroDivisionError as error:
        problems.append(error)

helper = threading.Thread(target=work)
helper.start()
helper.join()
print("problems:", problems)
```
[en] It is easier with a pool from the lesson after next: there, the error comes by itself when you fetch the result.
[de] Einfacher geht es mit einem Pool, der bald drankommt: Dort kommt der Fehler von selbst, wenn du das Ergebnis abholst.

# lock
## why
[en] Two people write on the same shopping list at the same time. One reads "3 eggs" and wants to make 4 of it, and so does the other. At the end it says 4, although it should be 5. A lock is the pen: only one can hold it.
[de] Zwei Leute schreiben gleichzeitig auf denselben Einkaufszettel. Eine Person liest "3 Eier" und will 4 daraus machen, die andere auch. Am Ende steht da 4, obwohl es 5 sein müssten. Ein Lock ist der Stift: Nur eine Person kann ihn halten.
## lines
```py show
import threading

seats, gate = 1, threading.Lock()

def book(name):
    global seats
    with gate:
        if seats > 0:
            seats -= 1
            print(name, "has a seat")

for name in ["Ann", "Ben"]:
    threading.Thread(target=book, args=(name,)).start()
```
[en]
- Threads and locks belong to the same module.
- One seat is left, and there is one lock for it.
- Two threads run this function at the same time.
- We want to change the global number.
- Only one comes in, the other waits here.
- Checking
- and changing belong together. Nobody may come in between.
- Only one of the two gets this far.
- Two people want the same seat.
- Without the lock, both could see `seats > 0` at the same time.
[de]
- Threads und Locks gehören zum selben Modul.
- Ein Platz ist noch frei, und dafür gibt es ein Lock.
- Zwei Threads führen diese Funktion gleichzeitig aus.
- Wir wollen die globale Zahl ändern.
- Nur einer kommt hinein, der andere wartet hier.
- Prüfen
- und Ändern gehören zusammen. Dazwischen darf niemand kommen.
- So weit kommt nur einer von beiden.
- Zwei Leute wollen denselben Platz.
- Ohne Lock könnten beide gleichzeitig `seats > 0` sehen.
## mistakes
[en] **A lock of one's own for each thread.** If everybody brings their own pen, it protects nothing. All of them have to use the **same** lock.
[de] **Ein eigenes Lock für jeden Thread.** Bringt jeder seinen eigenen Stift mit, schützt das nichts. Alle müssen **dasselbe** Lock benutzen.
```py show
def board():
    with threading.Lock():      # a new one each time: useless
        ...
```
---
[en] **Waiting for each other.** Thread 1 holds lock A and wants B, thread 2 holds B and wants A. Both wait forever: a **deadlock**. Always take several locks in the same order.
[de] **Aufeinander warten.** Thread 1 hält Lock A und will B, Thread 2 hält B und will A. Beide warten ewig: ein **Deadlock**. Nimm mehrere Locks immer in derselben Reihenfolge.
## turn
[en] Protect the three critical lines in `board` with the lock `gate`, so that all 8 are counted.
[de] Schütze die drei kritischen Zeilen in `board` mit dem Lock `gate`, damit alle 8 gezählt werden.
```py starter
import threading
import time

count, gate = 0, threading.Lock()

def board():
    global count
    seen = count
    time.sleep(0.01)
    count = seen + 1

threads = [threading.Thread(target=board) for _ in range(8)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(count)
```
```py solution needs=with+gate
import threading
import time

count, gate = 0, threading.Lock()

def board():
    global count
    with gate:
        seen = count
        time.sleep(0.01)
        count = seen + 1

threads = [threading.Thread(target=board) for _ in range(8)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(count)
```
## extra | More signals | Weitere Signale
[en] `threading` has further traffic lights. An `Event` is a signal that one thread sets and others wait for. A `Semaphore(3)` lets up to three in at a time.
[de] `threading` hat noch mehr Ampeln. Ein `Event` ist ein Signal, das ein Thread setzt und auf das andere warten. Ein `Semaphore(3)` lässt bis zu drei auf einmal hinein.
```py run
import threading

green = threading.Event()

def train():
    green.wait()
    print("the train leaves")

helper = threading.Thread(target=train)
helper.start()
print("doors closed")
green.set()
helper.join()
```
[en] An event is also the clean way to stop a thread: it asks `if stop.is_set(): return` in its loop. You cannot kill a thread from outside.
[de] Ein Event ist auch der saubere Weg, einen Thread zu beenden: Er fragt in seiner Schleife `if stop.is_set(): return`. Von außen abbrechen lässt sich ein Thread nicht.

# queue
## why
[en] In a kitchen, the waiter does not shout into the pan. They pin a slip of paper to the board, and the cook takes the next one when there is time. Nobody gets in anybody's way.
[de] In einer Küche ruft niemand von der Bedienung in die Pfanne. Ein Zettel kommt ans Brett, und in der Küche wird der nächste genommen, wenn Zeit ist. Niemand steht dem anderen im Weg.
## lines
```py
import queue

board = queue.Queue(maxsize=5)
board.put("soup")
board.put("cake")
print(board.qsize())
print(board.get())
print(board.get())
try:
    board.get(timeout=0.1)
except queue.Empty:
    print("nothing to do")
```
[en]
- Not to be confused with `deque`: this one is meant for threads.
- With `maxsize`, `put` waits as soon as the queue is full. This slows down a sender that is too fast.
- Pin up the first slip.
- And the second.
- Two are hanging there.
- First in, first out.
- Then the cake.
- Without `timeout`, `get` would wait forever here.
- We only wait a tenth of a second.
- Then this error comes,
- and we can do something else.
[de]
- Nicht verwechseln mit `deque`: Diese hier ist für Threads gedacht.
- Mit `maxsize` wartet `put`, sobald die Schlange voll ist. Das bremst einen zu schnellen Sender.
- Den ersten Zettel anheften.
- Und den zweiten.
- Zwei hängen da.
- Wer zuerst kommt, ist zuerst dran.
- Dann der Kuchen.
- Ohne `timeout` würde `get` hier ewig warten.
- Wir warten nur eine Zehntelsekunde.
- Dann kommt dieser Fehler,
- und wir können etwas anderes tun.
## mistakes
[en] **No sign for the end.** If the sender is finished and says nothing, the receiver waits forever in `get()`, and the program does not end. Send `None` at the end, one for **each** receiver.
[de] **Kein Zeichen für das Ende.** Ist der Sender fertig und sagt nichts, wartet der Empfänger ewig in `get()`, und das Programm hört nicht auf. Schick am Ende `None`, eins für **jeden** Empfänger.
---
[en] **Checking first with empty().** Between the check and the `get()`, another thread can take away the last element. Just try it, and catch `queue.Empty`.
[de] **Erst mit empty() prüfen.** Zwischen Prüfung und `get()` kann ein anderer Thread das letzte Element wegnehmen. Versuch es einfach und fang `queue.Empty` ab.
```py show
if not board.empty():
    work = board.get()          # may wait forever after all
```
## turn
[en] The thread puts three numbers into the queue and then `None`. Take them out until `None` comes, and print their sum.
[de] Der Thread legt drei Zahlen in die Queue und dann `None`. Nimm sie heraus, bis `None` kommt, und gib ihre Summe aus.
```py starter
import queue
import threading

track = queue.Queue()

def send():
    for n in [5, 10, 20, None]:
        track.put(n)

threading.Thread(target=send).start()
total = 0

print(total)
```
```py solution needs=.get(
import queue
import threading

track = queue.Queue()

def send():
    for n in [5, 10, 20, None]:
        track.put(n)

threading.Thread(target=send).start()
total = 0
while (n := track.get()) is not None:
    total += n
print(total)
```
## extra | The game never waits | Das Spiel wartet nie
[en] A game has to draw 60 pictures per second. It must not wait for anything, not even for a tenth of a second. So the game loop uses `get_nowait()`: it takes what is there, and goes on.
[de] Ein Spiel muss 60 Bilder pro Sekunde zeichnen. Es darf auf nichts warten, nicht einmal eine Zehntelsekunde. Die Spielschleife nimmt darum `get_nowait()`: Sie holt, was da ist, und macht weiter.
```py run
import queue

news = queue.Queue()
for line in ["a", "b"]:
    news.put(line)

def frame():
    lines = []
    while True:
        try:
            lines.append(news.get_nowait())
        except queue.Empty:
            return lines

print(frame(), frame())
```
[en] You can read this in PyQuest itself: the methods in `pyquest/runner/` do it with the output of your programs. There is also a `PriorityQueue`, which always hands out the smallest element first.
[de] Das kannst du in PyQuest selbst nachlesen: Die Methoden in `pyquest/runner/` machen es so mit der Ausgabe deiner Programme. Es gibt auch eine `PriorityQueue`, die immer das kleinste Element zuerst herausgibt.

# pools
## why
[en] At the station there are five counters, not one for each traveller. Whoever is finished calls the next one. A pool does the same with your tasks, and you need not worry about starting and waiting.
[de] Am Bahnhof gibt es fünf Schalter und nicht einen pro Fahrgast. Wo jemand fertig ist, kommt der Nächste dran. Genauso macht es ein Pool mit deinen Aufgaben, und um Starten und Warten musst du dich nicht kümmern.
## lines
```py
from concurrent.futures import ThreadPoolExecutor

def price(city):
    if city == "Atlantis":
        raise ValueError("no such station")
    return len(city) * 10

with ThreadPoolExecutor(max_workers=2) as pool:
    tasks = [pool.submit(price, c) for c in ["Ulm", "Atlantis"]]
print(tasks[0].result())
try:
    tasks[1].result()
except ValueError as error:
    print("Error:", error)
```
[en]
- The office with the counters.
- An ordinary function, as always.
- One of the tasks goes wrong.
- The error does not disappear, the pool keeps it.
- The normal answer.
- Two counters. At the end of the block, the pool waits until all are finished.
- `submit` hands in one task and gives you a receipt at once, a **Future**.
- With the receipt, you fetch the result.
- And what about the second?
- Here, at the counter, the kept error comes out.
- So an ordinary `except` can catch it.
- And the program knows about it.
[de]
- Die Halle mit den Schaltern.
- Eine gewöhnliche Funktion, wie immer.
- Eine der Aufgaben geht schief.
- Der Fehler verschwindet nicht, der Pool bewahrt ihn auf.
- Die normale Antwort.
- Zwei Schalter. Am Ende des Blocks wartet der Pool, bis alles fertig ist.
- `submit` gibt eine Aufgabe ab und liefert sofort einen Abholschein, ein **Future**.
- Mit dem Schein holst du das Ergebnis ab.
- Und was ist mit dem zweiten?
- Hier, bei der Abholung, kommt der aufbewahrte Fehler heraus.
- Darum kann ihn ein gewöhnliches `except` fangen.
- Und das Programm weiß Bescheid.
## mistakes
[en] **Never asking for the result.** Then you never learn that something went wrong either.
[de] **Nie nach dem Ergebnis fragen.** Dann erfährst du auch nie, dass etwas schiefging.
```py run
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor() as pool:
    pool.submit(int, "not a number")
print("everything fine?")
```
---
[en] **Processes without the main check.** On Windows, each new process loads your file again. Without `if __name__ == "__main__":` it would start new processes itself, and so on. Python stops this with a `RuntimeError`.
[de] **Prozesse ohne die main-Prüfung.** Unter Windows lädt jeder neue Prozess deine Datei noch einmal. Ohne `if __name__ == "__main__":` startete er selbst wieder Prozesse und so weiter. Python bricht das mit einem `RuntimeError` ab.
## turn
[en] Use a pool and `map` to calculate the result of `fetch` for the numbers 1 to 4, and print them as a list.
[de] Berechne mit einem Pool und `map` das Ergebnis von `fetch` für die Zahlen 1 bis 4 und gib sie als Liste aus.
```py starter
import time
from concurrent.futures import ThreadPoolExecutor

def fetch(n):
    time.sleep(0.05)
    return n * n

```
```py solution needs=ThreadPoolExecutor(,.map(
import time
from concurrent.futures import ThreadPoolExecutor

def fetch(n):
    time.sleep(0.05)
    return n * n

with ThreadPoolExecutor() as pool:
    print(list(pool.map(fetch, range(1, 5))))
```
## extra | Whoever is finished first | Wer zuerst fertig ist
[en] `map` keeps the order and so waits for the slow ones at the front. If you want to show each result as soon as it is there, take `as_completed`.
[de] `map` behält die Reihenfolge und wartet darum auf die Langsamen vorn. Willst du jedes Ergebnis zeigen, sobald es da ist, nimm `as_completed`.
```py run
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def ride(name, seconds):
    time.sleep(seconds)
    return name

with ThreadPoolExecutor() as pool:
    tasks = [pool.submit(ride, "slow", 0.3), pool.submit(ride, "fast", 0.05)]
    for task in as_completed(tasks):
        print(task.result())
```
[en] A rule of thumb: threads for **waiting** (network, files), processes for **calculating**. There is also a Python without the restriction to one thread at a time ("free-threaded"), but it is a separate download so far.
[de] Eine Faustregel: Threads fürs **Warten** (Netz, Dateien), Prozesse fürs **Rechnen**. Es gibt auch ein Python ohne die Beschränkung auf einen Thread zur selben Zeit ("free-threaded"), das ist bisher aber ein eigener Download.

# subprocess
## why
[en] Not everything has to be written in Python. Your program can call others: a video converter, git, or a second Python. PyQuest does it with every program that you write here. If yours crashes, the game keeps running.
[de] Nicht alles muss in Python geschrieben sein. Dein Programm kann andere aufrufen: einen Videokonverter, git oder ein zweites Python. PyQuest macht das mit jedem Programm, das du hier schreibst. Stürzt deins ab, läuft das Spiel weiter.
## lines
```py
import subprocess
import sys

code = "name = input(); print('Hi', name); 1 / 0"
done = subprocess.run(
    [sys.executable, "-c", code],
    input="Ann\n", capture_output=True, text=True, timeout=10,
)
print(done.stdout.strip())
print(done.returncode)
print(done.stderr.splitlines()[-1])
```
[en]
- The module for other programs.
- For the path to the running Python.
- A little program that asks, answers and then crashes.
- Start it and wait for its end.
- The command as a list: program, option, code.
- `input` goes to its keyboard. We collect its output as text, and after ten seconds it is over.
- The end of the call.
- What it printed in the normal way.
- 0 means "all is well", everything else means trouble.
- The traceback is in `stderr`. Our own program has not crashed!
[de]
- Das Modul für andere Programme.
- Für den Pfad zum laufenden Python.
- Ein kleines Programm, das fragt, antwortet und dann abstürzt.
- Starten und auf das Ende warten.
- Der Befehl als Liste: Programm, Option, Code.
- `input` geht an seine Tastatur. Wir sammeln seine Ausgabe als Text, und nach zehn Sekunden ist Schluss.
- Das Ende des Aufrufs.
- Was es normal ausgegeben hat.
- 0 heißt "alles gut", alles andere heißt Ärger.
- Der Traceback steht in `stderr`. Unser eigenes Programm ist nicht abgestürzt!
## mistakes
[en] **Not looking at the exit code.** `run` does not complain if the other program fails. With `check=True` it does:
[de] **Den Exit-Code nicht ansehen.** `run` beschwert sich nicht, wenn das andere Programm scheitert. Mit `check=True` schon:
```py run
import subprocess
import sys

command = [sys.executable, "-c", "raise SystemExit(3)"]
subprocess.run(command)
print("nobody noticed")
try:
    subprocess.run(command, check=True)
except subprocess.CalledProcessError as error:
    print("exit code", error.returncode)
```
---
[en] **shell=True with foreign text.** Then a file name such as `a.txt & del *` becomes a second command. A list without `shell=True` is safe.
[de] **shell=True mit fremdem Text.** Dann wird aus einem Dateinamen wie `a.txt & del *` ein zweiter Befehl. Eine Liste ohne `shell=True` ist sicher.
## turn
[en] Start a second Python that runs `code`, and print what it says in capital letters.
[de] Starte ein zweites Python, das `code` ausführt, und gib in Großbuchstaben aus, was es sagt.
```py starter
import subprocess
import sys

code = "print('hello from the other side')"

```
```py solution needs=subprocess.run,upper
import subprocess
import sys

code = "print('hello from the other side')"
command = [sys.executable, "-c", code]
done = subprocess.run(command, capture_output=True,
                      text=True)
print(done.stdout.strip().upper())
```
## extra | Time is up | Die Zeit ist um
[en] A program with an endless loop never ends by itself. `timeout` kills it, and you get an error that you can catch. That is how PyQuest protects itself from `while True`.
[de] Ein Programm mit Endlosschleife hört nie von selbst auf. `timeout` beendet es, und du bekommst einen Fehler, den du fangen kannst. So schützt sich PyQuest vor `while True`.
```py run
import subprocess
import sys

try:
    subprocess.run([sys.executable, "-c", "while True: pass"], timeout=0.5)
except subprocess.TimeoutExpired as error:
    print("stopped after", error.timeout, "seconds")
```
[en] Before you call a program for something: perhaps Python can do it itself. For copying and packing files there is `shutil`, for example.
[de] Bevor du für etwas ein Programm aufrufst: Vielleicht kann Python es selbst. Zum Kopieren und Packen von Dateien gibt es zum Beispiel `shutil`.

# asyncio
## why
[en] One single waiter can look after twenty tables, because guests spend most of their time reading, eating and talking. While one table is thinking, they serve the next. `asyncio` is this waiter.
[de] Eine einzige Bedienung kann sich um zwanzig Tische kümmern, denn die Gäste lesen, essen und reden die meiste Zeit. Während ein Tisch überlegt, wird der nächste bedient. `asyncio` ist diese Bedienung.
## lines
```py show
import asyncio

async def serve(table, seconds):
    print("order from", table)
    await asyncio.sleep(seconds)
    return f"{table} is served"

async def main():
    results = await asyncio.gather(serve("A", 2), serve("B", 1))
    print(results)

asyncio.run(main())
```
[en]
- Part of the standard library.
- `async def`: calling it gives a **coroutine**, a prepared task that is not running yet.
- Runs without a pause until the next `await`.
- "I am waiting, somebody else may go on." After the time is up, it continues here.
- The result, as usual.
- `await` is only allowed inside an `async def`, so the beginning is one as well.
- Start both together and wait for both. It takes 2 seconds, not 3.
- In the order of the call: first A, although B was ready earlier.
- Starts the waiter, once in the whole program.
[de]
- Teil der Standardbibliothek.
- `async def`: Ein Aufruf liefert eine **Coroutine**, eine vorbereitete Aufgabe, die noch nicht läuft.
- Läuft ohne Pause bis zum nächsten `await`.
- "Ich warte, jemand anders darf weitermachen." Ist die Zeit um, geht es hier weiter.
- Das Ergebnis, wie gewohnt.
- `await` ist nur in einem `async def` erlaubt, also ist auch der Anfang eins.
- Beide zusammen starten und auf beide warten. Das dauert 2 Sekunden, nicht 3.
- In der Reihenfolge des Aufrufs: erst A, obwohl B früher fertig war.
- Startet die Bedienung, einmal im ganzen Programm.
## mistakes
[en] **await is forgotten.** Then you hold the coroutine in your hand and not its result.
[de] **await ist vergessen.** Dann hältst du die Coroutine in der Hand und nicht ihr Ergebnis.
```py run
import asyncio

async def price():
    return 42

async def main():
    task = price()
    print(type(task).__name__)
    print(await task)

asyncio.run(main())
```
---
[en] **One after the other after all.** Two lines with `await` wait one after the other. Only `gather` (or a `TaskGroup`) starts them together.
[de] **Doch nacheinander.** Zwei Zeilen mit `await` warten hintereinander. Erst `gather` (oder eine `TaskGroup`) startet sie zusammen.
```py show
await serve("A", 2)
await serve("B", 1)      # begins after 2 seconds, 3 in total
```
## turn
[en] Start `train("A", 0.1)` and `train("B", 0.05)` together in `main` with `gather`. So B arrives first.
[de] Starte in `main` `train("A", 0.1)` und `train("B", 0.05)` zusammen mit `gather`. B kommt also zuerst an.
```py starter
import asyncio

async def train(name, seconds):
    await asyncio.sleep(seconds)
    print(name, "arrives")

async def main():


asyncio.run(main())
```
```py solution needs=await+asyncio.gather
import asyncio

async def train(name, seconds):
    await asyncio.sleep(seconds)
    print(name, "arrives")

async def main():
    await asyncio.gather(train("A", 0.1), train("B", 0.05))

asyncio.run(main())
```
## extra | How does the waiter work? | Wie arbeitet die Bedienung?
[en] You know the secret already: generators! They can pause at a `yield` and continue later. A tiny version of asyncio, which simply lets everybody have a turn, fits into a few lines:
[de] Das Geheimnis kennst du schon: Generatoren! Sie können bei `yield` Pause machen und später weitergehen. Eine winzige Fassung von asyncio, die einfach alle reihum drannimmt, passt in ein paar Zeilen:
```py run
from collections import deque

def guest(name, steps):
    for n in range(steps):
        print(name, n, end="  ")
        yield

waiting = deque([guest("A", 2), guest("B", 3)])
while waiting:
    task = waiting.popleft()
    try:
        next(task)
        waiting.append(task)
    except StopIteration:
        pass
```
[en] Threads or asyncio? With a few tasks, threads are simpler, and all packages work with them. With thousands of connections, for example in a chat server, asyncio is unbeatable.
[de] Threads oder asyncio? Bei wenigen Aufgaben sind Threads einfacher, und alle Pakete funktionieren damit. Bei Tausenden Verbindungen, etwa in einem Chatserver, ist asyncio unschlagbar.
