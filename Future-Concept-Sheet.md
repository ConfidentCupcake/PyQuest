# PyQuest: Future Concept Sheet

As of 26 December 2026. This sheet collects what PyQuest should get next. Part of it is built: see
[Where the work stopped](#where-the-work-stopped).

**How to read it:** each idea says what it is, where the game stands today, and how it could work. The details under
"How it could work" are suggestions and can still change. **Size** is a rough comparison: S = small, M = medium,
L = large, XL = very large.

## Where the work stopped

**Stopped on 26 December 2026, inside section 2 and 3. Go on with 2.4 and 3.4.** "Today" in the ideas below describes the game
before this work.

**Built and tested**
- Section 1 completely: tutorials, explanations of mistakes, glossary, watching code run, error trainer.
- 2.1 More questions: 786 instead of 320, 30 to 38 in every building, each with a level from 1 to 3.
- 2.2 Deeper lessons: all 154 lessons have the six parts, in English and German.
- 2.5 Placement test, 2.6 smart review, 2.7 skill overview, 2.8 certificate (as a picture).
- 3.1 Daily challenge, 3.2 survival, 3.3 code golf with 12 tasks, 3.5 boss rush.
- 2.3 Endless boss, in every building with a beaten boss and in the Arcade.

**Next steps, in this order**
1. **2.4 and 3.4 Variety and new mini-games:** not begun. Do them together. The buildings from the Lighthouse on need them most.
2. **Rest of 2.3:** endless rounds for Weight Rack, Type Sorter and Slice Shooter.
3. **3.6 Ghost race**, then sections 4 to 8.

**Good to know**
- Levels of the older 320 questions were estimated from the length of their code. Some may need a correction by hand.
- It was not checked whether every single lesson has four questions of its own (a goal of 2.1).
- The online boards for the daily challenge and code golf need the new `online/firestore.rules`: copy the file into the
  Firebase console and publish it again. Until then these scores stay on the computer. All other boards keep working.
- The new rules were only tested with the imitated database of the tests, not with the real Firebase project.
- Nothing of this work is committed to git yet.
- The parts of the lessons are in `deeper.md` of every building. `read_deeper` in `pyquest/content.py` reads them,
  `pyquest/states/parts.py` shows them, and `tools/validate.py` runs all their programs.
- "How it works" is still the old text of each lesson. Pictures and animations for it (an idea of 2.2) do not exist yet.
- The German and English texts of the parts were not read by a second person yet.
- How a new mini-game is added: a class in `pyquest/states/play.py`, its rules in `pyquest/games/rules.py`, its rounds in the
  `games.toml` of a building, a check in `tools/validate.py`, a tutorial in `content/tutorials.toml` and its texts in
  `content/i18n/`.

**Decided while building** (can still be changed)
- The daily challenge has a beginner and an expert version.
- Skipped buildings do not count for a finished map.
- The exercise and the extra pages of a lesson can be skipped. A solved exercise gives 5 XP, once.
- Rounds in calm mode are on the same boards as the fast ones.

## Overview

| # | Idea | Size | Needs first | Status |
|---|---|---|---|---|
| 1.1 | Tutorial for each mini-game | M | | done |
| 1.2 | In-depth explanation of why something is wrong | L | | done |
| 1.3 | Python glossary | M | | done |
| 1.4 | Watch code run | L | | done |
| 1.5 | Error message trainer | M | | done |
| 2.1 | More questions in every module | L | | done |
| 2.2 | Deeper lessons, step by step | XL | | done |
| 2.3 | Endless tasks and endless boss fights | M | 2.1 | partly |
| 2.4 | More variety in all buildings | XL | goes together with 3.4 | open |
| 2.5 | Placement test | M | levels for the questions (2.1) | done |
| 2.6 | Smart review | S | | done |
| 2.7 | Skill overview | M | | done |
| 2.8 | Certificate | S | | done |
| 3.1 | Daily challenge | M | 2.1, accounts | done |
| 3.2 | Survival mode | M | levels for the questions (2.1) | done |
| 3.3 | Code golf | M | | done |
| 3.4 | More mini-games | XL | 1.1 | open |
| 3.5 | Boss rush | S | | done |
| 3.6 | Ghost race | M | accounts, only for racing friends | open |
| 4.1 | A map that grows | M | | open |
| 4.2 | Livelier reactions | M | | open |
| 4.3 | Your own character | M | | open |
| 4.4 | A story | L | | open |
| 4.5 | Side quests | L | | open |
| 5.1 | Module: data structures | L | | open |
| 5.2 | Module: windows and buttons | L | | open |
| 5.3 | Module: your own website | L | | open |
| 5.4 | Module: reading other people's code | L | | open |
| 5.5 | Sharing solutions | L | accounts, 5.4 | open |
| 6.1 | Save the whole progress online | L | accounts | open |
| 7.1 | Friends and groups | L | accounts | open |
| 7.2 | Teacher view | L | 6.1, 7.1 | open |
| 7.3 | Level editor | L | accounts, reporting from 5.5 | open |
| 8.1 | A real installer | M | | open |
| 8.2 | Automatic updates | M | 8.1 | open |
| 8.3 | Feedback button | S | accounts | open |
| 8.4 | Controller support | M | | open |
| 8.5 | More languages | XL | finished texts (2.2) | open |

---

## 1. Better explanations

### 1.1 A short tutorial for each mini-game (done)
**Today:** every game starts with a page of rules, and then it counts at once.

**How it could work**
- The first time you open a game, it plays one easy task together with you.
- Each step waits for the right key: "Press Up to put the plate on the bar."
- No hearts can be lost, and the tutorial gives no points.
- It can be skipped, and "Show me again" on the start page repeats it.

**Done when:** somebody who has never seen the game can solve the second task without help.

### 1.2 An in-depth explanation of why something is wrong (done)
**Today:** after a wrong answer you see the right one and a short reason, the same for every mistake.

**How it could work**
- **Your mistake:** the game recognises typical wrong answers. For `2 + 3 * 4` and the answer 20 it says: "You added first."
- **Step by step:** the calculation or the program runs line by line, with the values shown next to it.
- **The rule behind it:** one sentence, with a link to the lesson and the glossary.
- **Try again:** a similar task directly afterwards, to check that it is clear now.

The short reason stays on the first screen. The long explanation opens with a key, so nobody is forced to read it.

### 1.3 A Python glossary (done)
**How it could work**
- Opens with one key from everywhere: map, lesson, code editor.
- Each entry has one simple sentence, a small example with its output, a typical mistake and a link to the lesson.
- It has a search, and entries can be found by building or by topic.
- Words in lessons that are in the glossary are marked and can be opened.
- Terms you have not learned yet are visible, with a note on which building explains them.

### 1.4 Watch code run (done)
**Today:** examples in the lessons show their output, but not what happens in between.

**How it could work**
- One key turns any example into a slow-motion view. The current line is marked, and you go forward **and back**.
- The variables stand next to the code. A value that has just changed lights up.
- Loops show which round they are in, and functions show their own box of variables.
- The same view explains wrong answers (1.2), and it works for your own code in the projects.

**Good to know:** the code still runs in its own process with a time limit, so an endless loop cannot stop the game.

### 1.5 Error message trainer (done)
**How it could work**
- You see a program and its real Python error message.
- Three questions: Which line? What kind of error? What repairs it?
- It starts with simple errors (`NameError`, a missing colon) and goes on to long messages through several functions.
- Every kind of error gets its own page in the glossary (1.3).

---

## 2. Learning content

### 2.1 More questions in every module (done)
**Today:** 320 questions in 23 buildings, 12 to 17 in each. A drill asks 10, so they repeat quickly.

**Goal:** 30 to 40 questions per building, so about 700 to 900 in total.

**How it could work**
- Every question gets a **level** from 1 (easy) to 3 (hard). The placement test, survival mode and daily challenge need it.
- Every lesson gets at least 4 questions of its own.
- Some questions are made by the game itself with new numbers, for example arithmetic, slices and `range`.

### 2.2 A more in-depth explanation in each module, for each step (done)
**Today:** 154 lessons, most of them short.

**How it could work:** every lesson step gets the same parts:
1. **What it is for:** a problem from everyday life.
2. **How it works:** the explanation, with a picture or animation where it helps.
3. **Line by line:** what the example does, with the values after each line.
4. **Typical mistakes:** what goes wrong, and what the error message means.
5. **Your turn:** a small exercise directly after the step.
6. **Go deeper:** an extra page for those who want to know more. It is optional.

### 2.3 Endless tasks and endless boss fights (partly done)
**Today:** a boss fight has 12 questions, and every projectile flies at the same speed.

**How it could work**
- The boss has no end. You play until your hearts are gone.
- After every **5 to 6 questions** the next stage begins: the boss **shoots faster** and the **projectiles fly faster**.
- Each stage is announced ("Stage 3"), with a new colour or a new attack.
- Long questions keep their extra reading time, and there is a top speed. Knowledge should decide, not only typing speed.
- The high score board shows the stage and the number of right answers.
- Calm mode exists here too: the levels get harder, but the speed stays the same.

The same idea fits Weight Rack, Type Sorter and Slice Shooter, because their tasks can be made endlessly.

### 2.4 More variety in all buildings
**Today:** the first nine buildings have the most different games. From the Lighthouse on, most only have Bug Hunt, Line
Puzzle and Trace.

**Goal**
- Every building has at least 4 different games, and one of them exists only there.
- Every game has at least 3 different tasks per building, so that a second round is not the same again.
- At least 2 projects per building, one short and one longer.

### 2.5 A placement test (done)
**How it could work**
- Offered once after the account is made, and later in the settings.
- About 15 to 20 questions. They get harder after right answers and easier after wrong ones.
- The result opens the matching buildings and shows what is worth repeating.
- Skipped buildings count as "skipped", not as "finished". They give no XP, but stay open to play.

### 2.6 Smart review (done)
**Today:** the Review arcade contains missed questions. A question counts as learned when it was right on two different days.

**How it could work**
- A missed question comes back after 1 day, then after 3, then after 7. A mistake starts it again.
- Questions that were right are asked again after some weeks, so that old topics are not forgotten.
- The title screen shows how many questions are due today.

### 2.7 Skill overview (done)
**Today:** the progress page shows what is finished, but not how well you can do it.

**How it could work**
- One bar for each topic, worked out from your right and wrong answers.
- "Your strengths" and "Practise next", with a direct way into the matching drill.
- Topics you have not practised for a long time slowly fade.

### 2.8 Certificate (done)
**How it could work**
- After finishing a map you get a page with your name, the date, the topics and your projects.
- You type the name for it yourself. It is saved only on your computer, as a picture or PDF for printing.
- It says clearly that it comes from a game and is not an official certificate.

---

## 3. Game modes

### 3.1 Daily challenge (done)
**How it could work**
- Everybody gets the **same 10 questions** each day, chosen by the date.
- Only the first try counts for the board of that day.
- A calendar shows on which days you took part.
- So that beginners can take part too, there could be two versions each day: beginner and expert.

### 3.2 Survival mode (done)
**How it could work**
- Three hearts, mixed topics, and the questions get **harder** step by step.
- After every 10 right answers you may choose a help: a heart, more time or skipping one question.
- Difference to the endless boss (2.3): the boss trains **one** topic and gets **faster**. Survival mixes **all** topics and
  gets **harder**.

### 3.3 Code golf (done)
**How it could work**
- A task with ready-made tests. The solution must pass them with as few characters as possible.
- Spaces at the ends of lines and comments do not count.
- Medals for bronze, silver and gold, plus a high score board for each task.
- Afterwards the game shows a short solution **and** a readable one, with the hint that short is not the same as good.

### 3.4 More mini-games
Ideas for games that belong to one building. They also solve point 2.4:

| Building | Idea |
|---|---|
| Printing press | **Token Conveyor:** cut a line of code into its tokens before it reaches the end of the belt |
| Clock tower | **Tree Builder:** put numbers and operators together to the right syntax tree |
| Lighthouse | **Colour Painter:** colour each word of a program by its kind |
| Guild hall | **Wrapping Station:** put decorators around a function in the right order |
| Toy shop | **Magic Repair:** find the special method that a broken toy is missing |
| Racetrack | **Sorting Stage:** sort by hand with the steps of an algorithm and as few swaps as possible |
| Train station | **Signal Box:** set locks so that no two trains use the same track |
| Town hall | **Time Machine:** use git commands to bring a project back to a working state |
| Warehouse | **Database Detective:** solve a case with SQL queries |
| Telegraph office | **Request Relay:** choose method, address and status code so that the message arrives |
| Shipyard | **Collision Lab:** repair the movement and collisions of a small game |
| Any building | **Memory:** find pairs of code and output |

### 3.5 Boss rush (done)
**How it could work**
- All bosses you have already beaten, one after another, with only three hearts for all of them.
- Fewer questions per boss than in a normal fight, and a short break in between.
- The high score board shows how many bosses you managed, and your time.

### 3.6 Ghost race
**How it could work**
- In the typing test, a second cursor shows how fast your own best round was at the same moment.
- Later you can also race the best round of a friend (7.1).
- For a fair race, both must type exactly the same text. So the round has to store its text and the time of each key.

---

## 4. Visuals and motivation

### 4.1 A map that grows
**How it could work**
- Each building has four stages: closed, open, finished, mastered.
- With each stage something is added: lights in the windows, a flag, people in front of the door, flowers, a golden sign.
- The town as a whole changes too: more people, street lights at night, a celebration when a map is complete.

### 4.2 Livelier reactions
Bosses and the hero respond more clearly to right and wrong answers.

**How it could work**
- **Right:** the hero attacks, the boss flashes, stumbles and loses a visible piece of its life bar.
- **Wrong:** the boss laughs or attacks, the hero is thrown back, the heart breaks visibly.
- **Several right in a row:** the attacks get bigger, with a counter on the screen.
- **Last heart, last hit, victory:** each gets its own animation and sound.
- "Screen shake" in the settings also tones these effects down.

### 4.3 Your own character
**Today:** everybody plays the same boy. The Ninja pack in the game already contains 26 characters.

**How it could work**
- Choose a first character when the account is made.
- **Outfits are unlocked with XP.** XP is only a threshold: it is never spent, so nobody loses their level.
- Special outfits for special things, such as finishing a map or winning against all bosses.
- The character appears on the map, in all games and next to the name on the high score boards.

### 4.4 A story
**Today:** each building has a person who greets you, and there is an ending when the town is finished.

**How it could work**
- A villain spreads bugs through the town. That is why every building has a boss.
- Each boss you beat frees its building, which also changes the map (4.1).
- Short scenes at the start, after some bosses and at the end. All of them can be skipped.
- The Harbour continues the story with a new problem.

### 4.5 Side quests
**How it could work**
- People on the map have a sign above their heads and ask for a small program: "Can you sort my shopping list?"
- Each quest is short and uses only what you have already learned.
- The reward is XP, sometimes an outfit (4.3).
- Quests mix topics from several buildings, which the lessons do not do.

---

## 5. New modules

### 5.1 Data structures
Stacks, queues, trees and graphs, with a maze game where you program the route.

- **Lessons:** stack, queue, linked list, tree, graph, depth-first search, breadth-first search, shortest path.
- **Game:** your code steers a figure through a maze. First with fixed steps, later with a search that solves every maze.
- **Project:** a route planner for the PyQuest map.
- **Fits after:** the Racetrack (algorithms and speed).

### 5.2 Windows and buttons
Simple desktop programs with `tkinter`.

- **Lessons:** window, text and button, input fields, layout, events, menus, saving data, messages.
- **Game:** rebuild a given window as exactly as possible.
- **Projects:** a calculator, a to-do list, a small text editor.
- **Good to know:** `tkinter` normally comes with Python on Windows, so nothing has to be installed.
- **Fits after:** the Café (classes and objects).

### 5.3 Your own website
A small web app with Flask, following on from the Telegraph office.

- **Lessons:** what a server does, the first page, addresses, templates, forms, saving data, simple security.
- **Game:** connect addresses with the functions that answer them.
- **Project:** a guest book, or a page that shows your own PyQuest scores.
- **Good to know:** Flask has to be installed. The website runs only on your own computer at first.
- **Fits after:** the Telegraph office and the Warehouse.

### 5.4 Reading other people's code
Understanding and improving a messy program, which is a big part of real programming.

- **Lessons:** finding your way in a strange program, better names, removing repetition, splitting long functions, changing
  code safely with tests, giving friendly feedback.
- **Game:** a messy program must become readable, and all tests must still pass.
- **Project:** improve a small program that grew over many years.

### 5.5 Sharing solutions
People can share their code and how they did it in coding exercises, so that others can look at their approach.

**How it could work**
- After you solve an exercise, the game asks: "Do you want to share your solution?" It is never shared by itself.
- You can add a short text: "How I did it".
- You see the solutions of others **only after you have solved the exercise yourself**.
- Solutions can be marked as "easy to read", "clever" or "short", and sorted by that.

**Important before building it**
- **Safety:** shared code is only shown. The game never runs it, because strange code could damage a computer.
- **Rules:** a button for reporting, and a way for you to remove entries. Otherwise insults or private data could stay online.
- **Own data:** everybody can delete their shared solutions, and deleting the account deletes them too.

---

## 6. Account

### 6.1 Save the whole progress online
**Today:** only high scores move with the account. Lessons, XP and projects stay on one computer.

**How it could work**
- Lessons, XP, finished games, bosses, questions to review, settings and the code of the projects are saved to the account.
- The game still saves on the computer first, and sends everything later. It keeps working without internet.
- **Two computers:** finished lessons and XP are combined, so nothing is lost. If a project was changed on both, the game
  asks which version to keep and stores the other one as a copy.
- Only the owner can read this data. The database rules need a new part for it.
- Deleting the account also deletes the saved progress.

**Good to know:** one entry in the Firebase database can hold at most 1 MiB, so every project gets its own entry.

---

## 7. Playing together

### 7.1 Friends and groups
**How it could work**
- You create a group and get a code. Others join by typing it in.
- Every high score board gets a third view next to "This computer" and "Online": "My group".
- Groups can have their own daily challenge.
- Everybody can leave a group at any time. There is no chat, so nobody has to watch over messages.

### 7.2 Teacher view
**How it could work**
- The person who leads a group sees which lessons are finished and which topics cause problems.
- **Everybody must agree** before their progress is shown, and can take it back later.
- The leader can set a goal for the week, such as "Finish the Library".

**Important before building it:** if schools or children use it, the rules for data protection must be checked first.

### 7.3 Level editor
**How it could work**
- A simple form for your own questions: code, right answer, explanation.
- The game runs the code of the author on the author's own computer and checks that the answer is right.
- First only for yourself, then for your group, later for everybody.
- Shared questions need the same safety as shared solutions (5.5): a report button, somebody who looks at reports, and
  strange code is never run without asking.

---

## 8. Technical

### 8.1 A real installer
**Today:** players need Python and three commands in PowerShell before they can start.

**How it could work**
- One file to double-click, a symbol on the desktop, and a normal way to uninstall it.
- A small Python comes with it, because the game needs one to run the player's code. The game is already prepared for that.
- The saved progress stays when the game is updated or uninstalled.

**Good to know:** Windows warns about programs without a paid signature. The download page should explain that.

### 8.2 Automatic updates
**How it could work**
- The game looks for a newer version at the start and says what is new. You decide when to install it.
- The daily challenge and the high scores should know the version, so that everybody plays the same questions.

### 8.3 Feedback button
**How it could work**
- One key in every task: "Something is wrong or hard to understand".
- You choose a reason and can add a sentence. The game adds the task, the language and the version.
- You see exactly what is sent. The email address and your code are not part of it.
- You read the reports in the Firebase console.

### 8.4 Controller support
**How it could work**
- Walking, menus, and games with few keys work with a controller.
- Games in which you type still need the keyboard, and the game says so before they start.
- It belongs together with keys that can be changed, which also helps left-handed players.

### 8.5 More languages
**Today:** English and German.

**How it could work**
- The menus are easy to add, because all their texts are in one file per language.
- The course is the big part: lessons, questions, hints and explanations. The menus could come first, with the course in English.
- Native speakers should read the translation before it is published.

---

## Suggested order

1. **Make it clear:** tutorials (1.1), explanations (1.2), watching code run (1.4), glossary (1.3), error trainer (1.5)
2. **Let others play:** installer (8.1), feedback button (8.3), updates (8.2). Online features need other players.
3. **Fill it up:** more questions with levels (2.1), deeper lessons (2.2), endless tasks (2.3), smart review (2.6)
4. **Secure the progress:** save everything online (6.1), before people have a lot to lose
5. **Bring people back:** daily challenge (3.1), survival (3.2), boss rush (3.5), placement test (2.5), skill overview (2.7),
   livelier reactions (4.2)
6. **More to discover:** new mini-games and variety (3.4, 2.4), code golf (3.3), growing map (4.1), story (4.4), side quests
   (4.5), characters (4.3), ghost race (3.6), certificate (2.8)
7. **New modules:** data structures (5.1), reading code (5.4), windows (5.2), website (5.3)
8. **Playing together:** friends and groups (7.1), sharing solutions (5.5), level editor (7.3), teacher view (7.2)
9. **Reach more people:** controller (8.4), more languages (8.5)

## Still to decide

1. Where do the new modules go: into the town, the Harbour, or onto a third map?
2. Should the daily challenge be the same for everybody, or have a beginner and an expert version? *(built with two versions)*
3. Who looks after shared solutions and shared questions when somebody reports one?
4. Do skipped buildings from the placement test count for a finished map? *(built: no)*
5. Should high scores from calm mode be on the same board as the fast ones? *(built: yes)*
6. Is PyQuest only for friends, or should schools and children use it too? That decides how much data protection it needs.
7. Where can people download the game: GitHub, itch.io or somewhere else?
