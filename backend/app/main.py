from fastapi import FastAPI, Query
from pydantic import BaseModel

from app.api.upload import router as upload_router       # <-- add upload module
from app.retriever.search import search_query
from app.rag.generator import generate_answer
from app.utils.db import get_default_notebook_id         # <-- new
from app.utils.logger import log_info, log_error

from app.utils.db import list_documents, list_chunks


app = FastAPI(title="Enterprise Knowledge RAG API")


# ---------------- OPTIONAL for file-path indexing ---------------- #

class IndexRequest(BaseModel):
    filepath: str
    notebook_id: int | None = None


from app.ingestion.indexer import index_file


@app.post("/index")       # still useful if user directly gives file path
def index_endpoint(req: IndexRequest):
    nb_id = req.notebook_id or get_default_notebook_id()
    log_info(f"API /index filepath={req.filepath} notebook={nb_id}")
    return index_file(req.filepath, notebook_id=nb_id)


# ---------------- RAG ASK ENDPOINT ---------------- #

@app.get("/ask")
def ask(
    q: str = Query(..., min_length=1),
    notebook_id: int | None = Query(None)
):
    try:
        nb_id = notebook_id or get_default_notebook_id()
        log_info(f"/ask: q='{q}', notebook={nb_id}")

        chunks = search_query(q, notebook_id=nb_id, top_k=5)

        # Phase-2 safety improvement:
        if not chunks:
            return {
                "answer": "I don’t have enough information in this notebook to answer confidently.",
                "sources": []
            }

        answer = generate_answer(q, chunks)
        return {"answer": answer, "sources": chunks}

    except Exception as e:
        log_error(f"/ask failed: {e}")
        return {"error": str(e)}


# ---------------- UPLOAD ROUTES ---------------- #
# VERY IMPORTANT: this connects upload.py into API
app.include_router(upload_router, prefix="/files")   # <-- add this line


# ---------------- HEALTH CHECK ---------------- #

@app.get("/")
def root():
    return {"status": "Knowledge Agent Running", "version": "Phase-2 Ready"}

#-#

@app.get("/storage/documents")
def storage_documents():
    return {"documents": list_documents()}


@app.get("/storage/chunks")
def storage_chunks(limit: int = 200):
    return {"chunks": list_chunks(limit)}
