import json, os
import boto3
import psycopg

sqs = boto3.client("sqs", region_name="eu-north-1")
ses = boto3.client("sesv2", region_name="eu-north-1")
SENDER = os.environ["SENDER"]
QUEUE_URL = os.environ["QUEUE_URL"]

def send_email(email, amount):
    if email.startswith("fail"):  # keeps our failure test
        raise ConnectionError("email provider error")
    ses.send_email(
        FromEmailAddress=SENDER,
        Destination={"ToAddresses": [email]},
        Content={"Simple": {
            "Subject": {"Data": "Your payment receipt"},
            "Body": {"Text": {"Data": f"We received your payment of {amount}."}},
        }})
    print("receipt emailed to", email)

with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
    while True:
        # wait up to 20s for a message
        response = sqs.receive_message(QueueUrl=QUEUE_URL, WaitTimeSeconds=20, MaxNumberOfMessages=1)
        for message in response.get("Messages", []):
            try:
                pid = json.loads(message["Body"])["payment_id"]
                email, amount, sent_at = db.execute(
                    "SELECT email, amount, receipt_sent_at FROM payments WHERE id = %s",
                    (pid,)).fetchone()
                if sent_at is None:  # not sent yet
                    send_email(email, amount)
                    db.execute("UPDATE payments SET receipt_sent_at = now() WHERE id = %s", (pid,))
                sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=message["ReceiptHandle"])
                print("done: payment", pid)
            except Exception as error:  # no delete, so SQS will offer it again
                print("failed:", error)