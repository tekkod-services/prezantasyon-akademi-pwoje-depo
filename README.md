
# pwoje-depo

Monorepo with:
- `registration-ui` (ReactTS + Chakra + Vite)
- `registration-service` (FastAPI + Kafka producer)
- `inventory-api` (FastAPI + Kafka consumer + MongoDB + WebSocket + search)
- `notification-service` (FastAPI + Kafka consumer that writes to FAISS)
- `faiss-service` (FastAPI wrapper around FAISS in-memory index) – simple "FAISS vector DB instance"
- `inventory-ui` (ReactTS + Chakra + Vite)

## Quick start
```bash
docker compose up --build
```

Apps after start:
- Registration UI: http://localhost:5173
- Registration Service: http://localhost:8001
- Inventory API: http://localhost:8002 (WebSocket ws://localhost:8002/ws)
- Inventory UI: http://localhost:5174
- FAISS service: http://localhost:8003
- Notification service: http://localhost:8004
- Kafka: localhost:9092
- MongoDB: mongodb://localhost:27017
```

## Notes
- React dev servers proxy `/api/registration` and `/api/inventory` to their respective APIs.
- All inter-service URLs are provided via environment variables; no credentials are baked into images.
