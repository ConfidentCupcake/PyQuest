"""One running program, read by background threads so that the game never waits for it."""

import codecs
import os
import queue
import signal
import subprocess
import threading
import time

from pyquest import settings


class Process:
    """Starts a program. poll() returns what it printed since the last call."""

    def __init__(self, args: list[str], cwd, limit: float | None = None, text: str | None = None):
        options = (
            {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {"start_new_session": True}
        )
        self.process = subprocess.Popen(
            args, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **options
        )
        self.queue, self.started, self.limit = queue.Queue(), time.monotonic(), limit
        self.printed, self.timed_out, self.flooded = 0, False, False
        self.threads = [
            threading.Thread(target=self.read, args=(pipe, kind), daemon=True)
            for pipe, kind in ((self.process.stdout, "out"), (self.process.stderr, "err"))
        ]
        for thread in self.threads:
            thread.start()
        if text is not None:
            self.send(text)
            self.close_input()

    def read(self, pipe, kind: str) -> None:
        """Runs in a thread: pass on every piece of output at once, also a prompt without a line end."""
        decoder = codecs.getincrementaldecoder("utf-8")("replace")
        while piece := os.read(pipe.fileno(), 4096):
            text = decoder.decode(piece).replace("\r\n", "\n")
            self.printed += len(text)
            if self.printed > settings.OUTPUT_LIMIT:
                if not self.flooded:
                    self.flooded = True
                    self.kill()
                break
            self.queue.put((kind, text))
        pipe.close()

    def poll(self) -> list[tuple[str, str]]:
        if self.limit and self.running and time.monotonic() - self.started > self.limit:
            self.timed_out = True
            self.kill()
        pieces = []
        while True:
            try:
                pieces.append(self.queue.get_nowait())
            except queue.Empty:
                return pieces

    @property
    def running(self) -> bool:
        """True until the program ended and all of its output has arrived."""
        return self.process.poll() is None or any(thread.is_alive() for thread in self.threads)

    @property
    def code(self) -> int | None:
        return self.process.poll()

    def send(self, text: str) -> None:
        try:
            self.process.stdin.write(text.encode("utf-8"))
            self.process.stdin.flush()
        except (OSError, ValueError):
            pass  # the program has already ended

    def close_input(self) -> None:
        try:
            self.process.stdin.close()
        except OSError:
            pass

    def kill(self) -> None:
        """End the program and everything that it started."""
        if self.process.poll() is not None:
            return
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(self.process.pid)],
                creationflags=subprocess.CREATE_NO_WINDOW,
                capture_output=True,
            )
        else:
            os.killpg(self.process.pid, signal.SIGKILL)
        self.process.wait(5)

    def stop(self) -> None:
        self.kill()
        self.close_input()
