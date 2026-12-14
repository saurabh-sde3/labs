import os, json, time
import psycopg, redis
from fastapi import FastAPI


r = redis.Redis(host="redis", decode_responses=True)
DSN = os.environ["PG_DSN"]
app = FastAPI()


@app.get("/hot-sellers")
def get_hot_sellers():
    cached = r.get("hot_sellers")
    if cached:
        return {"from": "redis", "sellers": json.loads(cached)}
    time.sleep(1)  # pretend this is a slow query
    with psycopg.connect(DSN) as conn:
        sellers = [row[0] for row in conn.execute("select seller_id from hot_sellers")]
    r.set("hot_sellers", json.dumps(sellers), ex=60)  # TTL of 60 seconds
    return {"from": "postgres", "sellers": sellers}

def load_hot_sellers():
    time.sleep(1)  # pretend this is a slow query
    with psycopg.connect(DSN) as conn:
        sellers = [row[0] for row in conn.execute("select seller_id from hot_sellers")]
    r.set("hot_sellers", json.dumps(sellers), ex=60)
    return sellers

# Redis with lock to prevent multiple calls to the database - cache stampede prevention
@app.get("/hot-sellers")
def get_hot_sellers():
    cached = r.get("hot_sellers")
    if cached:
        return {"from": "redis", "sellers": json.loads(cached)}

    # One caller rebuilds. nx=True fails if the lock already exists.
    if r.set("hot_sellers:lock", "1", nx=True, ex=10):
        try:
            return {"from": "postgres", "sellers": load_hot_sellers()}
        finally:
            r.delete("hot_sellers:lock")

    for _ in range(50):
        time.sleep(0.05)
        cached = r.get("hot_sellers")
        if cached:
            return {"from": "redis", "sellers": json.loads(cached)}

    return {"from": "postgres", "sellers": load_hot_sellers()}

@app.post("/hot-sellers/{seller_id}")
def add_hot_seller(seller_id: int):
    with psycopg.connect(DSN) as conn:
        conn.execute("insert into hot_sellers values (%s) on conflict do nothing", (seller_id,))
    r.delete("hot_sellers")  # invalidate on write
    return {"added": seller_id}


