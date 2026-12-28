import sys
import json
from pathlib import Path
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

ROOT = Path(__file__).resolve().parents[1]

def new_client():
    return Client(StdioTransport(command=sys.executable,
                                 args=["-m","mcp_server.server"], cwd=str(ROOT)))

async def search(client, query):
    result = await client.call_tool("search_knowledge", {"query":query})
    # FastMCP returns list results either in .data or structured result wrapper;
    # the text-block fallback covers protocol versions without structured data.
    if getattr(result, "is_error", False):
        raise RuntimeError("MCP tool error")
    structured = getattr(result, "structured_content", None)
    if isinstance(structured, dict) and isinstance(structured.get("result"), list):
        return structured["result"]
    data = getattr(result, "data", None)
    if isinstance(data, dict):
        data = data.get("result", data)
    if isinstance(data, list) and all(isinstance(x,dict) for x in data):
        return data
    blocks = []
    for block in result.content:
        if hasattr(block, "text"):
            val = json.loads(block.text)
            blocks.extend(val if isinstance(val, list) else [val])
    if not blocks or not all(isinstance(x,dict) and "id" in x for x in blocks):
        raise RuntimeError("Unexpected MCP knowledge response")
    return blocks
