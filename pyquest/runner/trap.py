"""Test Trap: runs the player's tests against the right function and against every broken copy.

Input (JSON): {"tests": ..., "module": ..., "versions": [code, ...]}. Runs in the player's Python.
"""

import contextlib
import io
import json
import sys
import types

MARK = "@@PQ"


def try_version(tests, module, code):
    """The number of tests and the first failure, or None when all of them pass."""
    fake = types.ModuleType(module)
    exec(code, fake.__dict__)
    sys.modules[module] = fake
    space = {"__name__": "player_tests"}
    exec(tests, space)
    functions = [f for name, f in space.items() if name.startswith("test") and callable(f)]
    for function in functions:
        try:
            function()
        except Exception as error:
            return len(functions), f"{function.__name__}: {type(error).__name__} {error}".strip()
    return len(functions), None


def main():
    job = json.loads(sys.stdin.read())
    tests = compile(job["tests"], "your tests", "exec")
    for number, code in enumerate(job["versions"]):
        with contextlib.redirect_stdout(io.StringIO()):
            count, failure = try_version(tests, job["module"], code)
        print(f"\n{MARK}{json.dumps({'version': number, 'tests': count, 'failure': failure})}", flush=True)


main()
