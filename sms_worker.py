import os, json, boto3, psycopg
sqs = boto3.client("sqs")
url = sqs.get_queue_url(QueueName="sms-service")["QueueUrl"]
conn = psycopg.connect(os.environ["PG_DSN"], autocommit=True)
while True:
    for m in sqs.receive_message(QueueUrl=url, WaitTimeSeconds=20).get("Messages", []):
        order_id = str(json.loads(m["Body"])["order_id"])
        new = conn.execute("insert into sent_sms values (%s) on conflict do nothing",
                           (order_id,)).rowcount
        if new:
            print("SMS sent for order", order_id)
        else:
            print("duplicate, skipping order", order_id)
        sqs.delete_message(QueueUrl=url, ReceiptHandle=m["ReceiptHandle"])