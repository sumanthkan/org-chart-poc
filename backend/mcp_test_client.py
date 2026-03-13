import asyncio
import os
from mcp import ClientSession
from mcp.client.sse import sse_client

async def test_mcp_endpoints():
    url = "http://localhost:8000/mcp/sse"
    print(f"Connecting to MCP Streamable HTTP explicitly at {url}...")
    try:
        async with sse_client(url) as streams:
            print("Successfully opened SSE stream! Initializing session...")
            async with ClientSession(streams[0], streams[1]) as session:
                await session.initialize()
                print("Session initialized successfully!")
                
                print("\nFetching available tools...")
                tools = await session.list_tools()
                for tool in tools.tools:
                    print(f" - {tool.name}: {tool.description}")
                
                print("\nAttempting to call 'org_insights' tool...")
                result = await session.call_tool("org_insights", {"session_id": "test_session_123"})
                print(f"Result: {result.content}")
                
    except Exception as e:
        print(f"Connection or execution failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_mcp_endpoints())
