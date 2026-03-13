import inspect
from mcp.server.sse import SseServerTransport
print("connect_sse:", inspect.signature(SseServerTransport.connect_sse))
print("handle_post_message:", inspect.signature(SseServerTransport.handle_post_message))
