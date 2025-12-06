import os
import psycopg2
import psycopg2.extras

from app.utils.logger import log_info, log_error

DB_CONFIG = {
    "dbname": os.getenv("PG_DB", "knowledge"),
    "user": os.getenv("PG_USER", "postgres"),
    "password": os.getenv("PG_PASS", "postgres"),
    "host": os.getenv("PG_HOST", "localhost"),
    "port": int(os.getenv("PG_PORT", 5432)),
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_default_notebook_id() -> int:
    # later we can support multiple notebooks; for now always 1
    return 1


def insert_document_with_chunks(
    file_name: str,
    mime_type: str,
    chunks: list[str],
    embeddings: list[list[float]],
    notebook_id: int | None = None,
):
    """
    1. inserts a row into documents
    2. inserts all chunks into chunks table with embeddings
    """
    if not chunks or not embeddings or len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings length mismatch or empty.")

    nb_id = notebook_id or get_default_notebook_id()

    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        # 1) main document
        cur.execute(
            """
            INSERT INTO documents (file_name, mime_type)
            VALUES (%s, %s)
            RETURNING id
            """,
            (file_name, mime_type),
        )
        document_id = cur.fetchone()[0]

        # 2) chunks
        for text, emb in zip(chunks, embeddings):
            cur.execute(
                """
                INSERT INTO chunks (notebook_id, document_id, doc_text, embedding)
                VALUES (%s, %s, %s, %s)
                """,
                (nb_id, document_id, text, emb),
            )

        conn.commit()
        log_info(f"Inserted document {file_name} with {len(chunks)} chunks.")
        return document_id, len(chunks)

    except Exception as e:
        log_error(f"DB insert_document_with_chunks failed: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

# -------------------------------
# Phase-2A: Storage View Helpers
# -------------------------------

def list_documents():
    """
    Fetch all documents indexed in the system.
    Used for progress logs UI and storage explorer.
    """
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("""
        SELECT id, file_name, mime_type, created_at
        FROM documents
        ORDER BY id DESC;
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def list_chunks(limit: int = 200):
    """
    Fetch chunk previews for storage view.
    Shows what text and from which file it belongs.
    """
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute(f"""
        SELECT c.id, c.document_id, d.file_name,
               LEFT(c.doc_text,200) AS preview,
               c.created_at
        FROM chunks c
        JOIN documents d ON c.document_id = d.id
        ORDER BY c.id DESC
        LIMIT {limit};
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows
