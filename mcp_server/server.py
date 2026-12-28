"""A self-built MCP server, served via stdio, not a direct Python call."""
from fastmcp import FastMCP
from app.rag import retrieve

mcp = FastMCP("enterprise-fraud-knowledge")

@mcp.tool
def search_knowledge(query: str) -> list[dict]:
    """Search internal training knowledge for top 3 cited fraud references."""
    return retrieve(query, 3)

if __name__ == "__main__":
    mcp.run(transport="stdio", show_banner=False)
