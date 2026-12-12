# Polynomial divisibility
The coefficient list [0,-1,0,1] represents n³ − n. The three consecutive factors (n−1)n(n+1) include a multiple of three and an even number. Their product is divisible by six. See [the input](../../examples/cube.json). A witness disproves universal divisibility. A partial scan alone cannot prove it.

## Linear Diophantine equations
For a x + b y = c with positive a and b, first require g = gcd(a,b) to divide c. Reduce modulo b/g and multiply by the inverse of a/g to get the smallest nonnegative x. A natural y exists exactly when a x ≤ c. Replay enumerates x independently up to floor(c/a).

For c + s n, GENESIS looks for affine witnesses with natural coefficients by solving for the constant and slope separately. For 6x + 10y = 16 + 22n this gives x = 1 + 2n and y = 1 + n. Substitution verifies both coefficients. Lean checks the universal existential conclusion with these witnesses. Failure to find an affine template cannot exclude other forms. For example 2x + 3y = 2 + n is solvable for every natural n by considering parity, although 2u + 3v = 1 has no natural solution.

## From affine to periodic witnesses

For a x + b y = c + s n, find the first positive m for which a u + b v = s m has a natural solution. Such a jump exists by m = a/gcd(a,s), and the same bound applies with b. At each trial the solver also checks the next base. An impossible base immediately refutes the universal statement.

Given solutions (xᵣ,yᵣ) at all residues r below m, write n = m q + r and return (xᵣ + q u, yᵣ + q v). Substitution gives c + s n. The [Lean theorem](../../lean/Arithmos/Progression.lean) proves both directions of this reduction for arbitrary natural parameters with a positive period and a representable jump. Per-project proofs separately check the generated instances using Lean arithmetic. Neither proof establishes the equivalence of arbitrary input prose with the encoded problem.

For 2x + 3y = 2 + n, no natural affine slopes solve 2u + 3v = 1. The period 2 construction gives (q+1,0) at n = 2q and (q,1) at n = 2q+1. See the [commands](../../skills/arithmos/references/commands.md#periodic-witnesses).

## Reuse of canonical residues

For fixed positive a and b, put g = gcd(a,b). Two solutions of a x ≡ v modulo b differ by a multiple of b/g. A stored x in [0,b/g) satisfying that congruence is therefore the smallest natural candidate for every v in its residue class. If v < a x, no natural y works. Otherwise y = (v − a x)/b. The implementation checks both the interval and congruence, falls back to modular inversion on misses, and audits certificates by enumeration without the table.
