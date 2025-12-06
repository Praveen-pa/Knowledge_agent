# app/rag/generator.py

from app.llm.llm_client import run_llm

def generate_answer(query: str, docs: list):
    """
    Takes user query + retrieved context chunks and generates final answer via LLM
    Prevents hallucination by forcing answer strictly from context.
    """

    if not docs:
        return "No relevant information was found in the knowledge base."

    # Build context string
    context = "\n\n".join([f"- {d['text']}" for d in docs])

    prompt = f"""
You are an offline enterprise knowledge assistant.
Answer ONLY using the context provided.
If the answer is not in the context, say "Information not available."

Context:
{context}

Question: {query}

Answer:
"""

    response = run_llm(prompt)
    return response.strip()
