import os, json
import psycopg
from fastapi import FastAPI
DSN = os.environ["PG_DSN"]
app = FastAPI()
@app.post("/orders")
def place_order(user_id: int):
    with psycopg.connect(DSN) as conn:  # one transaction: both rows or neither
        order_id = conn.execute("insert into orders (user_id) values (%s) returning id",
                                (user_id,)).fetchone()[0]
        conn.execute("insert into outbox (payload) values (%s)",
                     (json.dumps({"order_id": order_id}),))
    return {"order_id": order_id}