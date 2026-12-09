from fastapi import HTTPException
from .config import API_KEYS, TEAM_ACCESS

def resolve_team(api_key: str) -> str:
    if not api_key or api_key not in API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return API_KEYS[api_key]

def get_allowed_teams(team: str) -> list:
    return TEAM_ACCESS.get(team, ["all"])
