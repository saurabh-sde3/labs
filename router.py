import redis
r = redis.Redis(host="redis", decode_responses=True)
def after_order_placed(user_id):
    r.set(f"just_ordered:{user_id}", 1, ex=30)  # flag lives 30 seconds
def which_db(user_id):
    try:
        return "primary" if r.exists(f"just_ordered:{user_id}") else "replica"
    except redis.ConnectionError:
        return "primary"  # not sure? be safe
print(which_db(7))        # replica
after_order_placed(7)
print(which_db(7))        # primary, for the next 30 seconds
print(which_db(8))        # replica: other users aren't affected