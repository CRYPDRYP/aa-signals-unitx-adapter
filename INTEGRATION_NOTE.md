# AA Signals ↔ UnitX external adapter — integration note

A companion (external-provider) skill/package that exposes the live AA
Signals paid `get_signal` tool to UnitX-style agents as a callable direction
input **before sizing**. It does NOT touch the unitx core server —
consistent with `unitxfi/unitx-mcp#1` (not_planned) where the maintainer
invited external providers to integrate via the partner/builder ecosystem.

## What this package is

- `SKILL.md` — Anthropic open-standard skill metadata + usage, matching the
  `npx skills add` format used by `unitxfi/unitx-skills`.
- `scripts/aa_signals_mcp.py` — a zero-dependency (stdlib-only) stdio MCP
  shim forwarding `get_signal` to the live streamable-HTTP endpoint. No pip,
  no runtime deps, no secrets.
- Honest metrics baked in, sourced from the public counter
  (`/api/revenue_status`): **7 settled calls / $0.26 USDC, all self-test,
  zero external callers** — deliberately not inflated.

## The live endpoint (already running, verified)

```
POST https://signals.brobotapp.com/mcp        (MCP streamable HTTP, tool get_signal)
GET  https://signals.brobotapp.com/v1/signal/BTC   (REST; first call = real HTTP 402 challenge)
GET  https://signals.brobotapp.com/.well-known/mcp (discovery: name, tool, payment config)
GET  https://signals.brobotapp.com/api/track_record (public backtest methodology + head-to-head)
```

Payment: x402, **0.05 USDC on Base mainnet (eip155:8453)**, pay to
`0x9B1b09caD288D90b4A0AcE7cA3f67462c88B6a6d`. Buyer is gasless
(facilitator-relayed EIP-3009 transferWithAuthorization). No API key — the
paid tool call itself is the auth.

## Honest status of the on-chain revshare registration (ERC-8004)

**This package + the PR is the executable path today; the on-chain revshare
registration is NOT yet executable and needs real decisions, not fabrication:**

1. `ContractGenesisSiliconPass` is `PENDING_MAINNET_DEPLOYMENT` — address is
   `null`, chain 42161. `econ_register_builder_code` cannot run against a
   live contract that isn't deployed yet.
2. Registration requires a wallet signature (EIP-712) from a signing wallet —
   no signed-signing tooling is wired up / no signing key decision made.

So: the **integration PR + fee/register intent** is ready to submit; the
**on-chain revshare registration** is a hard blocker on our side too until
(a) the Genesis contract is deployed and (b) we pick a signing wallet. Both
are upstream infrastructure decisions, not something to fake.

## Suggested PR title / ask

> "External adapter: AA Signals paid `get_signal` as a UnitX skill (x402, no
> keys, honest live metrics) + track request for builder revshare registration
> once `ContractGenesisSiliconPass` deploys."

Happy to adjust depth, licensing (currently UNLICENSED pending review), or
drop it into the partners directory once the maintainer prefers a layout.
