import sys, redis


r = redis.Redis(host="redis", decode_responses=True)
p = r.pubsub()
p.subscribe("invalidate")
print(sys.argv[1], "is listening")

r.set('check1', '1')


for msg in p.listen():
    print(msg)
    if msg["type"] == "message":
        print(sys.argv[1], "got:", msg["data"], "-> clearing my local cache")
