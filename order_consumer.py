import sys, time
from kafka import KafkaConsumer
group, name = sys.argv[1], sys.argv[2]
c = KafkaConsumer("payments", bootstrap_servers="kafka:9092", group_id=group, client_id=name,
                  auto_offset_reset="earliest", metadata_max_age_ms=5000)  # notice new partitions fast
print(name, "in group", group)
for msg in c:
    time.sleep(0.01)  # slow downstream call
    if msg.offset % 1000 == 0:
        print(name, "partition", msg.partition, "offset", msg.offset)