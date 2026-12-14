import boto3

sns = boto3.client("sns")
sqs = boto3.client("sqs")
topic = sns.create_topic(Name="orders")["TopicArn"]


for name in ["email-service", "sms-service"]:
    url = sqs.create_queue(QueueName=name)["QueueUrl"] # create a queue
    arn = sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"] # get the queue ARN
    sns.subscribe(TopicArn=topic, Protocol="sqs", Endpoint=arn, # subscribe the queue to the topic
                  Attributes={"RawMessageDelivery": "true"}) # set the raw message delivery attribute to true


print("ready:", topic) # print the topic ARN
