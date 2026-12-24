import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import psycopg

def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):  # save the job, then reply at once
        with connect() as db:
            job_id = db.execute(
                "INSERT INTO jobs (recipient) VALUES (%s) RETURNING id",
                ("ama@example.com",)).fetchone()[0]
        self.send_response(202)
        self.end_headers()
        self.wfile.write(f"queued job {job_id}\n".encode())

with connect() as db:  # create the table on first run
    db.execute("""CREATE TABLE IF NOT EXISTS jobs (
        id SERIAL PRIMARY KEY,
        recipient TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        locked_until timestamptz,
        attempts int NOT NULL DEFAULT 0)""")

HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()