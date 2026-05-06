# bridge/dashboard.py
# Serves the web dashboard on the laptop
# Open http://localhost:8080 in your browser

from http.server import HTTPServer, BaseHTTPRequestHandler
import esp32_client as esp32
import os
import threading

HTML_FILE = os.path.join(os.path.dirname(__file__), "index.html")
PORT      = 8080

class Handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        pass   # silence default request logs

    def do_GET(self):
        if self.path == "/":
            self._serve_html()
        elif self.path == "/api/status":
            self._serve_status()
        elif self.path.startswith("/api/command"):
            self._handle_command()
        else:
            self.send_response(404)
            self.end_headers()

    def _serve_html(self):
        try:
            with open(HTML_FILE, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            print(f"[DASHBOARD ERROR] {e}")
            self.send_response(500)
            self.end_headers()

    def _serve_status(self):
        import json
        s = esp32.get_status()
        if not s:
            self.send_response(503)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(s).encode())

    def _handle_command(self):
        from urllib.parse import urlparse, parse_qs
        params = parse_qs(urlparse(self.path).query)
        cmd    = params.get("cmd", [None])[0]

        if   cmd == "open":      esp32.open_gate()
        elif cmd == "close":     esp32.close_gate()
        elif cmd == "light_on":  esp32.light_on()
        elif cmd == "light_off": esp32.light_off()
        elif cmd == "light_auto":esp32.light_auto()

        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"OK")


def start_dashboard():
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    print(f"Dashboard running at http://localhost:{PORT}")