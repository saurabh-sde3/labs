import os
import httpx, psycopg
from fastapi import FastAPI
DSN = os.environ["PG_DSN"]
PAYMENTS = "http://payments:8001"  # the payment container's name
app = FastAPI()
def set_status(order_id, status):
    with psycopg.connect(DSN) as conn:
        conn.execute("update shop_orders set status = %s where id = %s", (status, order_id))
@app.post("/checkout")
def checkout(user_id: int, amount: int = 500, fail_after_payment: bool = False):
    # Step 1: create the order first, as pending
    with psycopg.connect(DSN) as conn:
        order_id = conn.execute("insert into shop_orders (user_id, status) values (%s, 'pending') returning id",
                                (user_id,)).fetchone()[0]
    key = f"order-{order_id}"
    # Step 2: charge, using the order ID as the idempotency key
    httpx.post(f"{PAYMENTS}/charge", params={"idempotency_key": key, "amount": amount})
    # Step 3: confirm the order, or undo the payment if something failed
    if fail_after_payment:
        httpx.post(f"{PAYMENTS}/refund", params={"idempotency_key": key})  # compensation
        set_status(order_id, "cancelled")
        return {"order_id": order_id, "status": "cancelled, payment refunded"}
    set_status(order_id, "confirmed")
    return {"order_id": order_id, "status": "confirmed"}