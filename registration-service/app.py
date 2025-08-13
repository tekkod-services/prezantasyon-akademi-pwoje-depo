import os
import asyncio
from fastapi import FastAPI
from pydantic import BaseModel
from aiokafka import AIOKafkaProducer

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP","localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_REGISTRATION_TOPIC","registrations")

app = FastAPI(title="registration-service")

class Registration(BaseModel):
    name: str
    description: str
    quantity: int
    worker_first_name: str
    worker_last_name: str
    classification: str

producer: AIOKafkaProducer | None = None

@app.on_event("startup")
async def startup():
    global producer
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP, linger_ms=50)
    await producer.start()

@app.on_event("shutdown")
async def shutdown():
    if producer:
        await producer.stop()

@app.post("/register")
async def register(item: Registration):
    assert producer is not None
    await producer.send_and_wait(KAFKA_TOPIC, item.model_dump_json().encode("utf-8"))
    return {"status":"queued"}
