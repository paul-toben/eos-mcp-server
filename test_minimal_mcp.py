#!/usr/bin/env python3
"""Minimal MCP server test."""

import sys
from mcp.server.fastmcp import FastMCP

print("Creating FastMCP server...", file=sys.stderr)
mcp = FastMCP("test-server")

@mcp.tool()
def hello(name: str) -> str:
    """Say hello."""
    return f"Hello, {name}!"

print("Running server...", file=sys.stderr)
try:
    mcp.run(transport="stdio")
except Exception as e:
    print(f"Error: {e}", file=sys.stderr)
    import traceback
    traceback.print_exc(file=sys.stderr)
