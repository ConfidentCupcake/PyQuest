"""Keeps the player's own highlighter running: one JSON line of code in, one JSON line of colours out."""

import contextlib
import io
import json
import sys

sys.path.insert(0, sys.argv[1])

MARK = "@@PQ"


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        from highlighter import highlight
    for line in sys.stdin:
        job = json.loads(line)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                spans = [[int(a), int(b), int(c), str(kind)] for a, b, c, kind in highlight(job["code"])]
        except Exception:
            spans = None
        print(f"{MARK}{json.dumps({'id': job['id'], 'spans': spans})}", flush=True)


main()
