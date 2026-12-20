#!/usr/bin/env python3
"""Local mock MCP server for tests. NOT Telegraph; returns canned data."""
import json, sys
for line in sys.stdin:
    req = json.loads(line)
    result = {"mock": True, "note": "local mock, no network, no payment"}
    if req.get("method") == "tools/call":
        result = {"content":[{"type":"text","text":"MOCK answer: division by zero when b is 0."}], "mock": True}
    print(json.dumps({"jsonrpc":"2.0","id":req.get("id"),"result":result}), flush=True)
