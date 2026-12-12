# Verification
Use Lean 4.12.0 on PATH for the Lake library and basic checks. Set ARITHMOS_LEAN24 to a Lean 4.24.0 executable for identities, power sums and maps. Run python -m unittest discover -s tests -v and inspect skips. Lake checks the reusable lemmas separately. A generated theorem covers the encoded formula. Review the original wording and assumptions before claiming equivalence.
