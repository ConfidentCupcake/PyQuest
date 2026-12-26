"""Finding the Python that runs the player's code, and the files that support it."""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def find_python(override: str = "") -> str:
    """The path from the settings, then this Python, then the one that ships with the finished game."""
    if override and Path(override).exists():
        return override
    if not getattr(sys, "frozen", False):
        return sys.executable
    return str(Path(sys.executable).parent / "python" / "python.exe")


def command(python: str, script, *args) -> list[str]:
    """-u: output appears at once. -X utf8: umlauts work. -E and -s: no outside settings interfere.

    Not -I: that would also hide the program's own folder, so "import drinks" would fail.
    """
    return [python, "-u", "-X", "utf8", "-E", "-s", str(script), *map(str, args)]


def has_package(python: str, name: str) -> bool:
    """True when the player's Python can import a package such as pandas."""
    code = f"import importlib.util as u, sys; sys.exit(u.find_spec({name!r}) is None)"
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return subprocess.run([python, "-c", code], creationflags=flags).returncode == 0


def hides_module(names) -> str | None:
    """A file named like a module of the standard library hides it. Returns the first such file."""
    return next((n for n in names if n.endswith(".py") and n[:-3] in sys.stdlib_module_names), None)
