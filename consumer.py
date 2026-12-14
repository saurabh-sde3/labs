from asyncio import streams
import sys, redis


r = redis.Redis(host="redis", decode_responses=True, socket_timeout=None)
group, name = sys.argv[1], sys.argv[2]


try:
    r.xgroup_create("orders", group, id="0", mkstream=True)
except redis.ResponseError:
    pass  # group already exists


while True:
    streams = r.xreadgroup(group, name, {"orders": ">"}, count=1, block=5000)
    if not streams:
        continue
    for _, messages in streams:
        for msg_id, data in messages:
            print(name, "processing", data)
            if data.get("crash") == "yes":
                print("crashing before ACK!")
                sys.exit(1)
            r.xack("orders", group, msg_id)
