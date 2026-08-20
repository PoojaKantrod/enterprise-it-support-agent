"""
LangGraph nodes — each function represents one step in the
IT support agent workflow. Nodes are pure functions that
receive state, do work, and return state updates.
"""

import os
import json
import uuid
from datetime import datetime
from typing import Any, Dict

from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from agent.state import AgentState, IncidentTicket
from data.knowledge_base import ESCALATION_RULES

# ── LLM setup ────────────────────────────────────────────────────────────────

def get_llm(temperature: float = 0.0) -> ChatOpenAI:
    return ChatOpenAI(
        model="gpt-4o",
        temperature=temperature,
        api_key=os.environ.get("OPENAI_API_KEY")
    )


def _parse_json(text: str) -> dict:
    """Strip markdown fences before parsing LLM JSON responses."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())


# ── Node 1: Query Analyzer ────────────────────────────────────────────────────

def analyze_query(state: AgentState) -> Dict[str, Any]:
    print(f"\n[NODE] analyze_query — '{state['user_query']}'")

    llm = get_llm()
    prompt = f"""You are an IT support query analyzer. Analyze the following IT support query.

User Query: "{state['user_query']}"

Return a JSON object with exactly these fields:
{{
  "category": "one of: Network, Identity & Access, Hardware, Software, Productivity, Mobile, Security, Other",
  "intent": "short snake_case description e.g. troubleshoot_vpn, reset_password, fix_slow_laptop",
  "keywords": ["list", "of", "3-6", "key", "search", "terms"],
  "is_urgent": true or false,
  "urgency_reason": "why urgent or null if not urgent"
}}

Return ONLY the JSON object, no other text."""

    response = llm.invoke([HumanMessage(content=prompt)])

    try:
        data = _parse_json(response.content)
    except (json.JSONDecodeError, IndexError):
        data = {
            "category": "Other",
            "intent": "general_support",
            "keywords": state["user_query"].split()[:5],
            "is_urgent": False,
            "urgency_reason": None
        }

    return {
        "query_category": data.get("category", "Other"),
        "query_intent": data.get("intent", "general_support"),
        "query_keywords": data.get("keywords", []),
        "is_urgent": data.get("is_urgent", False),
        "workflow_step": "query_analyzed"
    }


# ── Node 2: Knowledge Base Retriever ─────────────────────────────────────────

def retrieve_knowledge(state: AgentState, knowledge_base) -> Dict[str, Any]:
    print(f"[NODE] retrieve_knowledge — category: {state.get('query_category')}")

    keywords = state.get("query_keywords", [])
    enriched_query = f"{state['user_query']} {' '.join(keywords)}"

    results = knowledge_base.search(enriched_query, n_results=4)

    RELEVANCE_THRESHOLD = 0.35
    relevant_results = [r for r in results if r["relevance_score"] >= RELEVANCE_THRESHOLD]

    has_relevant = len(relevant_results) > 0
    threshold_met = has_relevant and relevant_results[0]["relevance_score"] >= 0.45

    print(f"[NODE] retrieve_knowledge — found {len(relevant_results)} relevant docs "
          f"(top score: {relevant_results[0]['relevance_score'] if relevant_results else 0})")

    return {
        "kb_results": relevant_results,
        "has_relevant_kb": has_relevant,
        "relevance_threshold_met": threshold_met,
        "workflow_step": "knowledge_retrieved"
    }


# ── Node 3: Resolution Generator ─────────────────────────────────────────────

def generate_resolution(state: AgentState) -> Dict[str, Any]:
    print(f"[NODE] generate_resolution")

    llm = get_llm(temperature=0.1)
    kb_results = state.get("kb_results", [])

    context_parts = []
    for result in kb_results[:3]:
        context_parts.append(
            f"[{result['doc_id']}] {result['title']} (relevance: {result['relevance_score']})\n"
            f"{result['content']}"
        )
    context = "\n\n---\n\n".join(context_parts)

    prompt = f"""You are an expert IT support engineer at a large enterprise company.

User Issue: "{state['user_query']}"
Category: {state.get('query_category', 'Unknown')}
Urgent: {state.get('is_urgent', False)}

Relevant Knowledge Base Articles:
{context}

Based on the KB articles above, provide a resolution. Return a JSON object:
{{
  "can_self_resolve": true or false,
  "confidence": 0.0 to 1.0,
  "resolution_steps": [
    "Step 1: ...",
    "Step 2: ...",
    "Step 3: ..."
  ],
  "response": "A clear, professional, empathetic response to the user (2-4 sentences intro before the steps)",
  "ticket_required": true or false,
  "ticket_required_reason": "why a ticket is needed, or null",
  "priority": "P1, P2, P3, or P4",
  "priority_reason": "explain the priority level"
}}

Rules:
- can_self_resolve = true if the user can follow the steps themselves to fix it (VPN, password, software, connectivity = almost always true)
- can_self_resolve = false ONLY if the issue needs physical hardware repair, on-site IT visit, or backend admin access the user cannot do
- ticket_required = true ONLY when can_self_resolve is false — if user can self-resolve, set ticket_required = false
- Be empathetic and professional — the user is frustrated

Return ONLY the JSON object, no markdown fences."""

    response = llm.invoke([HumanMessage(content=prompt)])

    try:
        data = _parse_json(response.content)
    except (json.JSONDecodeError, IndexError):
        data = {
            "can_self_resolve": False,
            "confidence": 0.3,
            "resolution_steps": ["Please contact IT support for assistance."],
            "response": "I wasn't able to find a specific solution. Let me connect you with an IT specialist.",
            "ticket_required": True,
            "ticket_required_reason": "No automated resolution available",
            "priority": "P3",
            "priority_reason": "Standard escalation"
        }

    return {
        "can_self_resolve": data.get("can_self_resolve", False),
        "resolution_confidence": data.get("confidence", 0.5),
        "resolution_steps": data.get("resolution_steps", []),
        "agent_response": data.get("response", ""),
        "ticket_required": data.get("ticket_required", False),
        "escalate": not data.get("can_self_resolve", True),
        "escalation_reason": data.get("ticket_required_reason"),
        "workflow_step": "resolution_generated"
    }


# ── Node 4: No-Knowledge Fallback ─────────────────────────────────────────────

def handle_no_knowledge(state: AgentState) -> Dict[str, Any]:
    print(f"[NODE] handle_no_knowledge — escalating")

    llm = get_llm(temperature=0.2)

    prompt = f"""You are an IT support agent. The user has an issue that isn't covered 
in our knowledge base. Generate a professional, empathetic response.

User Issue: "{state['user_query']}"
Category: {state.get('query_category', 'Unknown')}

Tell them:
1. You understand their issue
2. This needs specialist attention
3. You're creating a ticket and they'll be contacted within 2-4 hours

Keep it to 3-4 sentences. Be warm and professional."""

    response = llm.invoke([HumanMessage(content=prompt)])

    return {
        "can_self_resolve": False,
        "resolution_confidence": 0.0,
        "resolution_steps": [],
        "agent_response": response.content,
        "ticket_required": True,
        "escalate": True,
        "escalation_reason": "No knowledge base article found for this issue",
        "workflow_step": "no_knowledge_handled"
    }


# ── Node 5: Ticket Generator ───────────────────────────────────────────────────

def generate_ticket(state: AgentState) -> Dict[str, Any]:
    print(f"[NODE] generate_ticket")

    llm = get_llm()

    steps_text = "\n".join(state.get("resolution_steps", []))
    kb_titles = [r["title"] for r in (state.get("kb_results") or [])[:2]]

    prompt = f"""Generate a ServiceNow IT incident ticket.

User Query: "{state['user_query']}"
Category: {state.get('query_category', 'General')}
Resolution Attempted: {state.get('escalation_reason', 'Automated resolution insufficient')}
Steps Already Provided to User: {steps_text if steps_text else 'None'}
KB Articles Referenced: {', '.join(kb_titles) if kb_titles else 'None'}

Return a JSON object:
{{
  "short_description": "Concise one-line description (max 80 chars)",
  "detailed_description": "Full description for the IT agent (2-3 sentences)",
  "category": "{state.get('query_category', 'General')}",
  "subcategory": "specific subcategory",
  "priority": "P1, P2, P3, or P4",
  "priority_reason": "brief reason for this priority",
  "assigned_queue": "one of: critical-incidents, high-priority, standard, low-priority",
  "resolution_attempted": "summary of what was tried"
}}

Return ONLY the JSON object, no markdown fences."""

    response = llm.invoke([HumanMessage(content=prompt)])

    try:
        data = _parse_json(response.content)
    except (json.JSONDecodeError, IndexError):
        data = {
            "short_description": state["user_query"][:80],
            "detailed_description": f"User reported: {state['user_query']}",
            "category": state.get("query_category", "General"),
            "subcategory": None,
            "priority": "P3",
            "priority_reason": "Standard support request",
            "assigned_queue": "standard",
            "resolution_attempted": "Automated KB search performed"
        }

    ticket = IncidentTicket(
        ticket_id=f"INC{datetime.now().strftime('%Y%m%d%H%M%S')}",
        created_at=datetime.now().isoformat(),
        short_description=data.get("short_description", state["user_query"][:80]),
        detailed_description=data.get("detailed_description", ""),
        category=data.get("category", state.get("query_category", "General")),
        subcategory=data.get("subcategory"),
        priority=data.get("priority", "P3"),
        priority_reason=data.get("priority_reason", ""),
        assigned_queue=data.get("assigned_queue", "standard"),
        resolution_attempted=data.get("resolution_attempted", ""),
        steps_provided=state.get("resolution_steps", []),
        user_query=state["user_query"],
        escalation_required=True,
        status="new"
    )

    print(f"[NODE] generate_ticket — created {ticket.ticket_id} ({ticket.priority})")

    return {
        "ticket": ticket.dict(),
        "workflow_step": "ticket_generated"
    }


# ── Node 6: Response Formatter ─────────────────────────────────────────────────

def format_final_response(state: AgentState) -> Dict[str, Any]:
    print(f"[NODE] format_final_response")

    ticket = state.get("ticket")
    steps = state.get("resolution_steps", [])
    base_response = state.get("agent_response", "")

    if steps:
        steps_text = "\n\n🔧 Recommended Steps:\n" + "\n".join(f"{s}" for s in steps)
    else:
        steps_text = ""

    if ticket:
        ticket_info = (
            f"\n\n📋 Support Ticket Created\n"
            f"- Ticket ID: {ticket['ticket_id']}\n"
            f"- Priority: {ticket['priority']} — {ESCALATION_RULES.get(ticket['priority'], {}).get('description', '')}\n"
            f"- Queue: {ticket['assigned_queue']}\n"
            f"- Expected response: {ESCALATION_RULES.get(ticket['priority'], {}).get('response_time', 'TBD')}\n"
            f"- Status: {ticket['status'].upper()}"
        )
    else:
        ticket_info = ""

    full_response = f"{base_response}{steps_text}{ticket_info}"

    return {
        "agent_response": full_response,
        "workflow_step": "completed"
    }