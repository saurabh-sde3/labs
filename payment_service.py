import os
import psycopg
from fastapi import FastAPI
DSN = os.environ["PG_DSN"]
app = FastAPI()

@app.post("/charge")
def charge(idempotency_key: str, amount: int):
    with psycopg.connect(DSN) as conn:
        new = conn.execute(
            "insert into payments values (%s, %s, 'charged') on conflict do nothing",
            (idempotency_key, amount)).rowcount
    if new:
        print("CHARGED", amount, "for", idempotency_key)
        return {"status": "charged"}
    print("Already charged", idempotency_key, "- not charging again")
    return {"status": "already charged"}
@app.post("/refund")
def refund(idempotency_key: str):
    with psycopg.connect(DSN) as conn:
        conn.execute("update payments set status = 'refunded' where idempotency_key = %s",
                     (idempotency_key,))
    print("REFUNDED", idempotency_key)
    return {"status": "refunded"}