from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import openai
from qdrant_client import QdrantClient
from qdrant_client.http.models import PointStruct
import uuid

# Load keys
openai.api_key = os.getenv("OPENAI_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL", "https://YOUR_QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

# Init app
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Init Qdrant
qdrant = QdrantClient(QDRANT_URL, api_key=QDRANT_API_KEY)
COLLECTION = "mini_rag"

# Ensure collection
qdrant.recreate_collection(
    collection_name=COLLECTION,
    vectors_config={"size": 1536, "distance": "Cosine"}
)

class InsertDoc(BaseModel):
    text: str
    source: str

class QueryDoc(BaseModel):
    query: str

@app.post("/insert")
async def insert(doc: InsertDoc):
    emb = openai.Embedding.create(model="text-embedding-ada-002", input=doc.text)["data"][0]["embedding"]
    qdrant.upsert(
        collection_name=COLLECTION,
        points=[PointStruct(id=str(uuid.uuid4()), vector=emb, payload={"text": doc.text, "source": doc.source})]
    )
    return {"status": "inserted", "text": doc.text}

@app.post("/query")
async def query(q: QueryDoc):
    q_emb = openai.Embedding.create(model="text-embedding-ada-002", input=q.query)["data"][0]["embedding"]

    # Retrieve top-3
    results = qdrant.search(
        collection_name=COLLECTION,
        query_vector=q_emb,
        limit=3
    )

    context = "\n".join([r.payload["text"] + f" (source: {r.payload['source']})" for r in results])

    # Ask LLM
    prompt = f"""Answer the question based on context. Add inline citations like [1], [2].
    Context:\n{context}\n
    Question: {q.query}
    """

    answer = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role":"user","content":prompt}]
    )

    return {"answer": answer["choices"][0]["message"]["content"], "sources": context}
