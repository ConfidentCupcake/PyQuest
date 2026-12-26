# Code runner
import subprocess
import sys


def run_code(path, limit, on_line):
    """Start a program and pass on every line of its output."""
    done = subprocess.run([sys.executable, path], capture_output=True, text=True)
    for line in done.stdout.splitlines():
        on_line(line)
    return done.returncode


if __name__ == "__main__":
    print("exit code:", run_code("demo.py", 5, print))
