import os
import asyncio
import json
from typing import List
from fastapi import FastAPI, WebSocket
from aiokafka import AIOKafkaConsumer
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel
import httpx

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP","localhost:9092")
KAFKA_REG_TOPIC = os.getenv("KAFKA_REGISTRATION_TOPIC","registrations")
KAFKA_NOTIFY_TOPIC = os.getenv("KAFKA_NOTIFICATION_TOPIC","inventory_changes")
MONGO_URL = os.getenv("MONGO_URL","mongodb://localhost:27017")
FAISS_URL = os.getenv("FAISS_URL","http://faiss-service:8003")

app = FastAPI(title="inventory-api")

mongo_client = AsyncIOMotorClient(MONGO_URL)
db = mongo_client["inventory_db"]
items_col = db["items"]

class Item(BaseModel):
    name: str
    description: str
    quantity: int
    worker_first_name: str
    worker_last_name: str
    classification: str

# Websocket clients
clients: List[WebSocket] = []

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    clients.append(ws)
    try:
        while True:
            # Keep alive; we don't expect client messages
            await ws.receive_text()
    except Exception:
        pass
    finally:
        clients.remove(ws)

async def broadcast(payload: dict):
    living = []
    for ws in clients:
        try:
            await ws.send_json(payload)
            living.append(ws)
        except Exception:
            pass
    clients[:] = living

# Kafka consumer task
consumer: AIOKafkaConsumer | None = None

@app.on_event("startup")
async def start():
    global consumer
    consumer = AIOKafkaConsumer(
        KAFKA_REG_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP,
        enable_auto_commit=True,
        auto_offset_reset='earliest',
        group_id="inventory-api"
    )
    await consumer.start()
    asyncio.create_task(consume_loop())

@app.on_event("shutdown")
async def stop():
    if consumer:
        asyncio.create_task(consumer.stop())

async def consume_loop():
    assert consumer is not None
    async for msg in consumer:
        data = json.loads(msg.value.decode("utf-8"))
        # save to mongo
        await items_col.insert_one(data)
        await broadcast({"event":"new_item", "data": data})
        # notify kafka (optional if another service listens)
        # also push vector to FAISS via faiss-service -> handled by notification-service ideally
        # but we emit a message for it
        # publish to notify topic via registration-service responsibility; here we just call faiss for search endpoint
        # (notification-service listens to different topic)
        pass

@app.get("/inventory")
async def get_inventory():
    docs = await items_col.find().to_list(1000)
    for d in docs:
        d["_id"] = str(d["_id"])
    return {"items": docs}

@app.get("/search")
async def search(q: str):
    # delegate to faiss-service for semantic search, returns ids that match text
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{FAISS_URL}/search", params={"q": q, "k": 20})
        ids = set(r.json().get("ids", []))
    docs = await items_col.find().to_list(2000)
    filtered = [d for d in docs if str(d.get('_id')) in ids or q.lower() in (d.get('name','')+' '+d.get('description','')).lower()]
    for d in filtered: d["_id"]=str(d["_id"])
    await broadcast({"event":"search_results","query":q,"data":filtered})
    return {"items": filtered}
