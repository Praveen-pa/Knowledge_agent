from sentence_transformers import SentenceTransformer
import numpy as np

# Shared model instance for speed in dev
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
_model = SentenceTransformer(EMBED_MODEL_NAME)
EMBED_DIM = 384  # all-MiniLM-L6-v2 produces 384-dim vectors

def embed_text(chunks):
    """
    chunks: list[str]
    returns: list[list[float]]
    """
    if not chunks:
        return []
    embeddings = _model.encode(chunks, show_progress_bar=False)
    # convert to python lists
    return [emb.astype(float).tolist() for emb in np.array(embeddings)]
