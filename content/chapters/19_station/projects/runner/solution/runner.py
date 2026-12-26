import subprocess
import sys
import threading


def run_code(path, limit, on_line):
    """Start a program and pass on every line of its output. None means: stopped after the time limit."""
    process = subprocess.Popen([sys.executable, "-u", str(path)], stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True)

    def read():
        for line in process.stdout:
            on_line(line.rstrip("\n"))

    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    try:
        code = process.wait(timeout=limit)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
        code = None
    reader.join()
    process.stdout.close()
    return code


if __name__ == "__main__":
    print("exit code:", run_code("demo.py", 5, print))
