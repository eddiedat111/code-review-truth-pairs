#!/usr/bin/env python3
"""Minimal MCP stdio client for the official Telegraph MCP server.

Gate: actually launching @telegraphprotocol/telegraph-protocol-mcp downloads
and runs third-party code and paid asks need Giang's Anjoman account/API key
or funded testnet wallet. This client is tested against a local mock only;
it refuses to launch the real package unless TELEGRAPH_MCP_APPROVED=1.
"""
import json, os, subprocess, sys

class MCPClient:
    def __init__(self, cmd):
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.id = 0
    def call(self, method, params=None):
        self.id += 1
        self.p.stdin.write(json.dumps({"jsonrpc":"2.0","id":self.id,"method":method,"params":params or {}})+"\n")
        self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())
    def ask(self, question):
        return self.call("tools/call", {"name":"telegraph_ask","arguments":{"question":question}})
    def close(self):
        self.p.stdin.close(); self.p.wait(timeout=5)

def main():
    if os.environ.get("TELEGRAPH_MCP_APPROVED") != "1":
        print("GATE: set TELEGRAPH_MCP_APPROVED=1 only after Giang approves running the official MCP package and provides account/key or funded testnet wallet.")
        return 2
    cmd = ["npx","-y","@telegraphprotocol/telegraph-protocol-mcp@latest"]
    c = MCPClient(cmd)
    print(c.call("initialize", {"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"telegraph-eval","version":"0.1.0"}}))
    print(c.ask(sys.argv[1] if len(sys.argv)>1 else "Review this Go code: func div(a,b int) int { return a/b }"))
    c.close(); return 0

if __name__ == "__main__":
    raise SystemExit(main())
