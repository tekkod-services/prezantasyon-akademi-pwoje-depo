import os
import numpy as np
import faiss
from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import Dict, List
import hashlib

DIM = int(os.getenv("FAISS_DIM","384"))

app = FastAPI(title="faiss-service")

# naive text -> vector using hashing (placeholder for real embeddings)
def embed(text: str) -> np.ndarray:
    h = hashlib.sha256(text.encode('utf-8')).digest()
    # repeat to fill DIM, convert to floats
    arr = np.frombuffer((h * ((DIM//len(h))+1))[:DIM], dtype=np.uint8).astype(np.float32)
    return arr / (np.linalg.norm(arr) + 1e-6)

index = faiss.IndexFlatIP(DIM)
vectors: List[np.ndarray] = []
ids: List[str] = []
id_to_pos: Dict[str, int] = {}

class Upsert(BaseModel):
    id: str
    text: str

@app.post("/upsert")
def upsert(body: Upsert):
    v = embed(body.text).reshape(1, -1)
    if body.id in id_to_pos:
        pos = id_to_pos[body.id]
        vectors[pos] = v[0]
        faiss.normalize_L2(v)
        index.reconstruct(pos)  # no op for flat index; keep simple
        index.reset()
        if len(vectors):
            mat = np.vstack(vectors).astype(np.float32)
            faiss.normalize_L2(mat)
            index.add(mat)
    else:
        id_to_pos[body.id] = len(vectors)
        vectors.append(v[0])
        faiss.normalize_L2(v)
        index.add(v)

    return {"count": len(vectors)}

@app.get("/search")
def search(q: str = Query(""), k: int = 10):
    if not vectors:
        return {"ids": []}
    v = embed(q).reshape(1,-1).astype(np.float32)
    faiss.normalize_L2(v)
    D, I = index.search(v, k)
    out = [ids[i] if i < len(ids) else list(id_to_pos.keys())[i] for i in I[0] if i >=0]
    # rebuild ids list from mapping to keep it simple
    id_list = [None]*len(id_to_pos)
    for key, pos in id_to_pos.items():
        if pos >= len(id_list):
            id_list.extend([None]*(pos-len(id_list)+1))
        id_list[pos]=key
    res = [id_list[i] for i in I[0] if i!=-1 and i < len(id_list)]
    return {"ids": res}
