import asyncio
from fastapi import FastAPI, Request
from sse_starlette.sse import EventSourceResponse
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("demo")
@mcp.tool()
def hello() -> str:
    return "world"

app = FastAPI()
# Let's inspect what mcp._mcp_server provides
from mcp.server import Server
server = mcp._mcp_server

from mcp.server.sse import SseServerTransport

@app.get("/mcp/sse")
async def handle_sse(request: Request):
    transport = SseServerTransport("/mcp/messages")
    async def run_server():
        await server.run( transport)
    asyncio.create_task(run_server())
    return transport.handle_sse(request) # Or similar

