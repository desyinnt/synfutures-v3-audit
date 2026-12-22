# SynFutures V3 on Base: flash-loan price manipulation (21 December 2026)

Two transactions, one second apart, on two markets. An independent review from public data, with a read-only script that reproduces the on-chain evidence.

| | |
|---|---|
| What happened | With flash loans of 116.5 and 168.4 million USDC, the attacker moved two markets' internal prices and closed every position about 3% from the reference price |
| Loss | 610,252.38 USDC (measured) |
| Root cause | The markets settled large positions at a price that tiny trades could move. The exact contract rule is not confirmed |
| New here | Press reports mention only the first loan; the second transaction borrowed more and hit a second market |

- **[REPORT.md](REPORT.md)**: the full report, with timeline, evidence, root cause, findings and recommendations.
- **[evidence/](evidence/)**: the script's output (`evidence.json`, `run.log`).
- **[scripts/](scripts/)**: the script.

## Reproduce

Python 3.8 or later, standard library only. It takes about a minute.

```bash
python3 scripts/collect.py
```

The script only sends read requests to Base public nodes. It signs and sends no transaction. Balances and other live values change over time, and free public nodes sometimes limit requests; if that happens, run it again.

## Notes

- The implementation source was not available, so event fields were decoded from their layout.
- Times are UTC. The report marks which facts were measured on-chain and which were only reported by others.
- No claim is made about the identity of any person behind any address.
