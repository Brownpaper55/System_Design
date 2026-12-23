import os, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer
import psycopg

def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)

def send_email(to):
    time.sleep(5)
    print("sent to", to)

def worker():
    with connect() as db:
        # Recover jobs interrupted by a crash (safe only with ONE worker)
        #db.execute("UPDATE jobs SET status='pending' WHERE status='running'")
        while True:
            #look for work
            job = db.execute(
                "SELECT id, recipient FROM jobs "
                "WHERE status='pending' ORDER BY id LIMIT 1").fetchone()
            if not job:
                time.sleep(1)
                continue
            job_id, to = job
            time.sleep(1) #deliberate gap to expose the race
            #claim it
            db.execute("UPDATE jobs SET status='running' WHERE id=%s", (job_id,))
            print("sending job", job_id)
            time.sleep(5) #pretend to send the email
            db.execute("UPDATE jobs SET status='done' WHERE id=%s", (job_id,))
            print("finished job", job_id)

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        with connect() as db:
            job_id = db.execute(
                "INSERT INTO jobs (recipient) VALUES (%s) RETURNING id",
                ("ama@example.com",)).fetchone()[0]
        self.send_response(202)
        self.end_headers()
        self.wfile.write(f"queued job {job_id}\n".encode())

with connect() as db:
    db.execute("""CREATE TABLE IF NOT EXISTS jobs (
        id SERIAL PRIMARY KEY,
        recipient TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending')""")

threading.Thread(target=worker, daemon=True).start()
HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()