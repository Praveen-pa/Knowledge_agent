# app/llm/llm_client.py

import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "tinyllama"        # <– Change later to mistral or llama2 for accuracy

def run_llm(prompt: str) -> str:
    """
    Calls local Ollama model to generate text response.
    """
    try:
        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False
        }

        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()

        data = response.json()
        return data.get("response", "No response received.")

    except Exception as e:
        return f"LLM error: {e}"
