FROM python:3.12-slim
RUN pip install --no-cache-dir "fastapi[standard]" redis "psycopg[binary]" boto3 httpx
WORKDIR /labs

RUN pip install --no-cache-dir kafka-python
