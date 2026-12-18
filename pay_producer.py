import sys, json
from kafka import KafkaProducer
topic, start, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
crash = len(sys.argv) > 4 and sys.argv[4] == "crash"
p = KafkaProducer(bootstrap_servers="kafka:9092", key_serializer=str.encode,
                  value_serializer=lambda v: json.dumps(v).encode())
for i in range(start, start + count):
    event = {"payment_id": f"pay-{i}", "order_id": f"order-{i}"}
    if crash:
        event["crash"] = True
    p.send(topic, key=event["order_id"], value=event)
p.flush()
print("sent", count, "payment events to", topic)