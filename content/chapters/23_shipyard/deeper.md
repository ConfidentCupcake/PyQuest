# loop
## why
[en] A film consists of single pictures, and so does a game. The difference: in a game, the next picture is only made when you have pressed a key. So the same small circle runs 60 times per second: listen, think, draw.
[de] Ein Film besteht aus einzelnen Bildern, ein Spiel auch. Der Unterschied: Im Spiel entsteht das nächste Bild erst, wenn du eine Taste gedrückt hast. Darum läuft derselbe kleine Kreis 60-mal pro Sekunde: zuhören, nachdenken, zeichnen.
## lines
```py
keys = ["right", "right", "left", "quit"]
x, running, frames = 0, True, 0
while running:
    event = keys.pop(0)
    if event == "quit":
        running = False
    elif event == "right":
        x += 5
    elif event == "left":
        x -= 5
    frames += 1
    print(" " * (x // 2) + "#")
print(frames, "frames")
```
[en]
- Instead of a keyboard: four events, one after the other.
- The state of the game. In a game you need very few variables.
- The heart. Everything in here happens once per picture.
- **1. Listen:** what has happened?
- Somebody closes the window.
- No `break`: this picture is still finished properly.
- **2. Think:** change the world,
- here only the position.
- The other direction.
- Five back.
- One more picture is done.
- **3. Draw:** always everything anew, from the current state.
- When the loop is over, tidy up.
[de]
- Statt einer Tastatur: vier Ereignisse nacheinander.
- Der Zustand des Spiels. Ein Spiel braucht oft nur wenige Variablen.
- Das Herz. Alles hier drin passiert einmal pro Bild.
- **1. Zuhören:** Was ist passiert?
- Jemand schließt das Fenster.
- Kein `break`: Dieses Bild wird noch ordentlich fertig.
- **2. Nachdenken:** die Welt ändern,
- hier nur die Position.
- Die andere Richtung.
- Fünf zurück.
- Wieder ein Bild fertig.
- **3. Zeichnen:** immer alles neu, aus dem aktuellen Zustand.
- Nach der Schleife wird aufgeräumt.
## mistakes
[en] **Not fetching the events.** Without `pygame.event.get()` in every frame, Windows thinks after a few seconds that the program has crashed: "Not responding".
[de] **Die Ereignisse nicht abholen.** Ohne `pygame.event.get()` in jedem Bild glaubt Windows nach ein paar Sekunden, das Programm sei abgestürzt: "Keine Rückmeldung".
---
[en] **Not clearing the picture.** Without `screen.fill(...)`, the old pictures stay, and your boat draws a long trail behind it.

**Waiting in the loop.** `time.sleep(2)` freezes everything, even the X of the window. Instead, remember **when** something should happen.
[de] **Das Bild nicht löschen.** Ohne `screen.fill(...)` bleiben die alten Bilder stehen, und dein Boot zieht einen langen Streifen hinter sich her.

**In der Schleife warten.** `time.sleep(2)` friert alles ein, sogar das X des Fensters. Merk dir stattdessen, **wann** etwas passieren soll.
```py run
wait, now, happened = 0.05, 0, []
for frame in range(6):
    now += 0.016
    if not happened and now >= wait:
        happened.append(frame)
print("happened in frame", happened[0])
```
## turn
[en] Each frame, the boat moves by `speed`. If it is at 10 or more, it stops at 10 and the loop ends. Print `x` in each frame.
[de] In jedem Bild bewegt sich das Boot um `speed`. Bei 10 oder mehr hält es bei 10 an, und die Schleife endet. Gib in jedem Bild `x` aus.
```py starter
x, speed = 0, 4
running = True
while running:

    running = False
```
```py solution needs=10
x, speed = 0, 4
running = True
while running:
    x += speed
    if x >= 10:
        x = 10
        running = False
    print(x)
```
## extra | Events or state? | Ereignis oder Zustand?
[en] There are two questions about a key:

- "Has it **just** been pressed?" for jumping, shooting, menus: an **event** such as `KEYDOWN`
- "Is it **being held down**?" for walking: the **state**, `pygame.key.get_pressed()`

If you use the state for jumping, the figure jumps again in every frame.
[de] Zu einer Taste gibt es zwei Fragen:

- "Wurde sie **gerade eben** gedrückt?" fürs Springen, Schießen, Menüs: ein **Ereignis** wie `KEYDOWN`
- "Wird sie **gehalten**?" fürs Laufen: der **Zustand**, `pygame.key.get_pressed()`

Nimmst du den Zustand fürs Springen, springt die Figur in jedem Bild aufs Neue.
```py run
held = [False, True, True, True, False, True]
before, jumps, steps = False, 0, 0
for now in held:
    if now and not before:
        jumps += 1
    if now:
        steps += 1
    before = now
print("jumps:", jumps, "steps:", steps)
```

# dt
## why
[en] An old computer draws 30 pictures per second, a new one 144. Shall the boat really be almost five times as fast there? No: a boat has a speed in metres per second, no matter how often somebody looks.
[de] Ein alter Computer zeichnet 30 Bilder pro Sekunde, ein neuer 144. Soll das Boot dort wirklich fast fünfmal so schnell sein? Nein: Ein Boot hat eine Geschwindigkeit in Metern pro Sekunde, egal wie oft jemand hinsieht.
## lines
```py
def drive(dts, speed=100):
    x = 0.0
    for dt in dts:
        x += speed * dt
    return round(x)

print(drive([0.02] * 50))
print(drive([0.01] * 100))
print(drive([0.02] * 25 + [0.5]))
```
[en]
- `dts` are the lengths of the single frames in seconds.
- The position is a decimal number. Otherwise small steps would be rounded away.
- Each frame has its own length.
- 100 pixels per second times the part of a second that has passed.
- Only round for drawing.
- 50 long frames: one second.
- 100 short frames: also one second. The same place!
- Even a frame that got stuck is made up for with a big step.
[de]
- `dts` sind die Längen der einzelnen Bilder in Sekunden.
- Die Position ist eine Kommazahl. Sonst würden kleine Schritte weggerundet.
- Jedes Bild hat seine eigene Länge.
- 100 Pixel pro Sekunde mal der vergangene Teil einer Sekunde.
- Erst zum Zeichnen runden.
- 50 lange Bilder: eine Sekunde.
- 100 kurze Bilder: auch eine Sekunde. Derselbe Ort!
- Selbst ein Bild, das gehakt hat, wird mit einem großen Schritt aufgeholt.
## mistakes
[en] **Storing the position in a Rect.** A `pygame.Rect` knows only whole numbers. A step of 0.8 pixels becomes 0, and the boat does not move at all.
[de] **Die Position in einem Rect speichern.** Ein `pygame.Rect` kennt nur ganze Zahlen. Aus einem Schritt von 0.8 Pixeln wird 0, und das Boot bewegt sich gar nicht.
```py run
whole, exact = 0, 0.0
for _ in range(100):
    whole = int(whole + 0.8)
    exact += 0.8
print(whole, round(exact))
```
[en] Keep `x` as a decimal number of your own, and set `rect.x = round(x)` before drawing. Or take `pygame.FRect`.
[de] Behalte `x` als eigene Kommazahl und setz vor dem Zeichnen `rect.x = round(x)`. Oder nimm `pygame.FRect`.
---
[en] **A huge step.** If the window is moved, `dt` can be one second long. Then the ball flies straight through the wall. Limit it: `dt = min(dt, 0.05)`.
[de] **Ein riesiger Schritt.** Wird das Fenster verschoben, kann `dt` eine Sekunde lang sein. Dann fliegt der Ball glatt durch die Wand. Begrenze es: `dt = min(dt, 0.05)`.
## turn
[en] A stone falls: in each frame, first `speed` grows by `gravity * dt`, then `y` by `speed * dt`. Complete the loop.
[de] Ein Stein fällt: In jedem Bild wächst erst `speed` um `gravity * dt`, dann `y` um `speed * dt`. Vervollständige die Schleife.
```py starter
y, speed, gravity = 0.0, 0.0, 10
dt = 0.5
for _ in range(4):

    print(speed, y)
```
```py solution needs=gravity+*+dt,speed+*+dt
y, speed, gravity = 0.0, 0.0, 10
dt = 0.5
for _ in range(4):
    speed += gravity * dt
    y += speed * dt
    print(speed, y)
```
## extra | Smooth movements | Weiche Bewegungen
[en] Movements that start and stop abruptly look like a machine. A simple trick: in each frame, go a certain **share** of the remaining way. Fast at first, then slower and slower.
[de] Bewegungen, die ruckartig beginnen und enden, wirken wie eine Maschine. Ein einfacher Trick: Geh in jedem Bild einen bestimmten **Anteil** des restlichen Wegs. Erst schnell, dann immer langsamer.
```py run
x, goal = 0, 100
for frame in range(6):
    x += (goal - x) * 0.4
    print("#" * round(x / 4), round(x))
```
[en] That is how a camera follows the player in many games. So that it is equally fast with every frame rate, professionals write `1 - 0.5 ** (dt / 0.1)` for the share: half of the way in a tenth of a second.
[de] So folgt in vielen Spielen die Kamera der Figur. Damit es bei jeder Bildrate gleich schnell ist, schreiben Profis für den Anteil `1 - 0.5 ** (dt / 0.1)`: den halben Weg in einer Zehntelsekunde.

# rect
## why
[en] Does the boat touch the crate? With the exact shapes, that is hard to calculate. With two rectangles, it is four comparisons. Nearly every game cheats like this, and nobody notices.
[de] Berührt das Boot die Kiste? Mit den genauen Formen ist das schwer zu berechnen. Mit zwei Rechtecken sind es vier Vergleiche. Fast jedes Spiel schummelt so, und niemand merkt es.
## lines
```py
import pygame

boat = pygame.Rect(0, 0, 40, 10)
boat.midbottom = (100, 200)
print(boat.topleft, boat.centerx)
crates = [pygame.Rect(x, 185, 16, 16) for x in (0, 50, 115)]
print(boat.collidelistall(crates))
boat.move_ip(-20, 0)
print(boat.collidelist(crates))
smaller = boat.inflate(-20, 0)
print(smaller.width, smaller.colliderect(crates[1]))
```
[en]
- Rectangles also work without a window.
- Left, top, width, height.
- You may put any point of the rectangle in place. Here the middle of its lower edge.
- All the others follow by themselves.
- Three crates.
- The numbers of **all** crates that are touched: only the last.
- `move_ip` moves the boat itself ("in place").
- The number of the **first** one touched. -1 would mean: none.
- 10 less on the left and on the right.
- A slightly smaller box feels fairer: the tiny touch at the edge no longer counts.
[de]
- Rechtecke gehen auch ohne Fenster.
- Links, oben, Breite, Höhe.
- Du darfst jeden Punkt des Rechtecks festlegen. Hier die Mitte der Unterkante.
- Alle anderen folgen von selbst.
- Drei Kisten.
- Die Nummern **aller** berührten Kisten: nur die letzte.
- `move_ip` verschiebt das Boot selbst ("in place").
- Die Nummer der **ersten** berührten. -1 hieße: keine.
- Links und rechts je 10 weniger.
- Eine etwas kleinere Box fühlt sich fairer an: Die winzige Berührung am Rand zählt nicht mehr.
## mistakes
[en] **y grows downwards.** On the screen, (0, 0) is at the top left. Whoever wants to go up has to subtract.
[de] **y wächst nach unten.** Auf dem Bildschirm liegt (0, 0) oben links. Wer nach oben will, muss abziehen.
```py run
import pygame
boat = pygame.Rect(50, 100, 20, 20)
print(boat.move(0, -30).y, boat.top < boat.bottom)
```
---
[en] **move without storing.** `boat.move(5, 0)` returns a **new** rectangle and does not touch the old one. Either `boat = boat.move(5, 0)` or `boat.move_ip(5, 0)`.
[de] **move ohne zu speichern.** `boat.move(5, 0)` liefert ein **neues** Rechteck und fasst das alte nicht an. Entweder `boat = boat.move(5, 0)` oder `boat.move_ip(5, 0)`.
```py run
import pygame
boat = pygame.Rect(0, 0, 10, 10)
boat.move(5, 0)
print(boat.x)
```
## turn
[en] Remove all crates that touch the boat from the list, and print how many were caught and how many are left.
[de] Entferne alle Kisten, die das Boot berühren, aus der Liste, und gib aus, wie viele gefangen wurden und wie viele übrig sind.
```py starter
import pygame

boat = pygame.Rect(50, 50, 40, 20)
crates = [pygame.Rect(x, 55, 10, 10) for x in (0, 45, 60, 85, 200)]

```
```py solution needs=colliderect
import pygame

boat = pygame.Rect(50, 50, 40, 20)
crates = [pygame.Rect(x, 55, 10, 10) for x in (0, 45, 60, 85, 200)]
left = [crate for crate in crates if not boat.colliderect(crate)]
print(len(crates) - len(left), len(left))
```
## extra | Circles and exact shapes | Kreise und genaue Formen
[en] For round things, circles are fairer: two touch each other if their distance is smaller than both radii together. `math.hypot` calculates the distance.
[de] Für runde Dinge sind Kreise fairer: Zwei berühren sich, wenn ihr Abstand kleiner ist als beide Radien zusammen. `math.hypot` berechnet den Abstand.
```py run
import math

def touch(a, b):
    (ax, ay, ar), (bx, by, br) = a, b
    return math.hypot(ax - bx, ay - by) < ar + br

print(touch((0, 0, 5), (6, 6, 5)))
print(touch((0, 0, 5), (8, 8, 5)))
```
[en] Would the squares around the second pair overlap? Yes! For pixel-exact shapes, pygame has `pygame.mask`. It is slow, so first ask with rectangles, and only look closely if they touch.
[de] Würden sich die Quadrate um das zweite Paar überschneiden? Ja! Für pixelgenaue Formen hat pygame `pygame.mask`. Das ist langsam, also frag erst mit Rechtecken und sieh nur bei einer Berührung genau hin.

# states
## why
[en] In the title menu, the space bar means "start", in the game "jump", and at the end "once more". Without order, you get a tangle of `if`. If the game always knows **which screen** it is on, everything becomes simple again.
[de] Im Titelmenü heißt die Leertaste "Start", im Spiel "Springen" und am Ende "Noch einmal". Ohne Ordnung gibt das ein Knäuel aus `if`. Weiß das Spiel immer, **auf welchem Bildschirm** es ist, wird alles wieder einfach.
## lines
```py
class Title:
    def key(self, name):
        return Play() if name == "space" else self

class Play:
    lives = 2
    def key(self, name):
        if name == "hit":
            self.lives -= 1
        return self if self.lives else Title()

screen = Title()
for name in ["hit", "space", "hit", "space", "hit"]:
    screen = screen.key(name)
    print(type(screen).__name__, end=" ")
```
[en]
- Each screen is a class of its own.
- All of them have the same methods. That is the interface.
- It answers with the next screen: a new game, or simply itself.
- The game.
- State that belongs only to this screen. In a new game, it begins from scratch.
- The same method, a different behaviour.
- Something hits us.
- One life less.
- Go on as long as there are lives, then back to the title.
- One single variable says where we are.
- A few key presses.
- The loop does not know any screen by name. A new one can be added without changing it.
- `hit` does nothing in the title, and `space` does nothing in the game.
[de]
- Jeder Bildschirm ist eine eigene Klasse.
- Alle haben dieselben Methoden. Das ist das Interface.
- Die Antwort ist der nächste Bildschirm: ein neues Spiel oder einfach er selbst.
- Das Spiel.
- Zustand, der nur zu diesem Bildschirm gehört. In einem neuen Spiel beginnt er von vorn.
- Dieselbe Methode, anderes Verhalten.
- Etwas trifft uns.
- Ein Leben weniger.
- Weiter, solange es Leben gibt, dann zurück zum Titel.
- Eine einzige Variable sagt, wo wir sind.
- Ein paar Tastendrücke.
- Die Schleife kennt keinen Bildschirm mit Namen. Ein neuer kann dazukommen, ohne sie zu ändern.
- `hit` tut im Titel nichts, und `space` tut im Spiel nichts.
## mistakes
[en] **Many switches at once.** With `in_menu`, `playing`, `paused` and `game_over` there are 16 combinations, and most of them are nonsense. One variable with one state cannot contradict itself.
[de] **Viele Schalter zugleich.** Mit `in_menu`, `playing`, `paused` und `game_over` gibt es 16 Kombinationen, und die meisten sind Unsinn. Eine Variable mit einem Zustand kann sich nicht widersprechen.
```py run
from itertools import product
print(len(list(product([True, False], repeat=4))))
```
---
[en] **Forgetting to reset.** In the second game, the points of the first are still there. If each game is a **new object**, that cannot happen.
[de] **Zurücksetzen vergessen.** Im zweiten Spiel sind die Punkte des ersten noch da. Ist jedes Spiel ein **neues Objekt**, kann das nicht passieren.
## turn
[en] A traffic light changes from `green` to `yellow`, then `red`, then `green` again. Fill the dictionary `NEXT`.
[de] Eine Ampel wechselt von `green` zu `yellow`, dann `red`, dann wieder `green`. Fülle das Dictionary `NEXT`.
```py starter
NEXT = {}

light = "green"
for _ in range(4):
    print(light)
    light = NEXT[light]
```
```py solution needs="yellow"
NEXT = {"green": "yellow", "yellow": "red", "red": "green"}

light = "green"
for _ in range(4):
    print(light)
    light = NEXT[light]
```
## extra | A stack of screens | Ein Stapel aus Bildschirmen
[en] For a pause, the game should not be thrown away, only wait. So put the pause menu **on top**. Only the top screen gets the keys. If it goes away, the game below continues exactly where it stopped.
[de] Bei einer Pause soll das Spiel nicht weggeworfen werden, sondern nur warten. Leg das Pausenmenü also **obendrauf**. Nur der oberste Bildschirm bekommt die Tasten. Verschwindet er, geht das Spiel darunter genau dort weiter, wo es stand.
```py run
stack = ["title"]
stack.append("game: 40 points")
stack.append("pause")
print("keys go to:", stack[-1])
stack.pop()
print("and on with:", stack[-1])
```
[en] You know that from the observatory: function calls work the same way. This is how PyQuest is built, and even this lesson is lying on top of the town map right now.
[de] Das kennst du aus der Sternwarte: Funktionsaufrufe arbeiten genauso. So ist PyQuest gebaut, und auch diese Lektion liegt gerade auf der Stadtkarte.

# assets
## why
[en] Rectangles are enough to find out whether a game is fun. Pictures and sounds then make a world of it. A short "splash" when catching a crate changes more than a hundred lines of code.
[de] Um herauszufinden, ob ein Spiel Spaß macht, reichen Rechtecke. Bilder und Töne machen dann eine Welt daraus. Ein kurzes "Platsch" beim Fangen einer Kiste verändert mehr als hundert Zeilen Code.
## lines
```py
import pygame

sheet = pygame.Surface((48, 16), pygame.SRCALPHA)
sheet.fill("red", (16, 0, 16, 16))
frames = [sheet.subsurface((x, 0, 16, 16)) for x in (0, 16, 32)]
print(len(frames), frames[1].get_at((0, 0))[:3])
big = pygame.transform.scale_by(frames[1], 3)
print(big.get_size())
left = pygame.transform.flip(big, True, False)
print(left.get_size(), frames[0].get_at((0, 0)).a)
```
[en]
- Pictures are called **surfaces**. They work without a window, too.
- A strip of three pictures. In a game you load it: `pygame.image.load(...)`. `SRCALPHA` allows transparent places.
- For the example, we paint the middle one red.
- Cut the strip into single pictures, 16 pixels wide each.
- The colour of the first pixel: red, green, blue.
- Enlarge three times. For pixel art, only whole numbers look good.
- 16 times 3.
- Mirrored: one drawing is enough for both directions.
- The first picture is still empty: alpha 0 means transparent.
[de]
- Bilder heißen **Surfaces**. Auch sie gehen ohne Fenster.
- Ein Streifen mit drei Bildern. Im Spiel lädst du ihn: `pygame.image.load(...)`. `SRCALPHA` erlaubt durchsichtige Stellen.
- Für das Beispiel malen wir das mittlere rot an.
- Den Streifen in einzelne Bilder schneiden, je 16 Pixel breit.
- Die Farbe des ersten Pixels: Rot, Grün, Blau.
- Dreifach vergrößern. Bei Pixel-Art sehen nur ganze Zahlen gut aus.
- 16 mal 3.
- Gespiegelt: Eine Zeichnung reicht für beide Richtungen.
- Das erste Bild ist noch leer: Alpha 0 heißt durchsichtig.
## mistakes
[en] **Loading in the loop.** Then the hard disk is read 60 times per second, and the game stutters. Load everything once, and keep it in a dictionary.
[de] **In der Schleife laden.** Dann wird 60-mal pro Sekunde von der Festplatte gelesen, und das Spiel ruckelt. Lade alles einmal und bewahre es in einem Dictionary auf.
```py run
from functools import cache

@cache
def load(name):
    print("reading", name)
    return name.upper()

for frame in range(3):
    picture = load("boat.png")
```
---
[en] **Forgetting convert_alpha.** The game works, but every picture has to be converted anew each time it is drawn. `convert_alpha()` does it once. It needs a window, so load only after `set_mode`.
[de] **convert_alpha vergessen.** Das Spiel läuft, aber jedes Bild muss bei jedem Zeichnen neu umgerechnet werden. `convert_alpha()` erledigt das einmal. Es braucht ein Fenster, also lade erst nach `set_mode`.
## turn
[en] An animation: every picture is shown for 0.1 seconds, then the next one, and after the last the first again. Write `frame_at(seconds, count)`, which returns the number of the picture.
[de] Eine Animation: Jedes Bild ist 0.1 Sekunden zu sehen, dann das nächste, und nach dem letzten wieder das erste. Schreib `frame_at(seconds, count)`, das die Nummer des Bildes liefert.
```py starter
def frame_at(seconds, count):


print([frame_at(s, 3) for s in (0, 0.05, 0.15, 0.25, 0.35)])
```
```py solution needs=%,return
def frame_at(seconds, count):
    return int(seconds / 0.1) % count

print([frame_at(s, 3) for s in (0, 0.05, 0.15, 0.25, 0.35)])
```
## extra | Making a tone yourself | Einen Ton selbst machen
[en] A sound is only a long list of numbers: how far is the loudspeaker pushed out at this moment? 440 waves per second make the note A. With the module `wave`, you can write such a file yourself:
[de] Ein Klang ist nur eine lange Liste von Zahlen: Wie weit ist der Lautsprecher in diesem Moment ausgelenkt? 440 Wellen pro Sekunde ergeben den Ton A. Mit dem Modul `wave` kannst du so eine Datei selbst schreiben:
```py run
import math
import wave
from array import array

rate = 22050
values = array("h", [int(9000 * math.sin(2 * math.pi * 440 * n / rate))
                     for n in range(rate // 2)])
with wave.open("beep.wav", "wb") as file:
    file.setnchannels(1)
    file.setsampwidth(2)
    file.setframerate(rate)
    file.writeframes(values.tobytes())
print(len(values) / rate, "seconds")
```
[en] Raise the 440 while it plays, and it sounds like "you have won". Let it fall, and everybody knows: that was wrong.
[de] Lass die 440 beim Abspielen steigen, und es klingt nach "gewonnen". Lass sie fallen, und alle wissen: Das war falsch.

# plan
## why
[en] Nobody builds a sailing ship first. You begin with a plank that floats, then a raft, then a boat. At every point you have something that swims. Plan your game in exactly this way.
[de] Niemand baut als Erstes ein Segelschiff. Man beginnt mit einem Brett, das schwimmt, dann ein Floß, dann ein Boot. In jedem Moment hast du etwas, das schwimmt. Genau so planst du dein Spiel.
## lines
```py
ideas = [("boat moves", 1), ("crates fall", 1), ("counter", 1),
         ("sound", 2), ("shop", 3), ("online mode", 3)]

first = [name for name, priority in ideas if priority == 1]
later = [name for name, priority in ideas if priority == 2]
print("version 1:", ", ".join(first))
print("if it is fun:", ", ".join(later))
print("written down:", len(ideas) - len(first) - len(later))
```
[en]
- All ideas are allowed. Write them down, then they do not get lost.
- Give each a number: 1 = no game without it.
- Only what is really necessary. With this you can already play!
- What makes it nicer.
- Three things. You can manage that in a weekend.
- First play, then decide.
- The big ideas wait. Perhaps they are your second game.
[de]
- Alle Ideen sind erlaubt. Schreib sie auf, dann gehen sie nicht verloren.
- Gib jeder eine Zahl: 1 = ohne das kein Spiel.
- Nur was wirklich nötig ist. Damit kannst du schon spielen!
- Was es schöner macht.
- Drei Dinge. Das schaffst du an einem Wochenende.
- Erst spielen, dann entscheiden.
- Die großen Ideen warten. Vielleicht sind sie dein zweites Spiel.
## mistakes
[en] **Starting with the menu.** Title picture, settings, story: all finished, and the game itself is boring. Build the part first that is supposed to be fun.
[de] **Mit dem Menü anfangen.** Titelbild, Einstellungen, Geschichte: alles fertig, und das Spiel selbst ist langweilig. Bau zuerst den Teil, der Spaß machen soll.
---
[en] **Rules and drawing in one lump.** Then you can only test by playing. Keep the rules in classes of their own that do not know pygame, and pytest can play for you.
[de] **Regeln und Zeichnen in einem Klumpen.** Dann kannst du nur durch Spielen testen. Halte die Regeln in eigenen Klassen, die pygame nicht kennen, dann kann pytest für dich spielen.
```py run
class Rules:
    def __init__(self):
        self.lives, self.caught = 3, 0

    def crate(self, hit):
        if hit:
            self.caught += 1
        else:
            self.lives -= 1

game = Rules()
for hit in (True, False, True):
    game.crate(hit)
assert (game.lives, game.caught) == (2, 2)
print("the rules are right")
```
## turn
[en] Balancing: the game should get harder. Write `gap(level)`: the time between two crates starts at 2.0 seconds, gets 0.25 shorter with every level, but never less than 0.5.
[de] Balancing: Das Spiel soll schwerer werden. Schreib `gap(level)`: Die Zeit zwischen zwei Kisten beginnt bei 2.0 Sekunden, wird mit jedem Level 0.25 kürzer, aber nie kleiner als 0.5.
```py starter
def gap(level):


print([gap(level) for level in (0, 1, 4, 20)])
```
```py solution needs=0.5,return
def gap(level):
    return max(0.5, 2.0 - 0.25 * level)

print([gap(level) for level in (0, 1, 4, 20)])
```
## extra | What makes a game feel good? | Was fühlt sich gut an?
[en] The same rules can feel dull or wonderful. It is the small answers of the game that count:

- **Every action gets a reaction:** a sound, a small jump, a spark.
- **A tiny pause** of a few hundredths of a second makes a hit feel strong.
- **Forgiveness:** whoever presses "jump" a moment too late may still jump. Professionals call this "coyote time".
- **Clear goals:** the player always knows what to do next.
- **Fair difficulty:** just hard enough. Whoever loses should think: "Once more!"

A good exercise: take a game that you like, and write down everything that happens on the screen within a single second.
[de] Dieselben Regeln können sich öde oder wunderbar anfühlen. Es kommt auf die kleinen Antworten des Spiels an:

- **Jede Aktion bekommt eine Reaktion:** ein Ton, ein kleiner Hüpfer, ein Funke.
- **Eine winzige Pause** von ein paar Hundertstelsekunden lässt einen Treffer stark wirken.
- **Nachsicht:** Wer einen Moment zu spät auf "Springen" drückt, darf trotzdem noch springen. Profis nennen das "Coyote Time".
- **Klare Ziele:** Man weiß immer, was als Nächstes zu tun ist.
- **Faire Schwierigkeit:** gerade schwer genug. Wer verliert, sollte denken: "Noch einmal!"

Eine gute Übung: Nimm ein Spiel, das du magst, und schreib alles auf, was in einer einzigen Sekunde auf dem Bildschirm passiert.

# share
## why
[en] A game that nobody plays is only half finished. As soon as somebody else plays it, you notice what is still missing: they do not have Python, they do not know the keys, and they click where you never clicked.
[de] Ein Spiel, das niemand spielt, ist nur halb fertig. Sobald jemand anders spielt, merkst du, was noch fehlt: Dort gibt es kein Python, niemand kennt die Tasten, und es wird geklickt, wo du nie geklickt hast.
## lines
```py show
import sys
from pathlib import Path

def asset(name):
    here = getattr(sys, "_MEIPASS", Path(__file__).parent)
    return Path(here) / "assets" / name

def save_file():
    folder = Path.home() / ".my_boat_game"
    folder.mkdir(exist_ok=True)
    return folder / "scores.json"
```
[en]
- PyInstaller leaves a note in `sys`.
- For the paths.
- One function for all pictures and sounds.
- In the packed game, the files lie in a temporary folder with this name. Otherwise next to your program.
- So both work, during development and on other computers.
- High scores do **not** belong in the program folder. Often you may not write there.
- A folder in the user's home directory.
- Create it if it is not there yet.
- There the scores even survive a new version of the game.
[de]
- PyInstaller hinterlässt eine Notiz in `sys`.
- Für die Pfade.
- Eine Funktion für alle Bilder und Töne.
- Im gepackten Spiel liegen die Dateien in einem temporären Ordner mit diesem Namen. Sonst neben deinem Programm.
- So klappt beides, beim Entwickeln und auf anderen Computern.
- Bestenlisten gehören **nicht** in den Programmordner. Oft darf man dort nicht schreiben.
- Ein Ordner im Benutzerverzeichnis.
- Anlegen, falls es ihn noch nicht gibt.
- Dort überleben die Ergebnisse sogar eine neue Version des Spiels.
## mistakes
[en] **"But it works on my computer!"** There, all files and packages are present. Test on a computer without Python, or at least in another folder.
[de] **"Bei mir läuft es aber!"** Dort sind ja alle Dateien und Pakete vorhanden. Teste auf einem Computer ohne Python oder wenigstens in einem anderen Ordner.
---
[en] **A window that closes at once.** With `--windowed`, there is no terminal for the traceback. For testing, build once without it, and start the `.exe` in a terminal. Then you see the error.
[de] **Ein Fenster, das sofort zugeht.** Mit `--windowed` gibt es kein Terminal für den Traceback. Bau zum Testen einmal ohne und starte die `.exe` in einem Terminal. Dann siehst du den Fehler.
```py show
python -m PyInstaller --add-data "assets;assets" game.py
dist\game\game.exe
```
## turn
[en] A game keeps the best three results. Write `add_score(scores, name, points)`, which returns the new list, best first, with three entries at most.
[de] Ein Spiel behält die besten drei Ergebnisse. Schreib `add_score(scores, name, points)`: Es liefert die neue Liste, das beste zuerst, höchstens drei Einträge.
```py starter
def add_score(scores, name, points):


scores = []
for name, points in [("Mia", 5), ("Leo", 9), ("Ada", 7), ("Ben", 2)]:
    scores = add_score(scores, name, points)
print(scores)
```
```py solution needs=sorted
def add_score(scores, name, points):
    scores = scores + [(name, points)]
    return sorted(scores, key=lambda s: s[1], reverse=True)[:3]

scores = []
for name, points in [("Mia", 5), ("Leo", 9), ("Ada", 7), ("Ben", 2)]:
    scores = add_score(scores, name, points)
print(scores)
```
## extra | How it goes on | Wie es weitergeht
[en] You have reached the last lesson of the last building. You can now build programs that remember things, go online, and make people happy. Where to next?

- **Games:** publish yours on itch.io, or take part in a game jam: a whole game in one weekend.
- **Websites:** Flask or Django. Your knowledge of HTTP and databases is exactly what you need.
- **Data and AI:** pandas, then scikit-learn.
- **Little helpers:** what annoys you every week? Let Python do it.
- **Working with others:** look for a project on GitHub with the label "good first issue".

The best way to learn is always the same: build something that **you** want to have.
[de] Du bist in der letzten Lektion des letzten Gebäudes. Du kannst jetzt Programme bauen, die sich etwas merken, ins Netz gehen und Leuten Freude machen. Wohin als Nächstes?

- **Spiele:** Veröffentliche deins auf itch.io oder mach bei einem Game Jam mit: ein ganzes Spiel an einem Wochenende.
- **Websites:** Flask oder Django. Was du über HTTP und Datenbanken weißt, brauchst du dort genau so.
- **Daten und KI:** pandas, danach scikit-learn.
- **Kleine Helfer:** Was nervt dich jede Woche? Lass es Python machen.
- **Mit anderen:** Such auf GitHub ein Projekt mit dem Etikett "good first issue".

Am besten lernst du immer auf dieselbe Weise: Bau etwas, das **du** haben willst.
