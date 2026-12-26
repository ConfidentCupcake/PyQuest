# Online high scores: set up your Firebase project

Until `config.json` in this folder is filled in, PyQuest runs without accounts, only on this computer.
Afterwards everybody makes an account when the game starts, and the high scores belong to that account.

You need a Google account. The free plan (Spark) is enough and needs no bank card.

1. **Project.** Open the [Firebase console](https://console.firebase.google.com/), choose *Create a project*
   and give it a name. Google Analytics is not needed.
2. **Accounts.** Open *Authentication*, press *Get started*, choose *Email/Password* under *Sign-in method*
   and switch on the first of the two switches.
3. **Database.** Open *Firestore Database* and press *Create database*. Choose the Standard edition, a
   location near your players (`europe-west3` is Frankfurt; it can never be changed) and *production mode*.
4. **Rules.** In the database, open the tab *Rules*, replace everything with the text of `firestore.rules`
   from this folder and press *Publish*. The rules keep the data safe, so do not skip this step.
   When `firestore.rules` changes with a new version of the game, do this step again. The boards of the daily
   challenge and code golf need the rules from 25 December 2026 or later.
5. **Settings.** Open the *Project settings* (the cog), go down to *Your apps* and add a web app (`</>`), without
   Hosting. Copy `apiKey` and `projectId` from the text it shows into `config.json`:

   ```json
   {
     "apiKey": "AIza...",
     "projectId": "your-project"
   }
   ```

6. **Check.** This makes two test accounts, tries what is allowed and what is forbidden, and deletes them:

   ```powershell
   .\.venv\Scripts\python.exe -m tools.check_online
   ```

Everybody who gets the game with this `config.json` plays on the same boards. The two values only say which
project is meant. They are not a password, and they may be published with the game.

## What is stored

| Place | Content | Who can read it |
|---|---|---|
| Authentication | email, and the password in a form that nobody can read | only you, in the console |
| `names/` | which player name belongs to which account | everybody with an account |
| `players/` | the best rounds of an account | only its owner |
| `boards/` | player name, points, details and day | everybody with an account |

On the computer itself, `account.json` next to the save file holds the email and a key that keeps the player
signed in. The password is never stored there. In the game, *Player* -> *Account* deletes an account with
everything that is online.

Lessons, projects and settings stay on the computer. Only the scores move with the account.

The game runs on the computer of the player, so somebody who knows Python can send a made-up score. The
rules only stop impossible values and changes to other accounts. You can delete a line in the console under
`boards/`.
If you give the game to many people, tell them who runs it and what is stored.
