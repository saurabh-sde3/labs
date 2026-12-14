import sys, json, boto3


sns = boto3.client("sns")
topic = sns.create_topic(Name="orders")["TopicArn"]  # returns the existing topic
sns.publish(TopicArn=topic, Message=json.dumps({"order_id": sys.argv[1]}))
print("published order", sys.argv[1])
