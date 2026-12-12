# Verification
Use Lean 4.12.0 on PATH for the Lake library and basic checks. Set ARITHMOS_LEAN24 to a Lean 4.24.0 executable for identities, power sums and maps. Run python -m unittest discover -s tests -v and inspect skips. Lake checks the reusable lemmas separately. A generated theorem covers the encoded formula. Review the original wording and assumptions before claiming equivalence.

[Claim review and revision](../../skills/arithmos/references/commands.md#recompute-claim-evidence) includes stale-edit protection. Keep the previous fingerprint to detect intervening changes. Claim receipts describe recomputed arithmetic and dependencies. Lean kernel receipts are separate.
