# loop | The game loop | Die Spielschleife
[en]
A game draws about 60 pictures (**frames**) per second. In each one it does three things: read the **events** (keys, mouse), **update** the world, and **draw** it.
[de]
Ein Spiel zeichnet etwa 60 Bilder (**Frames**) pro Sekunde. In jedem tut es drei Dinge: die **Ereignisse** lesen (Tasten, Maus), die Welt **aktualisieren** und sie **zeichnen**.
```py show
import pygame

pygame.init()
screen = pygame.display.set_mode((640, 360))
clock = pygame.time.Clock()
running = True
while running:
    dt = clock.tick(60) / 1000               # seconds since the last frame
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill((20, 30, 60))
    pygame.display.flip()
pygame.quit()
```
[en]
PyQuest does it the same way: look at `App.run` and `App.frame` in `pyquest/app.py`.
[de]
PyQuest macht es genauso: Sieh dir `App.run` und `App.frame` in `pyquest/app.py` an.

# dt | Time instead of frames | Zeit statt Bilder
[en]
If you move something by 5 pixels per frame, the game is twice as fast on a faster computer. Multiply the **speed per second** by `dt` instead, the time since the last frame.
[de]
Bewegst du etwas um 5 Pixel pro Bild, läuft das Spiel auf einem schnelleren Computer doppelt so schnell. Multipliziere stattdessen die **Geschwindigkeit pro Sekunde** mit `dt`, der Zeit seit dem letzten Bild.
```py run
def travel(fps, seconds=2, speed=100):
    x = 0
    for _ in range(fps * seconds):
        dt = 1 / fps
        x += speed * dt
    return round(x)

print(travel(30), travel(60), travel(144))
```

# rect | Rectangles and collisions | Rechtecke und Kollisionen
[en]
`pygame.Rect` holds position and size, and knows a lot of names for its edges: `left`, `right`, `top`, `bottom`, `center`. `colliderect` tells whether two of them overlap.
[de]
`pygame.Rect` hält Position und Größe und kennt viele Namen für seine Ränder: `left`, `right`, `top`, `bottom`, `center`. `colliderect` verrät, ob sich zwei überlappen.
```py run
import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame

boat = pygame.Rect(100, 300, 60, 20)
crate = pygame.Rect(140, 290, 16, 16)
print(boat.right, boat.center)
print(boat.colliderect(crate))

boat.right = 640
boat.clamp_ip((0, 0, 640, 360))
print(boat.x, boat.colliderect(crate))
```
[en]
`clamp_ip` keeps a rectangle inside another one, so nobody leaves the screen.
[de]
`clamp_ip` hält ein Rechteck in einem anderen fest, damit niemand den Bildschirm verlässt.

# states | Title, game, game over | Titel, Spiel, Game over
[en]
A game has several screens. A variable that says which one is active keeps them apart. An `Enum` prevents typing mistakes.
[de]
Ein Spiel hat mehrere Bildschirme. Eine Variable, die sagt, welcher gerade aktiv ist, hält sie auseinander. Ein `Enum` verhindert Tippfehler.
```py run
from enum import Enum, auto

class Screen(Enum):
    TITLE = auto()
    PLAY = auto()
    OVER = auto()

NEXT = {Screen.TITLE: Screen.PLAY, Screen.PLAY: Screen.OVER, Screen.OVER: Screen.TITLE}

screen = Screen.TITLE
for _ in range(4):
    print(screen.name)
    screen = NEXT[screen]
```
[en]
PyQuest goes one step further: every screen is a class in `pyquest/states/`, and they lie on a stack. The pause menu simply lies on top of the game.
[de]
PyQuest geht einen Schritt weiter: Jeder Bildschirm ist eine Klasse in `pyquest/states/`, und sie liegen auf einem Stapel. Das Pausenmenü liegt einfach oben auf dem Spiel.

# assets | Pictures and sounds | Bilder und Töne
[en]
Load files **once** at the start, not in every frame. Build paths from the place of your file, then the game works from any folder.
[de]
Lade Dateien **einmal** am Anfang, nicht in jedem Bild. Bau Pfade vom Ort deiner Datei aus, dann läuft das Spiel aus jedem Ordner.
```py show
from pathlib import Path
import pygame

ASSETS = Path(__file__).parent / "assets"
boat = pygame.image.load(ASSETS / "boat.png").convert_alpha()
splash = pygame.mixer.Sound(ASSETS / "splash.ogg")

screen.blit(boat, rect)
splash.play()
```
[en]
Look at the **licence** of everything you did not make yourself. CC0 means free for everything. Even then, a line in your credits is a kind habit.
[de]
Achte bei allem, was du nicht selbst gemacht hast, auf die **Lizenz**. CC0 heißt: frei für alles. Auch dann ist eine Zeile in den Credits eine nette Geste.

# plan | From the idea to the game | Von der Idee zum Spiel
[en]
Most first games never get finished, because the plan is too big. This order works:

- One sentence: "You steer a boat and catch crates."
- The **smallest** version: a boat, a crate, a counter. Rectangles are enough.
- Is it fun? If not, change the rules, not the pictures.
- Then one thing at a time: a commit after each step.
- Let somebody play, and **say nothing** while you watch. Where they get stuck, your game has to explain more.
[de]
Die meisten ersten Spiele werden nie fertig, weil der Plan zu groß ist. Diese Reihenfolge klappt:

- Ein Satz: "Du steuerst ein Boot und fängst Kisten."
- Die **kleinste** Version: ein Boot, eine Kiste, ein Zähler. Rechtecke reichen.
- Macht es Spaß? Wenn nicht, ändere die Regeln, nicht die Bilder.
- Dann eins nach dem anderen: nach jedem Schritt ein Commit.
- Lass jemanden spielen und **sag nichts**, während du zusiehst. Wo es hakt, muss dein Spiel mehr erklären.

# share | Giving it to others | Weitergeben
[en]
Not everybody has Python. **PyInstaller** packs your game and Python into one folder with an `.exe`:
[de]
Nicht alle haben Python. **PyInstaller** packt dein Spiel und Python in einen Ordner mit einer `.exe`:
```py show
python -m pip install pyinstaller
python -m PyInstaller --windowed --add-data "assets;assets" game.py
```
[en]
Test the result on another computer. And write a short README: what is it, how do you play, who made the pictures and sounds?
[de]
Teste das Ergebnis auf einem anderen Computer. Und schreib eine kurze README: Was ist das, wie spielt man es, von wem sind Bilder und Töne?
