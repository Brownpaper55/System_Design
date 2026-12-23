import os, time
import psycopg

with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
    while True:
                job = db.execute("""
            UPDATE jobs SET status='running'
            WHERE id = (
                SELECT id FROM jobs
                WHERE status='pending'
                ORDER BY id
                FOR UPDATE SKIP LOCKED
                LIMIT 1)
            RETURNING id, recipient""").fetchone()
                if not job:
                    time.sleep(1)
                    continue
                job_id, to = job
                print("sending job", job_id)
                time.sleep(5)  # pretend to send the email
                db.execute("UPDATE jobs SET status='done' WHERE id=%s", (job_id,))
                print("finished job", job_id)