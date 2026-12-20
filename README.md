# AA Signals — UnitX external adapter (get_signal)

A self-contained, zero-dependency companion package that exposes the live
**AA Signals** paid `get_signal` MCP tool as a callable direction input for
UnitX-style agents — matching the external-provider integration pattern
documented by the `unitxfi/unitx-mcp` maintainer (external adapters live next
to the core server, not inside it).

## Files

| Path | Purpose |
|------|---------|
| `SKILL.md` | Anthropic open-standard skill metadata + usage (matches `npx skills add` format). Contains the **honest** live metrics. |
| `scripts/aa_signals_mcp.py` | Zero-dependency (stdlib + `curl`) stdio MCP shim forwarding `get_signal` to the live streamable-HTTP endpoint. |
| `INTEGRATION_NOTE.md` | The integration / PR note for the UnitX discussion, incl. the on-chain revshare registration blocker. |

## Live endpoint (verified working, real money)

```
POST https://signals.brobotapp.com/mcp/     tool get_signal  ($0.05 USDC, Base mainnet)
GET  https://signals.brobotapp.com/.well-known/mcp   (discovery: name, tool, payment config)
GET  https://signals.brobotapp.com/api/revenue_status (public, no-secrets revenue counter)
GET  https://signals.brobotapp.com/api/track_record   (public backtest methodology)
```

Payment: x402, **0.05 USDC on Base mainnet (`eip155:8453`)**, pay to
`0x9B1b09caD288D90b4A0AcE7cA3f67462c88B6a6d`. Buyer is gasless
(facilitator-relayed EIP-3009 transferWithAuthorization). No API key — the
paid tool call IS the auth.

## Honest metrics (do not inflate)

From `/api/revenue_status` at build time: **7 settled calls / $0.26 USDC
lifetime — every one our own self-test wallet (6× BTC, 1× QNT). Zero external
callers.** Live and real-money, but not yet used by any third party. FREE
tier: the REST route serves up to 3 calls/day per visitor free (bot-hardened)
so a prospect can see a real signal without paying.

## Test it

```bash
# handshake + tool list
printf '%s\n%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' \
  | python3 scripts/aa_signals_mcp.py

# forward a real get_signal (returns the genuine x402 402 payment challenge)
printf '%s\n' \
  '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"get_signal","arguments":{"symbol":"BTC"}}}' \
  | python3 scripts/aa_signals_mcp.py
```

## License
UNLICENSED pending org review — see INTEGRATION_NOTE.md.
