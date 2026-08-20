"""
CLI entry point — run the IT Support Agent interactively
without needing the API server. Great for testing and demos.

Usage:
    python main.py
    python main.py --query "My VPN keeps disconnecting"
"""

import os
import sys
import argparse
import json
import uuid
from dotenv import load_dotenv

load_dotenv()


def check_env():
    if not os.environ.get("OPENAI_API_KEY"):
        print("❌ ERROR: OPENAI_API_KEY not set in .env file")
        print("   Create a .env file with: OPENAI_API_KEY=your-key-here")
        sys.exit(1)


def run_query(query: str, show_details: bool = False):
    from rag.vector_store import ITKnowledgeBase
    from agent.graph import build_graph
    from agent.state import AgentState

    kb = ITKnowledgeBase()
    graph = build_graph(kb)

    initial_state: AgentState = {
        "user_query": query,
        "user_id": "cli_user",
        "session_id": str(uuid.uuid4()),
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

    print(f"\n{'='*60}")
    print(f"🤖 Enterprise IT Support Agent")
    print(f"{'='*60}")
    print(f"Query: {query}\n")

    result = graph.invoke(initial_state)

    print(f"\n{'─'*60}")
    print(f"📌 Category   : {result.get('query_category')}")
    print(f"🎯 Intent     : {result.get('query_intent')}")
    print(f"✅ Self-resolve: {result.get('can_self_resolve')}")
    print(f"💯 Confidence : {round(result.get('resolution_confidence', 0) * 100)}%")
    print(f"{'─'*60}\n")

    print("💬 Response:\n")
    print(result.get("agent_response", "No response generated"))

    if result.get("ticket"):
        t = result["ticket"]
        print(f"\n{'─'*60}")
        print(f"🎫 INCIDENT TICKET CREATED")
        print(f"{'─'*60}")
        print(f"  Ticket ID  : {t['ticket_id']}")
        print(f"  Priority   : {t['priority']} — {t['priority_reason']}")
        print(f"  Queue      : {t['assigned_queue']}")
        print(f"  Status     : {t['status'].upper()}")
        print(f"  Created    : {t['created_at']}")

    if show_details and result.get("kb_results"):
        print(f"\n{'─'*60}")
        print("📚 KB Articles Used:")
        for r in result["kb_results"][:2]:
            print(f"  • [{r['doc_id']}] {r['title']} (score: {r['relevance_score']})")

    print(f"\n{'='*60}\n")
    return result


def interactive_mode():
    print("\n🤖 Enterprise IT Support Agent — Interactive Mode")
    print("Type your IT issue and press Enter. Type 'quit' to exit.\n")

    from rag.vector_store import ITKnowledgeBase
    from agent.graph import build_graph

    # Load once, reuse across queries
    kb = ITKnowledgeBase()
    graph = build_graph(kb)

    while True:
        try:
            query = input("You: ").strip()
            if query.lower() in ("quit", "exit", "q"):
                print("Goodbye!")
                break
            if not query:
                continue
            run_query(query)
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    check_env()

    parser = argparse.ArgumentParser(description="Enterprise IT Support Agent CLI")
    parser.add_argument("--query", "-q", type=str, help="Run a single query and exit")
    parser.add_argument("--details", "-d", action="store_true", help="Show KB retrieval details")
    args = parser.parse_args()

    if args.query:
        run_query(args.query, show_details=args.details)
    else:
        interactive_mode()
