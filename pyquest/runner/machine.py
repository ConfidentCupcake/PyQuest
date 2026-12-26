"""Runs the player's lines once per item of a Code Machine and reports each decision as JSON.

Input (JSON): {"code": ..., "items": [{...}, ...], "result": "name"}. This runs in the player's Python.
"""

import contextlib
import io
import json
import sys

MARK = "@@PQ"


def main():
    job = json.loads(sys.stdin.read())
    code = compile(job["code"], "your code", "exec")
    for number, item in enumerate(job["items"]):
        space, out = dict(item), io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(code, space)
        value = space.get(job["result"]) if job.get("result") else out.getvalue().split()
        print(f"\n{MARK}{json.dumps({'item': number, 'value': value}, default=str)}", flush=True)


main()
