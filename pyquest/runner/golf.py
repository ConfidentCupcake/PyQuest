"""Code Golf: runs the player's program once for every example and reports what it prints.

Input (JSON): {"code": ..., "inputs": [text, ...]}. This runs in the player's Python.
"""

import contextlib
import io
import json
import sys

MARK = "@@PQ"


def main():
    job = json.loads(sys.stdin.read())
    code = compile(job["code"], "your code", "exec")
    for number, text in enumerate(job["inputs"]):
        sys.stdin, out = io.StringIO(text), io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(code, {"__name__": "__main__"})
        print(f"\n{MARK}{json.dumps({'number': number, 'output': out.getvalue()})}", flush=True)


main()
