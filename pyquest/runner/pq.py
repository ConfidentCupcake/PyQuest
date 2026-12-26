"""Runs a project's tests in the player's Python. Tests import their helpers from it: from pq import ...

Start: python pq.py <project folder> <tests.py>. Every result is one line: a mark, then JSON.
This file runs in the player's Python, so it must not import anything from the game.
"""

import contextlib
import importlib
import io
import json
import math
import re
import subprocess
import sys
import traceback
from pathlib import Path

MARK = "@@PQ"


class Fail(Exception):
    """A test that did not pass, with the reason in both languages."""

    def __init__(self, en, de=None):
        super().__init__(en)
        self.en, self.de = en, de or en


class Result:
    """What a program printed."""

    def __init__(self, out, err, code):
        self.out, self.err, self.code = out, err, code

    @property
    def lines(self):
        return [line.rstrip() for line in self.out.splitlines() if line.strip()]

    @property
    def numbers(self):
        return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", self.out)]


def short(value):
    text = repr(value)
    return text if len(text) < 160 else text[:157] + "..."


def eq(got, want, label):
    if got != want or (isinstance(want, bool) != isinstance(got, bool)):
        raise Fail(
            f"{label}: expected {short(want)}, got {short(got)}",
            f"{label}: erwartet {short(want)}, bekommen {short(got)}",
        )


def near(got, want, label, places=2):
    if not isinstance(got, (int, float)) or not math.isclose(got, want, abs_tol=0.5 * 10**-places + 1e-9):
        raise Fail(
            f"{label}: expected about {want}, got {short(got)}",
            f"{label}: erwartet ungefähr {want}, bekommen {short(got)}",
        )


def ok(condition, en, de):
    if not condition:
        raise Fail(en, de)


def raises(error, function, *args):
    name = getattr(error, "__name__", str(error))
    try:
        value = function(*args)
    except error:
        return
    except Exception as other:
        raise Fail(
            f"expected {name}, but {type(other).__name__} was raised",
            f"erwartet war {name}, es kam aber {type(other).__name__}",
        ) from None
    raise Fail(
        f"expected {name}, but the call returned {short(value)}",
        f"erwartet war {name}, der Aufruf ergab aber {short(value)}",
    )


def last_line(text):
    lines = [line for line in text.splitlines() if line.strip()]
    return lines[-1] if lines else ""


def run(inputs=(), file="main.py", args=(), timeout=5, ok_code=True):
    """Run a file of the project as its own program and return what it printed."""
    try:
        done = subprocess.run(
            [sys.executable, "-X", "utf8", "-E", "-s", file, *args],
            cwd=FOLDER,
            input="".join(f"{line}\n" for line in inputs),
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        raise Fail(
            f"The program did not end within {timeout} seconds. Is there an endless loop?",
            f"Das Programm war nach {timeout} Sekunden nicht fertig. Eine Endlosschleife?",
        ) from None
    if ok_code and done.returncode:
        if "EOFError" in done.stderr:
            raise Fail(
                "The program asked for more input than expected.",
                "Das Programm wollte mehr Eingaben als erwartet.",
            )
        raise Fail(
            f"The program crashed: {last_line(done.stderr)}",
            f"Das Programm ist abgestürzt: {last_line(done.stderr)}",
        )
    return Result(done.stdout, done.stderr, done.returncode)


def load(name):
    """Import a file of the project, always fresh, with its prints hidden."""
    for old in [m for m in sys.modules if m in PROJECT_MODULES]:
        del sys.modules[old]
    importlib.invalidate_caches()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return importlib.import_module(name)
    except EOFError:
        raise Fail(
            f'{name}.py calls input() while it is imported. Put that part under if __name__ == "__main__":',
            f"{name}.py ruft beim Importieren input() auf. Setze diesen Teil unter "
            'if __name__ == "__main__":',
        ) from None
    except Exception as error:
        text = f"{type(error).__name__}: {error}"
        raise Fail(
            f"{name}.py could not be loaded. {text}", f"{name}.py ließ sich nicht laden. {text}"
        ) from None


def need(module, name):
    """A function or class of a module, or a clear message that it is missing."""
    if not hasattr(module, name):
        raise Fail(f"{module.__name__}.py has no {name} yet.", f"In {module.__name__}.py fehlt noch {name}.")
    return getattr(module, name)


def get(file, *names):
    """Load a module and fetch names from it. One name gives the object itself."""
    module = load(file)
    found = [need(module, name) for name in names]
    return found[0] if len(found) == 1 else found


def source(file="main.py"):
    return (FOLDER / file).read_text(encoding="utf-8")


def printed(function, *args):
    """What a function call prints."""
    with contextlib.redirect_stdout(io.StringIO()) as out:
        function(*args)
    return out.getvalue()


def send(**data):
    sys.__stdout__.write(f"\n{MARK}{json.dumps(data)}\n")
    sys.__stdout__.flush()


def run_tests(functions):
    """Call every test and report it. Names that start with stretch are extra goals."""
    for name, function in functions:
        en, _, de = (function.__doc__ or name).partition("|")
        result = {
            "name": {"en": en.strip(), "de": de.strip() or en.strip()},
            "ok": True,
            "stretch": name.startswith("stretch"),
            "message": {"en": "", "de": ""},
        }
        send(start=result["name"], stretch=result["stretch"])
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                function()
        except Fail as fail:
            result.update(ok=False, message={"en": fail.en, "de": fail.de})
        except RecursionError:
            result.update(
                ok=False,
                message={
                    "en": "RecursionError: the function calls itself forever. Check the base case.",
                    "de": "RecursionError: Die Funktion ruft sich endlos selbst auf. Prüfe den Basisfall.",
                },
            )
        except BaseException as error:
            place = [
                f for f in traceback.extract_tb(error.__traceback__) if Path(f.filename).parent == FOLDER
            ]
            where = f" ({Path(place[-1].filename).name}, line {place[-1].lineno})" if place else ""
            text = f"{type(error).__name__}: {error}{where}"
            result.update(ok=False, message={"en": text, "de": text.replace(", line ", ", Zeile ")})
        send(result=result)


def main():
    path = Path(sys.argv[2])
    space = {"__name__": "tests", "__file__": str(path)}
    exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), space)
    run_tests([(name, f) for name, f in space.items() if name.startswith(("test_", "stretch_"))])
    send(finished=True)


if __name__ == "__main__":
    FOLDER = Path(sys.argv[1]).resolve()
    PROJECT_MODULES = {p.stem for p in FOLDER.glob("*.py")}
    sys.path[0] = str(FOLDER)
    sys.dont_write_bytecode = True
    sys.modules["pq"] = sys.modules["__main__"]
    main()
