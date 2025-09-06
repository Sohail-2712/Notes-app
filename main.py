import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer

# Database setup
conn = sqlite3.connect("notes.db")
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    content TEXT
)""")
conn.commit()

class NotesHandler(BaseHTTPRequestHandler):
    def _set_headers(self, status=200):
        self.send_response(status)
        self.send_header("Content-type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")  # allow frontend
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers()

    def do_GET(self):
        if self.path == "/notes":
            cursor.execute("SELECT * FROM notes")
            rows = cursor.fetchall()
            notes = [{"id": r[0], "title": r[1], "content": r[2]} for r in rows]
            self._set_headers()
            self.wfile.write(json.dumps(notes).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not found"}).encode())

    def do_POST(self):
        if self.path == "/notes":
            content_length = int(self.headers["Content-Length"])
            body = self.rfile.read(content_length)
            data = json.loads(body)

            cursor.execute("INSERT INTO notes (title, content) VALUES (?, ?)", (data["title"], data["content"]))
            conn.commit()

            self._set_headers(201)
            self.wfile.write(json.dumps({"message": "Note saved!"}).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not found"}).encode())

def run(server_class=HTTPServer, handler_class=NotesHandler, port=8000):
    server_address = ("0.0.0.0", port)  # accessible from other devices
    httpd = server_class(server_address, handler_class)
    print(f"Server running on port {port}...")
    httpd.serve_forever()

if __name__ == "__main__":
    run()