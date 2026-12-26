import re
import tempfile
import tomllib
from pathlib import Path

from pq import FOLDER, Fail, eq, get, ok, run

TEXT = "Ship ahoy! The ship, the harbour -\nthe SHIP. Über Bord, über Bord?\n"


def output(*args):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "text.txt"
        path.write_text(TEXT, encoding="utf-8")
        result = run(file="wordcount.py", args=[str(path), *args])
    return [
        (int(m[1]), m[2]) for m in (re.fullmatch(r"\s*(\d+)\s+(\S+)", line) for line in result.lines) if m
    ]


def test_count():
    "count_words() | count_words()"
    counts = get("wordcount", "count_words")(TEXT)
    eq(
        dict(counts),
        {"ship": 3, "the": 3, "bord": 2, "über": 2, "ahoy": 1, "harbour": 1},
        "count_words(text)",
    )


def test_output():
    "Most frequent first, then alphabetical | Häufigste zuerst, dann alphabetisch"
    eq(
        output(),
        [(3, "ship"), (3, "the"), (2, "bord"), (2, "über"), (1, "ahoy"), (1, "harbour")],
        "wordcount text.txt",
    )


def test_top():
    "The option --top | Die Option --top"
    eq(output("--top", "2"), [(3, "ship"), (3, "the")], "wordcount text.txt --top 2")


def test_help():
    "--help explains the options | --help erklärt die Optionen"
    out = run(file="wordcount.py", args=["--help"]).out
    ok(
        "--top" in out and "usage" in out.lower(),
        "The help page must describe --top.",
        "Die Hilfeseite muss --top beschreiben.",
    )


def test_missing():
    "Missing file: message and exit code 1 | Fehlende Datei: Meldung und Exit-Code 1"
    result = run(file="wordcount.py", args=["no_such_file.txt"], ok_code=False)
    eq(result.code, 1, "exit code")
    ok(
        "Traceback" not in result.err,
        "Show a clear message, not a traceback.",
        "Zeig eine klare Meldung, keinen Traceback.",
    )
    ok(
        "no_such_file.txt" in result.err,
        "The message on stderr should name the file.",
        "Die Meldung auf stderr soll die Datei nennen.",
    )


def test_pyproject():
    "pyproject.toml is complete | pyproject.toml ist vollständig"
    try:
        project = tomllib.loads((FOLDER / "pyproject.toml").read_text(encoding="utf-8")).get("project", {})
    except tomllib.TOMLDecodeError as error:
        raise Fail(
            f"pyproject.toml is not valid TOML: {error}", f"pyproject.toml ist kein gültiges TOML: {error}"
        ) from None
    eq(project.get("name"), "wordcount", "name")
    ok(
        project.get("version") and project.get("requires-python"),
        "version or requires-python is missing.",
        "version oder requires-python fehlt.",
    )
    eq(project.get("scripts", {}).get("wordcount"), "wordcount:main", "[project.scripts] wordcount")


def stretch_length():
    "The option --min-length | Die Option --min-length"
    eq(output("--min-length", "5"), [(1, "harbour")], "wordcount text.txt --min-length 5")
