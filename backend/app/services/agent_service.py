"""
agent_service.py — Pure async intent router.

Parses natural language via regex and dispatches to MCP tools.
All calls are async — no event loop conflicts with uvicorn.

Flow:
  await process_chat_message(...)
    → regex intent detection
    → await call_mcp_tool(...)  ← goes through MCP, not direct function calls
    → /mcp/sse
    → mcp_server.py tool
    → org_service.py
    → DB
"""

import re
from typing import Dict, Any

from .mcp_client import call_mcp_tool


async def process_chat_message(db, session_id: str, message: str) -> Dict[str, Any]:
    """
    Async regex-based intent router.
    All tool invocations go through MCP (call_mcp_tool).
    """
    msg = message.lower().strip()

    # --- 1. Move Employee ---
    move_match = re.search(r"move\s+(.+)\s+(?:to|under)\s+(.+)", msg)
    if move_match:
        return await call_mcp_tool("move_employee", {
            "session_id": session_id,
            "emp_name": move_match.group(1).strip(),
            "mgr_name": move_match.group(2).strip(),
        })

    # --- 2. Count Subordinates ---
    count_match = (
        re.search(r"count.*subordinates.*of\s+(.+)", msg) or
        re.search(r"how many.*subordinates does\s+(.+)\s+have", msg) or
        re.search(r"total.*team.*(?:size|under|of)\s+(.+)", msg) or
        re.search(r"team size.*(?:under|of)\s+(.+)", msg)
    )
    if count_match:
        return await call_mcp_tool("count_subordinates", {
            "session_id": session_id,
            "emp_name": count_match.group(1).strip(" ?"),
        })

    # --- 3. Span of Control ---
    span_match = (
        re.search(r"span of control.*of\s+(.+)", msg) or
        re.search(r"how many.*(?:direct\s+)?reports? does\s+(.+)\s+have", msg) or
        re.search(r"(?:direct reports?|reports?) (?:to|of|for)\s+(.+)", msg)
    )
    if span_match:
        return await call_mcp_tool("span_of_control", {
            "session_id": session_id,
            "emp_name": span_match.group(1).strip(" ?"),
        })

    # --- 4. Org Insights / Overview ---
    if any(k in msg for k in ["insight", "summary", "metrics", "overview", "stats", "snapshot"]):
        return await call_mcp_tool("org_insights", {"session_id": session_id})

    # --- 5. Show Org Chart (subtree or full) ---
    chart_name_match = None
    patterns = [
        r"(?:show|display|get|view).*?(?:org chart|graph|subtree|hierarchy|team|reports)\s+(?:for|under|of)\s+([a-zA-Z\s]+)",
        r"(?:show|display|get|view).*?\b([a-zA-Z\s]+)(?:'s)?\s+(?:graph|org chart|subtree|hierarchy|team|reports)",
    ]
    for p in patterns:
        m = re.search(p, msg)
        if m:
            clean_name = m.group(1).strip()
            if clean_name.startswith("only "):
                clean_name = clean_name.replace("only ", "", 1).strip()
            if clean_name not in ["the", "my", "our", "an", "a", "all", "org", "entire"]:
                chart_name_match = clean_name
                break

    if chart_name_match:
        return await call_mcp_tool("show_org_chart", {
            "session_id": session_id,
            "emp_name": chart_name_match,
        })

    if any(k in msg for k in ["show", "display", "graph", "chart", "hierarchy", "team"]):
        return await call_mcp_tool("show_org_chart", {"session_id": session_id})

    # --- Fallback ---
    return {
        "answer": (
            "I didn't understand that. Try:\n"
            "- 'show org chart'\n"
            "- 'overview of the org'\n"
            "- 'move [Person A] to [Person B]'\n"
            "- 'how many direct reports does [Name] have?'\n"
            "- 'count subordinates of [Name]'"
        ),
        "render_type": "text",
        "data": {},
    }
