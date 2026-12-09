import os
from dotenv import load_dotenv

load_dotenv()

API_KEYS = {
    "hr_key_demo_001": "hr",
    "finance_key_demo_001": "finance",
    "general_key_demo_001": "general",
}

TEAM_ACCESS = {
    "hr": ["hr", "all"],
    "finance": ["finance", "all"],
    "general": ["all"],
}

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8001")
EMBED_MODEL = "all-MiniLM-L6-v2"

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.1:8b")
LLM_API_KEY = os.getenv("LLM_API_KEY", "ollama")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
DOC_DIR = "data/documents"
