# Security-scan gold corpus with vulnerable and fixed twins

Verifier · `verifier:security-scan-gold-corpus-with-vulnerable-and-fixed-twins`

Offline eval for a code security auditor: each gold case has a vulnerable and a fixed fixture, findings match by rule plus semantic anchor, and release needs precision 0.95, recall 0.85 and exact-severity 0.85.

- Source: https://github.com/nousresearch/hermes-official-plugins/blob/HEAD/hermes-security/evals/harness.py
- Also called: finding precision recall, security eval corpus, vulnerable fixed pairs

## Links

- part of [Hermes official plugins](../repo/nousresearch--hermes-official-plugins.md) (`repo:nousresearch/hermes-official-plugins`)
- verifies [Audit security findings against a concrete trust boundary](../method/audit-security-findings-against-a-concrete-trust-boundary.md) (`method:audit-security-findings-against-a-concrete-trust-boundary`)
