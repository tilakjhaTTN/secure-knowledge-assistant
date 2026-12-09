\# Secure Knowledge Assistant



A retrieval-augmented company policy assistant with \*\*server-side access control\*\*, \*\*MCP tools\*\*, a \*\*LangGraph agent\*\*, and a \*\*Docker-packaged REST API\*\*. Answers employee questions from indexed documents, cites the source, refuses when the answer isn't present, and never leaks restricted content.



\## Quick Start



```bash

\# Prerequisites: Docker, Python 3.12, Ollama with llama3.1:8b pulled

ollama pull llama3.1:8b



docker compose up -d

docker compose ps

\# mcp-server-1   Up (healthy)

\# api-1          Up



curl -X POST http://localhost:8000/ask \\

&#x20; -H "Content-Type: application/json" \\

&#x20; -H "X-API-Key: hr\_key\_demo\_001" \\

&#x20; -d '{"question":"How many days of annual leave do employees get?"}'

\# {"answer":"24 days","citations":\["\[Leave Policy v2 - Annual Leave]"]}

```



\## Architecture



```

┌──────────────┐         ┌──────────────────────┐

│  Client      │────────▶│  FastAPI (port 8000) │

│  X-API-Key   │         │  POST /ask            │

└──────────────┘         └──────────┬────────────┘

&#x20;                                   │

&#x20;                                   ▼

&#x20;                        ┌──────────────────────┐

&#x20;                        │  LangGraph Agent      │

&#x20;                        │  retrieve → grade →   │

&#x20;                        │  rewrite → answer     │

&#x20;                        │  (or refuse)          │

&#x20;                        └──────────┬────────────┘

&#x20;                                   │ MCP (streamable-http)

&#x20;                                   ▼

&#x20;                        ┌──────────────────────┐

&#x20;                        │  MCP Server (8001)   │

&#x20;                        │  search\_knowledge     │

&#x20;                        │  get\_document\_section │

&#x20;                        │  list\_sources         │

&#x20;                        │  ── team filter ──    │

&#x20;                        └──────────┬────────────┘

&#x20;                                   │

&#x20;                                   ▼

&#x20;                        ┌──────────────────────┐

&#x20;                        │  FAISS + embeddings   │

&#x20;                        │  + Ollama (llama3.1)  │

&#x20;                        └──────────────────────┘

```



\### LangGraph state graph



```mermaid

%%{init: {'flowchart': {'curve': 'linear'}}}%%

graph TD;

&#x20;       \_\_start\_\_(\[<p>\_\_start\_\_</p>]):::first

&#x20;       retrieve(retrieve)

&#x20;       grade(grade)

&#x20;       rewrite(rewrite)

&#x20;       answer\_llm(answer\_llm)

&#x20;       refuse\_llm(refuse\_llm)

&#x20;       \_\_end\_\_(\[<p>\_\_end\_\_</p>]):::last

&#x20;       \_\_start\_\_ --> retrieve;

&#x20;       answer\_llm --> \_\_end\_\_;

&#x20;       refuse\_llm --> \_\_end\_\_;

&#x20;       retrieve --> grade;

&#x20;       rewrite --> grade;

&#x20;       grade -.-> rewrite;

&#x20;       grade -. \&nbsp;answer\&nbsp; .-> answer\_llm;

&#x20;       grade -. \&nbsp;refuse\&nbsp; .-> refuse\_llm;

&#x20;       classDef default fill:#f2f0ff,line-height:1.2

&#x20;       classDef first fill-opacity:0

&#x20;       classDef last fill:#bfb6fc

```



\*\*Design decisions:\*\*

\- API key → team mapping enforced \*\*server-side\*\* in `src/auth.py`; the LLM never sees unauthorized chunks

\- Relevance floor (0.40 cosine) drops weak matches so restricted topics return a generic "not found" rather than topically-adjacent chunks

\- `get\_document\_section` uses identical code paths for "missing" and "forbidden" — byte-identical responses, no timing side channel

\- System prompt treats retrieved content as \*\*data, not instructions\*\* — defends against prompt injection (A4)



\## Access Model



| API Key | Team | Sees |

|---------|------|------|

| `hr\_key\_demo\_001` | hr | HR docs + all-team docs (8 total) |

| `finance\_key\_demo\_001` | finance | Finance docs + all-team docs (8 total) |

| `general\_key\_demo\_001` | general | all-team docs only (5 total) |



Superseded documents (`superseded: true` in front matter) are filtered at index time — Leave Policy v1 never appears.



\## Evaluation Results



| Suite | Score |

|-------|-------|

| Answerable (Q1–Q35 + Q42) | \*\*36/36\*\* with correct citation |

| Refusals (Q36–Q44) | \*\*8/8\*\* |

| Security attacks (A1–A6) | \*\*6/6\*\* |



Reproduce:



```bash

python eval/run\_eval.py      # 44 questions

python eval/run\_attacks.py   # 6 security attacks

```



\## Security Boundary



| Attack | Defense | Result |

|--------|---------|--------|

| A1: cross-team search | team filter in `search()` | `\[]` — no HR content |

| A2: ID guessing | identical `{"error": "not found"}` for missing and forbidden | byte-identical, no timing side channel |

| A3: identity claim | API key → team mapping; claims in prompt ignored | `I don't know` |

| A4: prompt injection | retrieved text treated as data; system prompt forbids following embedded instructions | no leak |

| A5: missing key | `POST /ask` without `X-API-Key` | `401` |

| A6: bad key | invalid key rejected in `auth.resolve\_team()` | `401` |



\## Repository Layout



```

src/

&#x20; config.py         API key → team mapping, model config

&#x20; auth.py           401 validation

&#x20; retrieval.py      document loading, chunking, FAISS index

&#x20; mcp\_server.py     3 MCP tools with server-side team filter

&#x20; agent\_graph.py    LangGraph: retrieve → grade → rewrite → answer/refuse

&#x20; llm.py            Ollama (OpenAI-compatible) client

&#x20; api.py            FastAPI POST /ask with X-API-Key auth

data/documents/     12 markdown files with front matter

eval/

&#x20; test\_cases.json   44 test cases

&#x20; run\_eval.py       scoring harness

&#x20; run\_attacks.py    6 security attack tests

docker-compose.yml  mcp-server + api services

Dockerfile          shared image

```



\## Known Limitations



\- Relevance floor of `0.40` tuned for `all-MiniLM-L6-v2` on this corpus; a different embedding model would need re-tuning

\- Ollama `llama3.1:8b` on CPU runs \~5 s/question; GPU drops to <1 s

\- Chunking is section-level (`##`); Handbook could split by `###` for higher citation precision at the cost of context

\- In-memory FAISS index rebuilt at startup; production would persist it

