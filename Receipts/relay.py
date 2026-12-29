import json, os, time
import boto3
import psycopg

sqs = boto3.client("sqs", region_name="eu-north-1")
QUEUE_URL = os.environ["QUEUE_URL"]

with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
    while True:
        row = db.execute(
            "SELECT id, payment_id FROM outbox WHERE NOT delivered ORDER BY id LIMIT 1").fetchone()
        if not row:
            time.sleep(1)
            continue
        sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps({"payment_id": row[1]}))
        db.execute("UPDATE outbox SET delivered = true WHERE id = %s", (row[0],))
        print("sent to SQS: payment", row[1])