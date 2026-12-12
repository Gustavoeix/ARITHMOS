# Polynomial divisibility
The coefficient list [0,-1,0,1] represents n³ − n. The three consecutive factors (n−1)n(n+1) include a multiple of three and an even number. Their product is divisible by six. See [the input](../../examples/cube.json). A witness disproves universal divisibility. A partial scan alone cannot prove it.

## Linear Diophantine equations
For a x + b y = c with positive a and b, first require g = gcd(a,b) to divide c. Reduce modulo b/g and multiply by the inverse of a/g to get the smallest nonnegative x. A natural y exists exactly when a x ≤ c. Replay enumerates x independently up to floor(c/a).

For c + s n, GENESIS looks for affine witnesses with natural coefficients by solving for the constant and slope separately. For 6x + 10y = 16 + 22n this gives x = 1 + 2n and y = 1 + n. Substitution verifies both coefficients. Lean checks the universal existential conclusion with these witnesses. Failure to find an affine template cannot exclude other forms. For example 2x + 3y = 2 + n is solvable for every natural n by considering parity, although 2u + 3v = 1 has no natural solution.
