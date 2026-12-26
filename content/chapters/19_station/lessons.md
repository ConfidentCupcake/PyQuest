# threads | Threads | Threads
[en]
Much of a program's time is only **waiting**: for the network, a disk, or a person. A **thread** is a second path through your program. While one waits, the other works.
[de]
Ein großer Teil der Laufzeit ist nur **Warten**: auf das Netz, die Festplatte oder einen Menschen. Ein **Thread** ist ein zweiter Weg durch dein Programm. Während einer wartet, arbeitet der andere.
```py run
import threading
import time

def train(name, seconds):
    time.sleep(seconds)
    print(name, "arrives")

start = time.perf_counter()
threads = [threading.Thread(target=train, args=("Slow", 0.3)),
           threading.Thread(target=train, args=("Fast", 0.1))]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
print("less than 0.4 s:", time.perf_counter() - start < 0.4)
```
[en]
`start()` begins, `join()` waits for the end. A thread with `daemon=True` does not keep the program alive.
[de]
`start()` beginnt, `join()` wartet auf das Ende. Ein Thread mit `daemon=True` hält das Programm nicht am Leben.

# lock | Two hands on one value | Zwei Hände an einem Wert
[en]
`n += 1` is really three steps: read, add, write. If another thread comes in between, one change gets lost. The pause makes the danger visible:
[de]
`n += 1` besteht in Wahrheit aus drei Schritten: lesen, addieren, schreiben. Kommt ein anderer Thread dazwischen, geht eine Änderung verloren. Die Pause macht die Gefahr sichtbar:
```py run
import threading
import time

passengers = 0

def board():
    global passengers
    seen = passengers
    time.sleep(0.01)
    passengers = seen + 1

threads = [threading.Thread(target=board) for _ in range(10)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print("all 10 counted:", passengers == 10)
```
---
[en]
A `Lock` lets only one thread at a time into its `with` block.
[de]
Ein `Lock` lässt immer nur einen Thread in seinen `with`-Block.
```py run
import threading
import time

passengers = 0
gate = threading.Lock()

def board():
    global passengers
    with gate:
        seen = passengers
        time.sleep(0.01)
        passengers = seen + 1

threads = [threading.Thread(target=board) for _ in range(10)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print("all 10 counted:", passengers == 10)
```

# queue | Passing things on: Queue | Weiterreichen: Queue
[en]
It is even better if threads share nothing and pass messages on. A `queue.Queue` is safe for that. `get()` waits until something arrives. `None` often means "finished".
[de]
Noch besser ist es, wenn Threads nichts teilen und Nachrichten weiterreichen. Dafür ist eine `queue.Queue` sicher. `get()` wartet, bis etwas ankommt. `None` bedeutet oft "fertig".
```py run
import queue
import threading

track = queue.Queue()

def loader():
    for wagon in ["coal", "mail", "fruit"]:
        track.put(wagon)
    track.put(None)

threading.Thread(target=loader).start()
while (wagon := track.get()) is not None:
    print("unloading", wagon)
```
[en]
PyQuest does exactly this: a thread reads the output of your program into a queue, and the game loop takes it out in every frame.
[de]
PyQuest macht genau das: Ein Thread liest die Ausgabe deines Programms in eine Queue, und die Spielschleife holt sie in jedem Bild ab.

# pools | Many tasks: pools | Viele Aufgaben: Pools
[en]
`concurrent.futures` hands tasks out to several workers. `map` keeps the results in order.
[de]
`concurrent.futures` verteilt Aufgaben an mehrere Arbeiter. `map` behält die Reihenfolge der Ergebnisse.
```py run
import time
from concurrent.futures import ThreadPoolExecutor

def fetch(number):
    time.sleep(0.1)
    return number * 10

start = time.perf_counter()
with ThreadPoolExecutor(max_workers=5) as pool:
    print(list(pool.map(fetch, range(5))))
print("all together in under 0.3 s:", time.perf_counter() - start < 0.3)
```
---
[en]
For heavy **calculating**, threads do not help: normally only one thread at a time runs Python code. Use `ProcessPoolExecutor`: several Pythons, one per processor core. On Windows, it must stand under the `__main__` check.
[de]
Beim schweren **Rechnen** helfen Threads nicht: Normalerweise führt immer nur ein Thread Python-Code aus. Nimm `ProcessPoolExecutor`: mehrere Pythons, eins pro Prozessorkern. Unter Windows muss es unter der `__main__`-Abfrage stehen.
```py show
from concurrent.futures import ProcessPoolExecutor

def count_primes(limit):
    ...

if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        print(list(pool.map(count_primes, [50_000, 60_000, 70_000])))
```

# subprocess | Starting other programs | Andere Programme starten
[en]
`subprocess.run` starts a program and waits. `sys.executable` is the Python that is running right now. Give the command as a **list**, then nothing can be misunderstood, not even spaces.
[de]
`subprocess.run` startet ein Programm und wartet. `sys.executable` ist das Python, das gerade läuft. Gib den Befehl als **Liste** an, dann wird nichts missverstanden, auch keine Leerzeichen.
```py run
import subprocess
import sys

done = subprocess.run([sys.executable, "-c", "print(6 * 7)"], capture_output=True, text=True, timeout=10)
print("output:", done.stdout.strip(), "exit code:", done.returncode)
```
---
[en]
`Popen` starts a program and goes on at once. You can read its output line by line while it is still running, and end it with `kill()`.

Python collects output in a buffer when nobody watches. The option `-u` switches that off, so each line arrives immediately.
[de]
`Popen` startet ein Programm und macht sofort weiter. Du kannst seine Ausgabe Zeile für Zeile lesen, während es noch läuft, und es mit `kill()` beenden.

Python sammelt Ausgaben in einem Puffer, wenn niemand zusieht. Die Option `-u` schaltet das ab, dann kommt jede Zeile sofort an.
```py run
import subprocess
import sys

code = "import time\nfor n in range(3):\n    print('train', n)\n    time.sleep(0.05)"
process = subprocess.Popen([sys.executable, "-u", "-c", code], stdout=subprocess.PIPE, text=True)
for line in process.stdout:
    print("->", line.strip())
print("exit code", process.wait())
```

# asyncio | A first look at asyncio | Ein erster Blick auf asyncio
[en]
`asyncio` handles thousands of waiting tasks in **one** thread. `async def` defines a task that may pause, and `await` marks the places where it does.
[de]
`asyncio` verwaltet Tausende wartende Aufgaben in **einem** Thread. `async def` legt eine Aufgabe an, die Pause machen darf, und `await` markiert die Stellen dafür.
```py predict
import asyncio

async def train(name, seconds):
    await asyncio.sleep(seconds)
    print(name, end=" ")

async def main():
    await asyncio.gather(train("A", 0.2), train("B", 0.1))

asyncio.run(main())
```
[en]
`time.sleep` would stop everybody here. In async code, everything that waits needs an `await` version.
[de]
`time.sleep` würde hier alle anhalten. In async-Code braucht alles, was wartet, eine `await`-Version.
