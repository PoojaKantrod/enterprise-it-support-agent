# 🤖 Enterprise IT Support Agent

> An AI-powered IT support automation system built with **LangGraph**, **RAG (ChromaDB)**, and **GPT-4o** — modeled after real enterprise implementations. Automatically resolves support queries, escalates when needed, and generates ServiceNow-style incident tickets.

---

## Architecture

```
User Query
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    LangGraph Agent Workflow                      │
│                                                                  │
│  [1] Analyze Query ──► [2] RAG Retrieval (ChromaDB)             │
│                               │                                  │
│                    ┌──────────┴──────────┐                       │
│                 KB Found?           No KB Found                  │
│                    │                    │                        │
│           [3] Generate           [4] Handle No                   │
│              Resolution              Knowledge                   │
│                    │                    │                        │
│           ┌────────┴───────┐            │                        │
│       Self-resolve?    Need Escalation  │                        │
│           │                │            │                        │
│     [6] Format        [5] Generate ◄───┘                        │
│        Response           Ticket                                 │
│                               │                                  │
│                       [6] Format Final Response                  │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
Structured JSON Response + Optional Incident Ticket
```

## Features

- **Stateful LangGraph workflow** — 6 nodes with conditional routing logic
- **RAG-powered knowledge retrieval** — ChromaDB vector store with OpenAI embeddings
- **Semantic chunking** — documents split with overlap for better retrieval
- **Auto-priority classification** — P1/P2/P3/P4 based on issue severity
- **ServiceNow-style ticket generation** — structured incident tickets with routing
- **FastAPI REST API** — production-ready with validation, health checks, and OpenAPI docs
- **8 KB articles** covering: VPN, passwords, hardware, M365, network, Intune, printers, software

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent Orchestration | LangGraph 0.2+ |
| LLM | GPT-4o (OpenAI) |
| Embeddings | text-embedding-3-small |
| Vector Store | ChromaDB (persistent) |
| API Framework | FastAPI |
| Language | Python 3.10+ |

## Quick Start

### 1. Clone and setup

```bash
git clone https://github.com/PoojaKantrod/enterprise-it-support-agent.git
cd enterprise-it-support-agent

python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 3. Run CLI (interactive mode)

```bash
python main.py
```

### 4. Run API server

```bash
uvicorn api.app:app --reload --port 8000
```

API docs available at: `http://localhost:8000/docs`

## API Usage

### Process a support query

```bash
curl -X POST http://localhost:8000/support \
  -H "Content-Type: application/json" \
  -d '{
    "query": "My VPN keeps disconnecting every 30 minutes",
    "user_id": "emp_12345"
  }'
```

### Response

```json
{
  "session_id": "uuid",
  "query": "My VPN keeps disconnecting every 30 minutes",
  "category": "Network",
  "intent": "troubleshoot_vpn",
  "can_self_resolve": true,
  "resolution_confidence": 0.87,
  "response": "I can help you fix the VPN disconnection issue...",
  "resolution_steps": [
    "Step 1: Check VPN client version...",
    "Step 2: Clear VPN cache..."
  ],
  "ticket": null,
  "escalated": false,
  "processing_time_ms": 4231,
  "timestamp": "2025-07-10T14:30:00"
}
```

### Search KB directly

```bash
curl "http://localhost:8000/kb/search?q=laptop+slow&n=3"
```

## Project Structure

```
enterprise-it-support-agent/
├── agent/
│   ├── graph.py          # LangGraph workflow definition
│   ├── nodes.py          # All 6 agent node functions
│   └── state.py          # AgentState TypedDict + Pydantic models
├── rag/
│   └── vector_store.py   # ChromaDB setup, ingestion, search
├── data/
│   └── knowledge_base.py # 8 IT KB articles + escalation rules
├── api/
│   └── app.py            # FastAPI application
├── main.py               # CLI entry point
├── requirements.txt
└── .env.example
```

## Sample Queries to Test

| Query | Expected Behavior |
|-------|------------------|
| "My VPN won't connect" | Self-resolves with VPN steps |
| "Forgot my password and account is locked" | Resolves with reset steps |
| "Laptop is completely dead, won't turn on" | Escalates → P2 ticket |
| "Lost my phone with company data" | Escalates → P1 ticket (urgent) |
| "How do I setup MFA on my new phone?" | Self-resolves with MFA steps |

## Key Design Decisions

- **Cosine similarity threshold (0.35/0.45)**: Two-tier relevance check prevents hallucination from low-quality KB matches
- **Document deduplication**: Only the best chunk per source document is returned to avoid noise
- **Query enrichment**: LLM-extracted keywords are appended to the raw query for better vector retrieval
- **Graceful fallback**: Queries with no KB match are handled empathetically and auto-escalated rather than failing

---

*Built by Pooja Kantrod | [LinkedIn](https://linkedin.com/in/poojakantrod)*
