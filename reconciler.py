import os, time
import psycopg, redis
r = redis.Redis(host="redis", decode_responses=True)
conn = psycopg.connect(os.environ["PG_DSN"], autocommit=True)
while True:
    for order_id in r.zrangebyscore("holds", 0, time.time()):  # expired holds
        found = conn.execute("select 1 from sale_orders where order_id = %s", (order_id,)).fetchone()
        if r.zrem("holds", order_id) and not found:
            r.incr("stock")
            print("gave back 1 unit for abandoned order", order_id)
    time.sleep(5)