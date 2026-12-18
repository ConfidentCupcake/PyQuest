# PyQuest

A pixel-art game that teaches Python, from the first variable to your own lexer and parser.
Built with [pygame-ce](https://pyga.me/).

## Set up

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m tools.check_setup
```
## Play

```powershell
.\.venv\Scripts\python.exe main.py
```

## Check the code

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```