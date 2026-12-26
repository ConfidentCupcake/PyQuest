"""Listens on this computer and passes every request to answer() in main.py. It is finished."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from main import answer


class Handler(BaseHTTPRequestHandler):
    def reply(self, body=""):
        status, text = answer(self.command, self.path, body)
        self.send_response(status)
        if status == 303:  # after a form: "look over there"
            self.send_header("Location", text)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        if status != 303:
            self.wfile.write(text.encode("utf-8"))

    def do_GET(self):
        self.reply()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        self.reply(self.rfile.read(length).decode("utf-8"))


if __name__ == "__main__":
    print("Open http://127.0.0.1:5000 in your browser. Esc ends the server.", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 5000), Handler).serve_forever()
