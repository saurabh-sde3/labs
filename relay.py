import os, time, boto3, psycopg
sns = boto3.client("sns")
topic = sns.create_topic(Name="orders")["TopicArn"]
while True:
    with psycopg.connect(os.environ["PG_DSN"]) as conn:
        rows = conn.execute("select id, payload from outbox where not sent order by id").fetchall()
        for row_id, payload in rows:
            sns.publish(TopicArn=topic, Message=payload)
            conn.execute("update outbox set sent = true where id = %s", (row_id,))
            print("relayed", payload)
    time.sleep(1)