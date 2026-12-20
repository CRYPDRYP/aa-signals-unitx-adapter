---
name: aa-signals
description: >-
  Live trading signal for one crypto symbol via the AA Signals paid MCP tool
  (BTC, ETH, TAO, etc.). Wraps the live streamable-HTTP endpoint
  https://signals.brobotapp.com/mcp tool `get_signal`. Payment is x402 —
  0.05 USDC on Base mainnet (eip155:8453). No API key, no secret, no local
  dependencies: the tool call itself is the authentication (pay-to-access).
  Use as a direction input BEFORE sizing a trade.
version: 0.1.0
license: UNLICENSED
metrics_endpoint: https://signals.brobotapp.com/api/revenue_status
---

# AA Signals (get_signal)

A thin, dependency-free wrapper that turns the paid AA Signals MCP tool into
a callable skill a UnitX-style agent can invoke before positioning.

## Usage

Call the `get_signal` MCP tool with one symbol:

```
get_signal(symbol="BTC")
```

The underlying endpoint is streamable HTTP:

```
POST https://signals.brobotapp.com/mcp
tool = get_signal
```

Returns a JSON blob identical to what the HTTP 402-unlocked REST endpoint
serves, e.g.:

```json
{
  "symbol": "BTC",
  "action": "long",
  "confidence": 0.37,
  "regime": "trending",
  ...
}
```

## Payment (x402, no credentials)

A first call returns an HTTP 402 payment-required challenge. The caller's
x402/MCP client signs an EIP-3009 transferWithAuthorization for **0.05 USDC
on Base mainnet (`eip155:8453`)** to pay to:

```
0x9B1b09caD288D90b4A0AcE7cA3f67462c88B6a6d
```

The facilitator (Coinbase CDP x402) verifies + settles; the buyer does not
need ETH. The signal is returned once the payment is settled on-chain. This
is exactly what our own test harness exercises — a single human-readable
example follows.

## Honest metrics (do not inflate)

As pulled from our public, unauthenticated counter
`GET https://signals.brobotapp.com/api/revenue_status` at build time:

- **7 settled calls** lifetime
- **$0.26 USDC** total revenue
- **0 external callers** — every one of the 7 is our own self-test wallet
  (6× BTC, 1× QNT). This is a live, real-money endpoint with real settlement,
  but it has NOT yet been used by any third party.

Free tier note: the ROUTE serves up to 3 calls/day per visitor for free
(bot-hardened, un-gameable) so a prospective user can see a real signal
without paying. Paid `get_signal` is the no-quota path.

## Zero-dependency guarantee

- No runtime pip packages. The `scripts/aa_signals_mcp.py` stdio shim is
  stdlib + `curl` (json, sys, subprocess).
- NOTE: the shim shells out to `curl`, not Python's `urllib`, because
  Cloudflare's bot-fight flags urllib's TLS/JA3 fingerprint with **HTTP 403
  error 1010** while curl passes cleanly (verified live against
  /mcp/). This cost a debugging cycle — do NOT "simplify" it back to urllib.
- Pointers to the live HTTP endpoint mean no server-side install at all for
  most clients; the stdio shim is provided for MCP-native transports.
- Also watch for the trailing-slash redirect: `/mcp` 307→`/mcp/`, and urllib
  won't re-POST a 307 (returns `HTTP 307 HTTPError`) — always use `/mcp/`.
- Follows the same pattern as `unitxfi/unitx-skills`: SKILL.md +
  zero-dependency operator.
