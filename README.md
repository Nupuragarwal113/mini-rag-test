# Mini RAG (Retrieval-Augmented Generation)

## 🚀 Overview
A minimal RAG pipeline:
- Store docs in **Qdrant cloud DB**
- Use **OpenAI embeddings**
- Retrieve & rerank
- Query via **GPT-3.5**
- Frontend (HTML/JS) + Backend (FastAPI)

---

## 📂 Setup
1. Clone repo
2. Setup backend:
   ```bash
   cd backend
   cp .env.example .env
   pip install -r requirements.txt
   uvicorn app:app --reload --port 8000
