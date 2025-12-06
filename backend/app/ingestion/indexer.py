import os
from mimetypes import guess_type

from app.ingestion.ocr import run_ocr
from app.ingestion.chunker import chunk_text
from app.ingestion.embedder import embed_text, EMBED_DIM
from app.utils.db import insert_document_with_chunks, get_default_notebook_id
from app.utils.logger import log_info, log_error


def index_file(filepath: str, notebook_id: int | None = None):
    try:
        if not os.path.exists(filepath):
            log_error(f"File not found: {filepath}")
            return {"status": "error", "message": "File not found"}

        log_info(f"Indexing started for: {filepath}")

        text = run_ocr(filepath)
        if not text:
            log_error("No text extracted by OCR.")
            return {"status": "error", "message": "No text extracted"}

        chunks = chunk_text(text)
        if not chunks:
            log_error("No chunks created.")
            return {"status": "error", "message": "No chunks"}

        embeddings = embed_text(chunks)
        if not embeddings or len(embeddings[0]) != EMBED_DIM:
            log_error("Embedding dimension mismatch.")
            return {"status": "error", "message": "Embedding error"}

        mime_type, _ = guess_type(filepath)
        if mime_type is None:
            mime_type = "application/octet-stream"

        nb_id = notebook_id or get_default_notebook_id()

        doc_id, count = insert_document_with_chunks(
            file_name=os.path.basename(filepath),
            mime_type=mime_type,
            chunks=chunks,
            embeddings=embeddings,
            notebook_id=nb_id,
        )

        log_info(f"Indexed {count} chunks from {os.path.basename(filepath)} (doc_id={doc_id})")
        return {
            "status": "success",
            "file": filepath,
            "document_id": doc_id,
            "chunks_indexed": count,
        }

    except Exception as e:
        log_error(f"Indexing failed: {e}")
        return {"status": "error", "message": str(e)}
