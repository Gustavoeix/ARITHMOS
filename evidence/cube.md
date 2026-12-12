# ARITHMOS 1.1 research record

## Locked question

"Six divides n cubed minus n for every natural n."

a6d4066d581718e03435000dddea76dffc846eba97b3701783f39548c22e756b

## Scope

For every natural n including zero with 1 | n, 6 | ((0)*n^0 + (-1)*n^1 + (0)*n^2 + (1)*n^3)

Correspondence to the original wording is unreviewed. Literature status and originality remain uncertain.

## Executable result

LIBRARY_DERIVATION

Tested n = 1k for 0 ≤ k < 0. Period 6.

Increasing k by the period changes n by a multiple of the modulus. Integer polynomials preserve congruence, so a complete period suffices.

Each contributing lemma holds by its recorded complete period. On the target domain its polynomial agrees with the target modulo the indicated divisor by the recorded bridge remainders over a complete residue system. Their least common multiple gives the target modulus.

## Local lemma search

{"closed":true,"coverage":"local benchmark lemmas only","derived_modulus":6,"edges":[{"bridge_modulus":2,"bridge_remainders":[0,0],"certificate":[0,0],"contributes":2,"equivalent":false,"forward":false,"id":"even-product","lemma":{"coeff":[0,1,1],"modulus":2,"step":1},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"Consecutive integers have even product"},{"bridge_modulus":2,"bridge_remainders":[0,0],"certificate":[0,0],"contributes":2,"equivalent":false,"forward":false,"id":"parity","lemma":{"coeff":[0,-1,1],"modulus":2,"step":1},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"A natural square has the same parity as its base"},{"bridge_modulus":3,"bridge_remainders":[0,0,0],"certificate":[0,0,0],"contributes":3,"equivalent":false,"forward":false,"id":"cube","lemma":{"coeff":[0,-1,0,1],"modulus":3,"step":1},"missing":null,"reverse":true,"source":"arithmos/mathcore.py LIB v1","title":"Three divides n cubed minus n"},{"bridge_modulus":2,"bridge_remainders":[0,1],"certificate":[0,0],"contributes":1,"equivalent":false,"forward":false,"id":"even-square","lemma":{"coeff":[0,0,1],"modulus":4,"step":2},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"An even integer has square divisible by four"},{"bridge_modulus":2,"bridge_remainders":[0,1],"certificate":[0],"contributes":1,"equivalent":false,"forward":false,"id":"even-base","lemma":{"coeff":[0,1],"modulus":2,"step":2},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"An even integer is divisible by two"}],"novelty":"UNKNOWN","obligations":[],"references":{"conflict":false,"matches":[[{"domain":"Nat","name":"Nat.mul_mod","role":"background only","statement":"a * b % n = (a % n) * (b % n) % n","url":"https://github.com/leanprover/lean4/blob/dc2533473114/src/lean/Init/Data/Nat/Lemmas.lean#L563","version":"v4.12.0"}],[{"domain":"Nat","name":"Nat.add_mod","role":"background only","statement":"(a + b) % n = ((a % n) + (b % n)) % n","url":"https://github.com/leanprover/lean4/blob/dc2533473114/src/lean/Init/Data/Nat/Lemmas.lean#L577","version":"v4.12.0"}],[{"authors":"Devendra Prasad, Krishnan Rajkumar, A. Satyanarayana Reddy","location":"Theorem 2.1, p. 3, after Hensel (1896), reference 64","name":"A Survey on Fixed Divisors","pdf_sha256":"24efab1337505c810721c7b9aefb2292e8305dc2075b6039588f5b833f030b59","retrieved":"2026-12-12","role":"known method for Q(k)=P(step*k). The same gcd holds over N since 0,...,d are included.","statement":"For a nonzero integer polynomial of degree d the gcd over Z equals the gcd on d+1 consecutive inputs.","url":"https://arxiv.org/abs/1709.08026v7","version":"v7"}]],"providers":"offline cache only","status":"STATUS_UNCERTAIN"},"significance":{"external_impact":"unknown","related_lemmas":["even-product","parity","cube"]},"status":"STATUS_UNCERTAIN","tractability":{"degree":3,"residue_cases":6}}

## Dependency review

{"ancestors":{"target":[]},"descendants":{"target":[]},"dot":"digraph G {}","order":["target"],"review":[],"unresolved":[]}

## Formal receipts

[{"command":"lean Check.lean","dependencies":["Init"],"exit_status":0,"formal_sha256":"6ba491faf2cfde47a9080ef11ac10c984a097778d09282a480e6baf8c4025d82","independent_kernel":false,"kernel":"Lean (version 4.12.0, x86_64-unknown-linux-gnu, commit dc2533473114, Release)","logs":["'result' depends on axioms: [propext, Quot.sound]","'result' depends on axioms: [propext, Quot.sound]"],"mathlib":null,"proof_sha256":"c28ae5977058522896eebd94b854ff653658818c524638d4cc0f3536114e8657","sandbox":"fresh cwd only","scope":"generated formula only","statement":"a6d4066d581718e03435000dddea76dffc846eba97b3701783f39548c22e756b","time_ns":1797035939790564737}]

Human review required before publication.
