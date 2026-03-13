"""
llm_agent.py — LLM Agent using OpenAI with MCP tool calling.

The OpenAI path discovers and calls MCP tools via SSE.
If OpenAI fails (quota, network), falls back to the async regex router.
"""

import asyncio
import json
import os
from typing import Dict, Any

from openai import AsyncOpenAI
from mcp import ClientSession
from mcp.client.sse import sse_client
from dotenv import load_dotenv

# Import async fallback router
from . import agent_service

load_dotenv()

MCP_SSE_URL = "http://localhost:8000/mcp/sse"
OPENAI_MODEL = "gpt-4o"


def _mcp_tool_to_openai_function(tool) -> Dict[str, Any]:
    """Convert an MCP tool schema to OpenAI tool format, hiding session_id."""
    schema = tool.inputSchema or {}
    props = dict(schema.get("properties", {}))
    required = list(schema.get("required", []))
    props.pop("session_id", None)
    if "session_id" in required:
        required.remove("session_id")

    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description or "",
            "parameters": {
                "type": "object",
                "properties": props,
                "required": required,
            },
        },
    }


async def _run_agent(message: str, session_id: str, db: Any) -> Dict[str, Any]:
    """Core async agent loop using OpenAI + MCP, with async regex fallback."""
    api_key = os.environ.get("OPENAI_API_KEY", "")

    if not api_key:
        # No key — use async regex router (also routes through MCP)
        return await agent_service.process_chat_message(db, session_id, message)

    client = AsyncOpenAI(api_key=api_key)

    async def _execute_mcp_flow():
        async with sse_client(MCP_SSE_URL) as streams:
            async with ClientSession(streams[0], streams[1]) as mcp_session:
                await mcp_session.initialize()

                # 1. Discover tools
                tools_response = await mcp_session.list_tools()
                openai_tools = [_mcp_tool_to_openai_function(t) for t in tools_response.tools]

                # 2. Ask OpenAI to pick a tool
                response = await client.chat.completions.create(
                    model=OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": (
                            "You are an assistant for an organization chart application. "
                            "Use the provided tools to answer questions about employees, "
                            "hierarchies, and org metrics. Always call a tool."
                        )},
                        {"role": "user", "content": message},
                    ],
                    tools=openai_tools,
                    tool_choice="auto",
                )

                choice = response.choices[0].message

                if not choice.tool_calls:
                    return {
                        "answer": choice.content or "I'm not sure how to help with that.",
                        "render_type": "text",
                        "data": {}
                    }

                # 3. Execute the chosen tool via MCP
                tool_call = choice.tool_calls[0]
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)
                tool_args["session_id"] = session_id  # inject server-side

                result = await mcp_session.call_tool(tool_name, tool_args)
                raw = result.content[0].text
                return json.loads(raw)

    try:
        return await _execute_mcp_flow()
    except BaseException as e:
        print(f"OpenAI Agent failure ({type(e).__name__}): {e}. Falling back to regex router.")
        return await agent_service.process_chat_message(db, session_id, message)
