"""A small ferry API on your own computer. Addresses:

/departures   a good answer
/slow         a good answer, but only after three seconds
/error        status 500
/broken       this is not JSON
/incomplete   JSON, but with missing keys
/shaky        status 503 two times, then a good answer
Everything else: status 404
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DEPARTURES = [
    {"time": "10:40", "to": "Seal Rock", "gate": 1, "delay": 15},
    {"time": "08:15", "to": "Gull Island", "gate": 2, "delay": 0},
    {"time": "09:05", "to": "Lighthouse Point", "gate": 1, "delay": 5},
]


class Office(BaseHTTPRequestHandler):
    calls = 0

    def do_GET(self):
        status, body = 200, json.dumps(DEPARTURES)
        if self.path == "/slow":
            time.sleep(3)
        elif self.path == "/error":
            status, body = 500, "The server stumbled."
        elif self.path == "/broken":
            body = "<html>Under construction</html>"
        elif self.path == "/incomplete":
            body = '[{"time": "08:15"}]'
        elif self.path == "/shaky":
            Office.calls += 1
            if Office.calls % 3:
                status, body = 503, "Please try again."
        elif self.path != "/departures":
            status, body = 404, "Not found."
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body.encode())
        except OSError:
            pass            # the caller did not want to wait any longer

    def log_message(self, *args):
        pass


def start(port=0):
    """Start the server in a thread and return its address, such as http://127.0.0.1:54321"""
    server = ThreadingHTTPServer(("127.0.0.1", port), Office)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}"
