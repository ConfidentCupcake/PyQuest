"""Runs a program line by line and notes what it does. This runs in the player's Python.

Input (JSON): {"code": ..., "inputs": [...], "name": "main.py"}. One JSON answer:
{"steps": [...], "error": text or "", "cut": True when there were too many steps}

Every step is a moment before a line runs:
    line     the line that comes next, or 0 at the end
    frames   the functions that are running, the main program first: [name, {variable: value}]
    out      how many characters have been printed so far
    back     [function, value] when a function has just returned something
"""

import contextlib
import functools
import io
import json
import os
import re
import sys
import types

MARK = "@@PQ"
MOST = 600  # steps
LONG = 90  # characters of one value
HIDDEN = (
    *(types.ModuleType, types.FunctionType, types.BuiltinFunctionType, types.MethodDescriptorType, type),
    *(property, classmethod, staticmethod, type(functools.cache(len))),
)


def show(value, deep: int = 0) -> str:
    """repr(), but objects without one of their own show what is inside."""
    try:
        text = re.sub(r" at 0x[0-9A-Fa-f]+|[\w.]+<locals>\.", "", repr(value))
        if type(value) is list and len(value) <= 20 and deep < 3:
            text = f"[{', '.join(show(v, deep + 1) for v in value)}]"
        if type(value).__repr__ is object.__repr__ and type(value).__module__ == "__main__" and deep < 3:
            inside = ", ".join(f"{k}={show(v, deep + 1)}" for k, v in vars(value).items())
            text = f"{type(value).__name__}({inside})"
    except Exception as error:
        text = f"<{type(error).__name__}>"
    return text if len(text) <= LONG else text[: LONG - 3] + "..."


class Recorder:
    def __init__(self, name: str):
        self.name, self.steps, self.out, self.back, self.sizes = name, [], io.StringIO(), None, {}

    def variables(self, frame) -> dict:
        # In the main program, f_locals shows only the inside of a comprehension while it runs.
        main = frame.f_code.co_name == "<module>"
        found = {}
        for name, value in (frame.f_globals if main else frame.f_locals).items():
            if not name.startswith("__") and not name.startswith(".") and not isinstance(value, HIDDEN):
                found[name] = show(value)
        return found

    def label(self, frame) -> str:
        """count(n=2): the function with the arguments it was called with."""
        if frame.f_code.co_name == "<module>":
            return ""
        return self.sizes.get(id(frame), frame.f_code.co_name)

    def note(self, frame, line: int) -> None:
        frames, here = [], frame
        while here:
            if here.f_code.co_filename == self.name:
                frames.insert(0, [self.label(here), self.variables(here)])
            here = here.f_back
        step = {"line": line, "frames": frames, "out": self.out.tell()}
        if self.back:
            step["back"], self.back = self.back, None
        self.steps.append(step)
        if len(self.steps) >= MOST:
            self.finish("", True)

    def trace(self, frame, event, arg):
        code = frame.f_code
        if code.co_filename != self.name or code.co_name == "__annotate__":  # Python's own helper
            return None
        if event == "call" and code.co_name != "<module>":
            count = code.co_argcount + code.co_kwonlyargcount
            given = ", ".join(f"{n}={show(frame.f_locals.get(n))[:24]}" for n in code.co_varnames[:count])
            self.sizes[id(frame)] = f"{code.co_name}({given})"
        elif event == "line":
            self.note(frame, frame.f_lineno)
        elif event == "return" and code.co_name != "<module>" and code.co_flags & 0x2:  # not a class body
            if self.back:  # two returns in a row: the caller first goes on with its own line
                self.note(frame, frame.f_lineno)
            self.back = [code.co_name, show(arg)]
        return self.trace

    def finish(self, error: str, cut: bool = False) -> None:
        """Report everything and end the program at once, whatever it is doing."""
        sys.settrace(None)
        answer = {"steps": self.steps, "error": error, "cut": cut, "out": self.out.getvalue()[:20000]}
        sys.__stdout__.write(f"\n{MARK}{json.dumps(answer)}\n")
        sys.__stdout__.flush()
        os._exit(0)


class Typed(io.StringIO):
    """input() reads from here. The console shows what was typed, so it is added to the output."""

    def __init__(self, lines, out):
        super().__init__("".join(f"{line}\n" for line in lines))
        self.out = out

    def readline(self, *args):
        line = super().readline(*args)
        self.out.write(line)
        return line


def main():
    job = json.loads(sys.stdin.read())
    recorder = Recorder(job["name"])
    sys.stdin = Typed(job["inputs"], recorder.out)
    sys.path[0] = os.getcwd()
    space, error = {"__name__": "__main__", "__file__": job["name"]}, ""
    with contextlib.redirect_stdout(recorder.out), contextlib.redirect_stderr(recorder.out):
        try:
            code = compile(job["code"], job["name"], "exec")
            sys.settrace(recorder.trace)
            exec(code, space)
        except SystemExit:
            pass
        except BaseException as problem:
            error = f"{type(problem).__name__}: {problem}"
            if isinstance(problem, SyntaxError):
                error = f"{type(problem).__name__}: {problem.msg} (line {problem.lineno})"
        finally:
            sys.settrace(None)
    values = {k: show(v) for k, v in space.items() if not k.startswith("__") and not isinstance(v, HIDDEN)}
    last = {"line": 0, "frames": [["", values]], "out": recorder.out.tell()}
    if recorder.back:
        last["back"] = recorder.back
    recorder.steps.append(last)
    recorder.finish(error)


main()
