def build_prompt(query: str, docs: list[dict]) -> str:
    """
    docs: list of dicts from search_query
    Each has: text, file_name, score, document_id, chunk_id
    """
    context = ""
    for d in docs:
        snippet = d["text"]
        if len(snippet) > 800:
            snippet = snippet[:800] + "..."
        context += (
            f"[file: {d['file_name']} | doc_id: {d['document_id']} | score: {d['score']:.3f}]\n"
            f"{snippet}\n\n"
        )

    prompt = f"""
You are an internal enterprise knowledge assistant.

You MUST follow these rules:
- Use ONLY the information in CONTEXT.
- If the CONTEXT does not contain enough information to answer, say:
  "I don't know based on the available documents."
- Do NOT invent facts.
- Always stay concise and factual.
- At the end, mention which file(s) you used.

CONTEXT:
{context}

QUESTION:
{query}

Now answer:
"""
    return prompt
