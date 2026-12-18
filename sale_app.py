import os, time, uuid
import psycopg, redis
from fastapi import FastAPI, HTTPException


r = redis.Redis(host="redis", decode_responses=True)
DSN = os.environ["PG_DSN"]
app = FastAPI()


# One atomic step: take one from stock AND record a hold that expires
RESERVE = r.register_script("""
local left = redis.call('DECR', KEYS[1])
if left < 0 then
  redis.call('INCR', KEYS[1])
  return 0
end
redis.call('ZADD', KEYS[2], ARGV[2], ARGV[1])
return 1
""")


@app.post("/buy")
def buy(user_id: int, crash: bool = False):
    order_id = str(uuid.uuid4())
    if not RESERVE(keys=["stock", "holds"], args=[order_id, time.time() + 30]):
        raise HTTPException(409, "sold out")
    if crash:
        os._exit(1)  # the app dies after Redis but before Postgres
    with psycopg.connect(DSN) as conn:
        conn.execute("insert into sale_orders values (%s, %s)", (order_id, user_id))
    r.zrem("holds", order_id)  # order saved, hold no longer needed
    return {"order_id": order_id}
