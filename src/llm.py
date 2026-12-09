import json
from openai import AsyncOpenAI
from .config import LLM_API_KEY, LLM_MODEL, LLM_BASE_URL

_client = AsyncOpenAI(
    base_url=LLM_BASE_URL,      # http://localhost:11434/v1
    api_key=LLM_API_KEY,        # "ollama", required but ignored
)

async def llm_json_call(system: str, user: str) -> dict:
    resp = await _client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        response_format={"type": "json_object"},   # llama3.1 supports JSON mode
        temperature=0,
    )
    try:
        return json.loads(resp.choices[0].message.content)
    except Exception:
        return {"answer": "I don't know", "citation": ""}