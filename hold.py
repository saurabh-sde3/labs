import os, sys, time, psycopg
conns = []
for i in range(int(sys.argv[1])):
    conn = psycopg.connect(os.environ["PG_DSN"], application_name="checkout")
    conn.execute("select 1")  # starts a transaction, never commits
    conns.append(conn)
time.sleep(11)
conns[0].execute("select 1")
print("holding connections")
time.sleep(600)