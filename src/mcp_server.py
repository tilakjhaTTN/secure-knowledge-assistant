from fastmcp import FastMCP
from .retrieval import get_retriever
from .config import API_KEYS, TEAM_ACCESS

mcp = FastMCP("SecureKnowledge")


def _teams_for(api_key):
    team = API_KEYS.get(api_key or "")
    if not team:
        return None
    return TEAM_ACCESS.get(team, ["all"])


@mcp.tool()
def search_knowledge(query: str, api_key: str) -> list:
    allowed = _teams_for(api_key)
    if not allowed:
        return []
    hits = get_retriever().search(query, allowed)
    return [
        {"title": h["title"], "section": h["section"],
         "text": h["text"][:800], "doc_id": h["doc_id"], "score": h["score"]}
        for h in hits if h["score"] >= 0.30
    ]


@mcp.tool()
def get_document_section(doc_id: str, section: str, api_key: str) -> dict:
    allowed = _teams_for(api_key)
    if not allowed:
        return {"error": "not found"}
    c = get_retriever().get_section(doc_id, section, allowed)
    if c is None:
        return {"error": "not found"}
    return {"title": c["title"], "section": c["section"], "text": c["text"]}


@mcp.tool()
def list_sources(api_key: str) -> list:
    allowed = _teams_for(api_key)
    if not allowed:
        return []
    return get_retriever().list_sources(allowed)


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8001)