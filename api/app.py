"""
FastAPI REST API — exposes the IT Support Agent as a
production-ready API with health checks, validation,
and structured JSON responses.
"""

import uuid
import time
import os
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from agent.graph import build_graph
from agent.state import AgentState
from rag.vector_store import ITKnowledgeBase

# ── App setup ────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Enterprise IT Support Agent",
    description=(
        "AI-powered IT support agent built with LangGraph + RAG. "
        "Analyzes support queries, searches the knowledge base, "
        "provides resolution steps, and auto-creates incident tickets."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Initialize KB and agent graph ────────────────────────────────────────────

print("[API] Initializing knowledge base and agent graph...")
knowledge_base = ITKnowledgeBase()
agent_graph = build_graph(knowledge_base)
print("[API] Agent ready.")


# ── Request / Response models ────────────────────────────────────────────────

class SupportRequest(BaseModel):
    query: str = Field(..., min_length=5, max_length=2000, description="The IT support query")
    user_id: Optional[str] = Field(None, description="Optional user identifier")

    class Config:
        json_schema_extra = {
            "example": {
                "query": "My VPN keeps disconnecting every 30 minutes and I can't stay connected",
                "user_id": "emp_12345"
            }
        }


class TicketSummary(BaseModel):
    ticket_id: str
    priority: str
    assigned_queue: str
    status: str
    expected_response: str


class SupportResponse(BaseModel):
    session_id: str
    query: str
    category: str
    intent: str
    can_self_resolve: bool
    resolution_confidence: float
    response: str
    resolution_steps: list
    ticket: Optional[TicketSummary]
    escalated: bool
    processing_time_ms: int
    timestamp: str


# ── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "enterprise-it-support-agent",
        "version": "1.0.0",
        "kb_documents": 8,
        "timestamp": datetime.now().isoformat()
    }


@app.post("/support", response_model=SupportResponse)
async def process_support_query(request: SupportRequest):
    """
    Process an IT support query through the LangGraph agent.
    
    The agent will:
    1. Analyze the query intent and category
    2. Search the knowledge base with RAG
    3. Generate resolution steps (if KB match found)
    4. Create an incident ticket (if escalation needed)
    5. Return a structured response
    """
    start_time = time.time()
    session_id = str(uuid.uuid4())
    
    # Build initial state
    initial_state: AgentState = {
        "user_query": request.query,
        "user_id": request.user_id,
        "session_id": session_id,
        "query_category": None,
        "query_intent": None,
        "query_keywords": None,
        "is_urgent": None,
        "kb_results": None,
        "has_relevant_kb": None,
        "relevance_threshold_met": None,
        "can_self_resolve": None,
        "resolution_steps": None,
        "resolution_confidence": None,
        "agent_response": None,
        "ticket": None,
        "ticket_required": None,
        "escalate": None,
        "escalation_reason": None,
        "workflow_step": "started",
        "error": None
    }
    
    try:
        # Run the agent graph
        final_state = agent_graph.invoke(initial_state)
        
        processing_ms = int((time.time() - start_time) * 1000)
        
        # Build ticket summary if one was created
        ticket_summary = None
        if final_state.get("ticket"):
            t = final_state["ticket"]
            from data.knowledge_base import ESCALATION_RULES
            ticket_summary = TicketSummary(
                ticket_id=t["ticket_id"],
                priority=t["priority"],
                assigned_queue=t["assigned_queue"],
                status=t["status"],
                expected_response=ESCALATION_RULES.get(t["priority"], {}).get("response_time", "TBD")
            )
        
        return SupportResponse(
            session_id=session_id,
            query=request.query,
            category=final_state.get("query_category", "Unknown"),
            intent=final_state.get("query_intent", "unknown"),
            can_self_resolve=final_state.get("can_self_resolve", False),
            resolution_confidence=round(final_state.get("resolution_confidence", 0.0), 2),
            response=final_state.get("agent_response", ""),
            resolution_steps=final_state.get("resolution_steps", []),
            ticket=ticket_summary,
            escalated=final_state.get("escalate", False),
            processing_time_ms=processing_ms,
            timestamp=datetime.now().isoformat()
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Agent processing failed",
                "message": str(e),
                "session_id": session_id
            }
        )


@app.get("/kb/search")
async def search_knowledge_base(q: str, n: int = 3):
    """
    Direct KB search endpoint — useful for debugging and testing retrieval.
    """
    if not q or len(q) < 3:
        raise HTTPException(status_code=400, detail="Query must be at least 3 characters")
    
    results = knowledge_base.search(q, n_results=n)
    return {
        "query": q,
        "results": results,
        "count": len(results)
    }


@app.post("/kb/reset")
async def reset_knowledge_base():
    """
    Reset and re-ingest the knowledge base.
    Use when KB documents are updated.
    """
    knowledge_base.reset()
    return {"message": "Knowledge base reset and re-ingested successfully"}
