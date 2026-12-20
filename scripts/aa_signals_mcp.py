#!/usr/bin/env python3
"""
AA Signals -- zero-dependency stdio MCP shim for the `get_signal` tool.

Bridges a minimal JSON-RPC-ish MCP JSONL exchange on stdin/stdout to the live
AA Signals streamable-HTTP endpoint (https://signals.brobotapp.com/mcp).

The remote tool performs its OWN x402 payment handshake (0.05 USDC / Base
mainnet) and returns the signal in the `structuredContent`. This shim only
forwards arguments and returns the result string -- no credentials, no keys.

Stdlib only (json, urllib.request, sys). No pip install.
"""

from __future__ import annotations

import json
import sys

ENDPOINT = "https://signals.brobotapp.com/mcp/"  # trailing slash: /mcp 307-redirects and urllib won't re-POST


def _invoke(symbol: str) -> str:
    """Forward one get_signal call to the live MCP endpoint via curl.

    Uses subprocess+curl (not urllib) because Cloudflare's bot-fight flags
    urllib's TLS/JA3 fingerprint with HTTP 403 error 1010, while curl --
    present on macOS and every mainstream Linux -- passes cleanly (verified:
    curl POST to /mcp/ returns 200). This keeps the package stdlib-only with
    no pip deps; it just assumes a curl binary exists (nearly universal).
    """
    import shutil
    import subprocess

    if shutil.which("curl") is None:
        return json.dumps({"isError": True, "error": "curl not found on PATH"})

    body = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "get_signal", "arguments": {"symbol": symbol}},
    })
    result = subprocess.run(
        [
            "curl", "-sS", "-m", "60", "-X", "POST", ENDPOINT,
            "-H", "Content-Type: application/json",
            "-H", "Accept: application/json, text/event-stream",
            "-d", body,
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return json.dumps({"isError": True, "error": result.stderr.strip()})
    return result.stdout


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        method = msg.get("method")
        if method == "initialize":
            sys.stdout.write(json.dumps({
                "jsonrpc": "2.0",
                "id": msg.get("id"),
                "result": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "aa-signals", "version": "0.1.0"},
                },
            }) + "\n")
        elif method == "tools/list":
            sys.stdout.write(json.dumps({
                "jsonrpc": "2.0",
                "id": msg.get("id"),
                "result": {"tools": [{
                    "name": "get_signal",
                    "description": "Get a live, paid trading signal for a symbol (BTC, ETH, TAO). $0.05 USDC per call, Base mainnet via x402. No API key.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {"symbol": {"type": "string"}},
                        "required": ["symbol"],
                    },
                }]},
            }) + "\n")
        elif method == "tools/call":
            args = (msg.get("params") or {}).get("arguments") or {}
            symbol = args.get("symbol", "")
            result = _invoke(symbol)
            out = {
                "jsonrpc": "2.0",
                "id": msg.get("id"),
                "result": {"content": [{"type": "text", "text": result}]},
            }
            sys.stdout.write(json.dumps(out) + "\n")
        else:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg.get("id"), "result": {}}) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
