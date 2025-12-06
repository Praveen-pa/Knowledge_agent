from app.utils.db import get_connection, get_default_notebook_id
from app.ingestion.embedder import embed_text
from app.utils.logger import log_info, log_error


def search_query(query: str, top_k: int = 5, notebook_id: int | None = None):
    """
    Semantic search over chunks table using pgvector.
    """
    try:
        nb_id = notebook_id or get_default_notebook_id()

        # 1) embed query
        q_vec = embed_text([query])[0]

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            """
            SELECT c.id,
                   c.doc_text,
                   d.file_name,
                   (c.embedding <-> %s::vector) AS distance
            FROM chunks c
            JOIN documents d ON c.document_id = d.id
            WHERE c.notebook_id = %s
            ORDER BY c.embedding <-> %s::vector
            LIMIT %s;
            """,
            (q_vec, nb_id, q_vec, top_k),
        )

        rows = cur.fetchall()
        cur.close()
        conn.close()

        results = [
            {
                "id": r[0],
                "text": r[1],
                "file_name": r[2],
                "score": float(r[3]),
            }
            for r in rows
        ]

        log_info(f"search_query found {len(results)} results for: {query}")
        return results

    except Exception as e:
        log_error(f"search_query failed: {e}")
        return []
    