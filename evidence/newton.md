# ARITHMOS 1.1 research record

## Locked question

"Does 14 divide n^7 − n for all natural n?"

c44a69a51a25a98580cb74c5e111177ac8396526125cf2f16a19a38523f9db9c

## Scope

For every natural n including zero with 1 | n, 14 | ((0)*n^0 + (-1)*n^1 + (0)*n^2 + (0)*n^3 + (0)*n^4 + (0)*n^5 + (0)*n^6 + (1)*n^7)

Correspondence to the original wording is unreviewed. Literature status and originality remain uncertain.

## Executable result

NEWTON_CERTIFICATE

Tested n = 1k for 0 ≤ k < 8. Period 14.

Increasing k by the period changes n by a multiple of the modulus. Integer polynomials preserve congruence, so a complete period suffices.

For Q(k) = P(step k), Newton interpolation gives Q(k) = Σ ΔʲQ(0) binom(k,j). Each difference is an integer combination of values and conversely. Thus the gcd of the differences equals the gcd of all values (zero for the zero polynomial). Coefficients and gcd follow.

{"fixed_divisor":42,"newton":[0,0,126,1806,8400,16800,15120,5040]}

## Local lemma search

{"closed":false,"coverage":"local benchmark lemmas only","derived_modulus":2,"edges":[{"bridge_modulus":2,"bridge_remainders":[0,0],"certificate":[0,0],"contributes":2,"equivalent":false,"forward":false,"id":"even-product","lemma":{"coeff":[0,1,1],"modulus":2,"step":1},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"Consecutive integers have even product"},{"bridge_modulus":2,"bridge_remainders":[0,0],"certificate":[0,0],"contributes":2,"equivalent":false,"forward":false,"id":"parity","lemma":{"coeff":[0,-1,1],"modulus":2,"step":1},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"A natural square has the same parity as its base"},{"bridge_modulus":1,"bridge_remainders":[],"certificate":[0,0,0],"contributes":1,"equivalent":false,"forward":false,"id":"cube","lemma":{"coeff":[0,-1,0,1],"modulus":3,"step":1},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"Three divides n cubed minus n"},{"bridge_modulus":2,"bridge_remainders":[0,1],"certificate":[0,0],"contributes":1,"equivalent":false,"forward":false,"id":"even-square","lemma":{"coeff":[0,0,1],"modulus":4,"step":2},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"An even integer has square divisible by four"},{"bridge_modulus":2,"bridge_remainders":[0,1],"certificate":[0],"contributes":1,"equivalent":false,"forward":false,"id":"even-base","lemma":{"coeff":[0,1],"modulus":2,"step":2},"missing":null,"reverse":false,"source":"arithmos/mathcore.py LIB v1","title":"An even integer is divisible by two"}],"novelty":"UNKNOWN","obligations":["establish full modulus 14"],"references":{"conflict":false,"matches":[[{"domain":"Nat","name":"Nat.mul_mod","role":"background only","statement":"a * b % n = (a % n) * (b % n) % n","url":"https://github.com/leanprover/lean4/blob/dc2533473114/src/lean/Init/Data/Nat/Lemmas.lean#L563","version":"v4.12.0"}],[{"domain":"Nat","name":"Nat.add_mod","role":"background only","statement":"(a + b) % n = ((a % n) + (b % n)) % n","url":"https://github.com/leanprover/lean4/blob/dc2533473114/src/lean/Init/Data/Nat/Lemmas.lean#L577","version":"v4.12.0"}],[{"authors":"Devendra Prasad, Krishnan Rajkumar, A. Satyanarayana Reddy","location":"Theorem 2.1, p. 3, after Hensel (1896), reference 64","name":"A Survey on Fixed Divisors","pdf_sha256":"24efab1337505c810721c7b9aefb2292e8305dc2075b6039588f5b833f030b59","retrieved":"2026-12-12","role":"known method for Q(k)=P(step*k). The same gcd holds over N since 0,...,d are included.","statement":"For a nonzero integer polynomial of degree d the gcd over Z equals the gcd on d+1 consecutive inputs.","url":"https://arxiv.org/abs/1709.08026v7","version":"v7"}]],"providers":"offline cache only","status":"STATUS_UNCERTAIN"},"significance":{"external_impact":"unknown","related_lemmas":["even-product","parity"]},"status":"STATUS_UNCERTAIN","tractability":{"degree":7,"residue_cases":14}}

## Dependency review

{"ancestors":{"target":[]},"descendants":{"target":[]},"dot":"digraph G {}","order":["target"],"review":[],"unresolved":[]}

## Formal receipts

[{"command":"lean Check.lean","dependencies":["Init"],"exit_status":0,"formal_sha256":"3c32ab0351e284f5786941fd19c973fb58eec5e3261514a6519b919afdfc491e","independent_kernel":false,"kernel":"Lean (version 4.12.0, x86_64-unknown-linux-gnu, commit dc2533473114, Release)","logs":["'result' depends on axioms: [propext, Quot.sound]","'result' depends on axioms: [propext, Quot.sound]"],"mathlib":null,"proof_sha256":"55b226d6bf29740b0a8006976fbdab6b08a110768189c0eaf0ecc181f371f10a","sandbox":"fresh cwd only","scope":"generated formula only","statement":"c44a69a51a25a98580cb74c5e111177ac8396526125cf2f16a19a38523f9db9c","time_ns":1797035941868565658}]

Human review required before publication.
