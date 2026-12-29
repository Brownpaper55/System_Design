import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
import psycopg

URL = os.environ["DATABASE_URL"]

class Handler(BaseHTTPRequestHandler):
    def reply(self, code, data):
        self.send_response(code)
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_POST(self):
        try:  # read the request
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            email, amount = body["email"], body["amount"]
        except (ValueError, KeyError, TypeError):
            return self.reply(400, {"error": "send email and amount as JSON"})

        with psycopg.connect(URL) as db:  # both rows are saved, or neither
            pid = db.execute(
                "INSERT INTO payments (email, amount) VALUES (%s, %s) RETURNING id",
                (email, amount)).fetchone()[0]
            db.execute("INSERT INTO outbox (payment_id) VALUES (%s)", (pid,))

        self.reply(202, {"payment_id": pid})

HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()