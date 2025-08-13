import os, json, asyncio, httpx
from fastapi import FastAPI
from aiokafka import AIOKafkaConsumer

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP","localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_NOTIFICATION_TOPIC","inventory_changes")
FAISS_URL = os.getenv("FAISS_URL","http://faiss-service:8003")

app = FastAPI(title="notification-service")

consumer: AIOKafkaConsumer | None = None

@app.on_event("startup")
async def start():
    global consumer
    consumer = AIOKafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP,
        enable_auto_commit=True,
        auto_offset_reset='earliest',
        group_id="notification-service"
    )
    await consumer.start()
    asyncio.create_task(loop())

@app.on_event("shutdown")
async def stop():
    if consumer:
        asyncio.create_task(consumer.stop())

async def loop():
    assert consumer is not None
    async for msg in consumer:
        item = json.loads(msg.value.decode("utf-8"))
        text = f"{item.get('name','')} {item.get('description','')} {item.get('classification','')}"
        async with httpx.AsyncClient() as client:
            try:
                await client.post(f"{FAISS_URL}/upsert", json={"id": item.get("_id", ""), "text": text})
            except Exception as e:
                print("FAISS upsert error", e)
