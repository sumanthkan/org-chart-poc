"""
mcp_client.py — Thin async MCP client for the backend.

ALL tool calls from both the LLM agent path and the regex router go through here.
No sync wrappers needed — the calling code (agent_service + llm_agent) is already async.

Flow:
  caller → await call_mcp_tool(...) → /mcp/sse → mcp_server.py tool → org_service.py → DB
"""

import json
import logging
from typing import Any, Dict

from mcp import ClientSession
from mcp.client.sse import sse_client

logger = logging.getLogger(__name__)

MCP_SSE_URL = "http://localhost:8000/mcp/sse"


async def call_mcp_tool(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a named MCP tool and return the parsed JSON result.
    Must be called with `await` from an async context (FastAPI route or async service).

    Args:
        tool_name:  Name of the MCP tool (e.g. 'span_of_control').
        arguments:  Dict of arguments including 'session_id'.

    Returns:
        Parsed dict from the tool's JSON response.
    """
    logger.info("MCP CLIENT → calling tool: %s", tool_name)

    async with sse_client(MCP_SSE_URL) as streams:
        async with ClientSession(streams[0], streams[1]) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments)
            raw = result.content[0].text
            parsed = json.loads(raw)
            logger.info("MCP CLIENT ← result: render_type=%s", parsed.get("render_type"))
            return parsed
