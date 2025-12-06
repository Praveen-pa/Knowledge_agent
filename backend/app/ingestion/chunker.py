# app/ingestion/chunker.py

import re
from typing import List


def _normalize_text(text: str) -> str:
    """
    Clean OCR / raw text:
    - unify newlines
    - collapse multiple spaces
    - strip leading/trailing spaces
    """
    text = text.replace("\r", "\n")
    text = re.sub(r"\n+", "\n", text)        # collapse many newlines
    text = re.sub(r"[ \t]+", " ", text)      # collapse spaces/tabs
    return text.strip()


def chunk_text(text: str,
               max_words: int = 200,
               min_words: int = 20) -> List[str]:
    """
    Split text into overlapping semantic chunks.

    - First normalize text
    - Split by sentence boundaries
    - Pack sentences into chunks up to max_words
    - Merge very small chunks with previous one
    """

    text = _normalize_text(text)
    if not text:
        return []

    # Rough sentence split (good enough for now)
    sentences = re.split(r"(?<=[.!?])\s+", text)

    chunks: List[str] = []
    current_words: List[str] = []

    for sent in sentences:
        sent = sent.strip()
        if not sent:
            continue

        words = sent.split()
        if not words:
            continue

        # if adding this sentence would exceed max_words, flush current chunk
        if current_words and len(current_words) + len(words) > max_words:
            chunks.append(" ".join(current_words))
            current_words = []

        current_words.extend(words)

    # flush last chunk
    if current_words:
        chunks.append(" ".join(current_words))

    # Merge too-small chunks with previous one
    final_chunks: List[str] = []
    for chunk in chunks:
        word_count = len(chunk.split())
        if final_chunks and word_count < min_words:
            final_chunks[-1] = final_chunks[-1] + " " + chunk
        else:
            final_chunks.append(chunk)

    return final_chunks
