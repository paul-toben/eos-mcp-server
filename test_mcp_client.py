#!/usr/bin/env python3
"""Simple MCP client to test the server."""

import json
import subprocess
import sys

def send_request(proc, request_id, method, params=None):
    """Send an MCP request."""
    request = {
        "jsonrpc": "2.0",
        "id": request_id,
        "method": method
    }
    if params:
        request["params"] = params

    message = json.dumps(request) + "\n"
    proc.stdin.write(message)
    proc.stdin.flush()

    # Read response
    response_line = proc.stdout.readline()
    if response_line:
        return json.loads(response_line)
    return None

# Start the server
proc = subprocess.Popen(
    ["venv/bin/eos-mcp-server"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    bufsize=1
)

try:
    # Initialize
    print("Sending initialize request...", file=sys.stderr)
    resp = send_request(proc, 1, "initialize", {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "test-client", "version": "1.0"}
    })
    print(f"Initialize response: {json.dumps(resp, indent=2)}\n", file=sys.stderr)

    # List tools
    print("Sending tools/list request...", file=sys.stderr)
    resp = send_request(proc, 2, "tools/list")

    if resp and "result" in resp:
        tools = resp["result"].get("tools", [])
        print(f"\n✅ Found {len(tools)} tools:\n", file=sys.stderr)
        for tool in tools[:10]:  # Show first 10
            print(f"  - {tool.get('name')}: {tool.get('description', '')[:60]}...", file=sys.stderr)
        if len(tools) > 10:
            print(f"  ... and {len(tools) - 10} more", file=sys.stderr)
    else:
        print(f"Error: {resp}", file=sys.stderr)

finally:
    proc.terminate()
    proc.wait()
