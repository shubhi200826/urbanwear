"""BasicStock MCP server. Run with: python server.py"""
import os, requests
from mcp.server.fastmcp import FastMCP

API_BASE=os.getenv("BASICSTOCK_API","http://127.0.0.1:5000")
AGENT_KEY=os.getenv("AGENT_API_KEY","demo-agent-key-change-me")
mcp=FastMCP("BasicStock Inventory")

def get_json(path):
    response=requests.get(API_BASE+path,headers={"X-Agent-Key":AGENT_KEY},timeout=10)
    response.raise_for_status()
    return response.json()

@mcp.tool()
def list_products() -> dict:
    """List product catalogue and available stock."""
    return get_json("/agent/products")

@mcp.tool()
def low_stock_products() -> dict:
    """List products with fewer than five units."""
    return get_json("/agent/inventory/low-stock")

@mcp.tool()
def inventory_dashboard() -> dict:
    """Get total product count, stock units and inventory value."""
    return get_json("/agent/dashboard")

if __name__=="__main__":
    mcp.run()
