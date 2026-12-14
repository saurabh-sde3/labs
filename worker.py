import sys, boto3


sqs = boto3.client("sqs")
url = sqs.get_queue_url(QueueName=sys.argv[1])["QueueUrl"]
print("polling", sys.argv[1])


while True:
    resp = sqs.receive_message(QueueUrl=url, WaitTimeSeconds=20)
    for m in resp.get("Messages", []):
        print("got:", m["Body"])
        sqs.delete_message(QueueUrl=url, ReceiptHandle=m["ReceiptHandle"])
