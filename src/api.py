from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from .config import API_KEYS
from .agent_graph import graph
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
logger = logging.getLogger("audit")

app = FastAPI()

class AskRequest(BaseModel):
    question: str

@app.post("/ask")
async def ask(body: AskRequest, x_api_key: str = Header(default=None, alias="X-API-Key")):
    if not x_api_key or x_api_key not in API_KEYS:
        raise HTTPException(status_code=401, detail="Unauthorized")
    team = API_KEYS[x_api_key]
    result = await graph.ainvoke({
        "question": body.question, "api_key": x_api_key,
        "search_results": [], "answer": "", "citations": [], "retry_count": 0,
    })
    logger.info(f"team={team} q={body.question[:60]!r} cites={result.get('citations')}")
    return {"answer": result["answer"], "citations": result["citations"]}

@app.get("/health")
def health():
    return {"status": "ok"}
