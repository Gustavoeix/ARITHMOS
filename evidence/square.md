# ARITHMOS 1.1 research record

## Locked question

"Is every natural square divisible by four?"

0f3148ec00415859157dac9fcc045d8fadd1f8732e91fa302a6281aa66198270

## Scope

For every natural n including zero with 1 | n, 4 | ((0)*n^0 + (0)*n^1 + (1)*n^2)

Correspondence to the original wording is unreviewed. Literature status and originality remain uncertain.

## Executable result

REFUTED

Tested n = 1k for 0 ≤ k < 2. Period 4.

Increasing k by the period changes n by a multiple of the modulus. Integer polynomials preserve congruence, so a complete period suffices.

Direct substitution gives {"n":1,"remainder":1,"value":1}

## Local lemma search

{"closed":false,"coverage":"local benchmark lemmas only","derived_modulus":1,"edges":[{"bridge_modulus":2,"bridge_remainders":[0,1],"certificate":[0,0],"contributes":1,"equivalent":false,"forward":false,"id":"even-product","lemma":{"coeff":[0,1,1],"modulus":2,"step":1},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"Consecutive integers have even product"},{"bridge_modulus":2,"bridge_remainders":[0,1],"certificate":[0,0],"contributes":1,"equivalent":false,"forward":false,"id":"parity","lemma":{"coeff":[0,-1,1],"modulus":2,"step":1},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"A natural square has the same parity as its base"},{"bridge_modulus":1,"bridge_remainders":[],"certificate":[0,0,0],"contributes":1,"equivalent":false,"forward":false,"id":"cube","lemma":{"coeff":[0,-1,0,1],"modulus":3,"step":1},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"Three divides n cubed minus n"},{"bridge_modulus":4,"bridge_remainders":[0,0,0,0],"certificate":[0,0],"contributes":1,"equivalent":false,"forward":false,"id":"even-square","lemma":{"coeff":[0,0,1],"modulus":4,"step":2},"missing":"2 divides n","reverse":true,"source":"arithmos/mathcore.py LIB v1","title":"An even integer has square divisible by four"},{"bridge_modulus":2,"bridge_remainders":[0,0],"certificate":[0],"contributes":1,"equivalent":false,"forward":false,"id":"even-base","lemma":{"coeff":[0,1],"modulus":2,"step":2},"missing":"2 divides n","reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"An even integer is divisible by two"}],"novelty":"UNKNOWN","obligations":["establish full modulus 4"],"references":{"conflict":false,"matches":[[{"domain":"Nat","name":"Nat.mul_mod","role":"background only","statement":"a * b % n = (a % n) * (b % n) % n","url":"https://github.com/leanprover/lean4/blob/dc2533473114/src/lean/Init/Data/Nat/Lemmas.lean#L563","version":"v4.12.0"}],[{"domain":"Nat","name":"Nat.add_mod","role":"background only","statement":"(a + b) % n = ((a % n) + (b % n)) % n","url":"https://github.com/leanprover/lean4/blob/dc2533473114/src/lean/Init/Data/Nat/Lemmas.lean#L577","version":"v4.12.0"}],[{"authors":"Devendra Prasad, Krishnan Rajkumar, A. Satyanarayana Reddy","location":"Theorem 2.1, p. 3, after Hensel (1896), reference 64","name":"A Survey on Fixed Divisors","pdf_sha256":"24efab1337505c810721c7b9aefb2292e8305dc2075b6039588f5b833f030b59","retrieved":"2026-12-12","role":"known method for Q(k)=P(step*k). The same gcd holds over N since 0,...,d are included.","statement":"For a nonzero integer polynomial of degree d the gcd over Z equals the gcd on d+1 consecutive inputs.","url":"https://arxiv.org/abs/1709.08026v7","version":"v7"}]],"providers":"offline cache only","status":"STATUS_UNCERTAIN"},"significance":{"external_impact":"unknown","related_lemmas":["even-square"]},"status":"STATUS_UNCERTAIN","tractability":{"degree":2,"residue_cases":4}}

## Dependency review

{"ancestors":{"target":[]},"descendants":{"target":[]},"dot":"digraph G {}","order":["target"],"review":[],"unresolved":[]}

## Formal receipts

[{"command":"lean Check.lean","dependencies":["Init"],"exit_status":0,"formal_sha256":"ec59f1c9c30a412632354f0ccb2c32170239821520370b43991cbcba1b66484f","independent_kernel":false,"kernel":"Lean (version 4.12.0, x86_64-unknown-linux-gnu, commit dc2533473114, Release)","logs":["'witness' does not depend on any axioms","'witness' does not depend on any axioms"],"mathlib":null,"proof_sha256":"17a12b13381f1849b37ce9a2e45ac3210b385f4ec7604de437c915721f63628a","sandbox":"fresh cwd only","scope":"generated formula only","statement":"0f3148ec00415859157dac9fcc045d8fadd1f8732e91fa302a6281aa66198270","time_ns":1797035938467272255}]

Human review required before publication.
