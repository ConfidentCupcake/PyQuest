import tempfile
import threading
import time
from pathlib import Path

from pq import Fail, eq, get, ok


# These programs would run for ever, but they give up by themselves, so that nothing is left over
# on the computer when the player's version cannot stop them yet.
ENDLESS = "import time\nend = time.time() + 6\nwhile time.time() < end:\n    "


def start(code, limit=5, patience=12):
    """Run the player's run_code on a small program: (result, [(seconds, line)], seconds)."""
    run_code, lines, box = get("runner", "run_code"), [], {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        path = Path(folder) / "program.py"
        path.write_text(code.replace("FOLDER", repr(folder)), encoding="utf-8")
        begin = time.perf_counter()

        def work():
            try:
                box["result"] = run_code(
                    str(path), limit, lambda text: lines.append((time.perf_counter() - begin, text))
                )
            except Exception as error:
                box["error"] = error

        thread = threading.Thread(target=work, daemon=True)
        thread.start()
        thread.join(patience)
        if thread.is_alive():
            raise Fail(
                "The program was not stopped after the time limit.",
                "Das Programm wurde nach dem Zeitlimit nicht gestoppt.",
            )
        if "error" in box:
            raise box["error"]
        return box["result"], lines, time.perf_counter() - begin


def test_output():
    "Lines and exit code | Zeilen und Exit-Code"
    code, lines, _ = start("print('one')\nprint('two')")
    eq((code, [t for _, t in lines]), (0, ["one", "two"]), "code, lines")


def test_error():
    "Error messages arrive too | Auch Fehlermeldungen kommen an"
    code, lines, _ = start("print('one')\n1 / 0")
    eq(code, 1, "exit code")
    ok(
        any("ZeroDivisionError" in t for _, t in lines),
        "The error message is missing.",
        "Die Fehlermeldung fehlt.",
    )


def test_live():
    "The first line arrives at once | Die erste Zeile kommt sofort an"
    _, lines, seconds = start("import time\nprint('one')\ntime.sleep(1)\nprint('two')")
    ok(
        len(lines) == 2 and lines[1][0] - lines[0][0] > 0.5,
        "All lines arrived only at the end. Pass each one on while the program is still running.",
        "Alle Zeilen kamen erst am Ende an. Gib jede weiter, während das Programm noch läuft.",
    )


def test_limit():
    "An endless program is stopped | Ein endloses Programm wird gestoppt"
    code, lines, seconds = start("print('on my way')\n" + ENDLESS + "pass", limit=1)
    eq(code, None, "result after the time limit / Ergebnis nach dem Zeitlimit")
    ok(seconds < 4, f"Stopping took {seconds:.1f} seconds.", f"Das Stoppen dauerte {seconds:.1f} Sekunden.")
    eq([t for _, t in lines], ["on my way"], "lines before the stop / Zeilen vor dem Stopp")


def stretch_flood():
    "A program that floods the output is stopped | Ein Programm, das alles vollschreibt, wird gestoppt"
    code, lines, _ = start(ENDLESS + "print('x')", limit=1)
    eq(code, None, "result / Ergebnis")
    ok(len(lines) > 10, "The lines are missing.", "Die Zeilen fehlen.")
