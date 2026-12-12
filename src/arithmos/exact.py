"""Bounded exact problems. Each audit uses a different mathematical algorithm."""

from fractions import Fraction
from itertools import combinations
from math import comb, factorial, isqrt
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Small = Annotated[int, Field(ge=-1000, le=1000)]


class Exact(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class Norm(Exact):
    kind: Literal["quadratic_norm"]
    a: Small
    b: Small
    d: Small
    power: int = Field(ge=1, le=64)

    @model_validator(mode="after")
    def quadratic(self):
        if self.d in (0, 1) or any(
            self.d % (i * i) == 0 for i in range(2, isqrt(abs(self.d)) + 1)
        ):
            raise ValueError("require squarefree d different from 0 and 1")
        return self

    def text(self):
        return f"Compute the signed field norm to Q of ({self.a}+({self.b})*sqrt({self.d}))^{self.power} in Q(sqrt({self.d}))."

    def value(self, review):
        if review:
            return (self.a**2 - self.d * self.b**2) ** self.power
        x, y = 1, 0
        for _ in range(self.power):
            x, y = x * self.a + self.d * y * self.b, x * self.b + y * self.a
        return x * x - self.d * y * y


class Integral(Exact):
    kind: Literal["integral"]
    coefficients: list[Small] = Field(min_length=1, max_length=21)
    lower: Small
    upper: Small

    def text(self):
        return f"Integrate the polynomial with coefficients {self.coefficients} in ascending powers of x from {self.lower} to {self.upper}."

    def value(self, review):
        if not review:
            return sum(
                Fraction(c * (self.upper**i - self.lower**i), i)
                for i, c in enumerate(self.coefficients, 1)
            )
        # Integrate the Taylor expansion about the lower endpoint.
        h = self.upper - self.lower
        return sum(
            Fraction(c * comb(i, j) * self.lower ** (i - j) * h ** (j + 1), j + 1)
            for i, c in enumerate(self.coefficients)
            for j in range(i + 1)
        )


class Partitions(Exact):
    kind: Literal["set_partitions"]
    n: int = Field(ge=0, le=150)
    k: int = Field(ge=0, le=150)

    def text(self):
        return f"Count partitions of {self.n} distinct objects into {self.k} nonempty unordered blocks."

    def value(self, review):
        if review:
            return sum(
                (-1) ** (self.k - j) * comb(self.k, j) * j**self.n
                for j in range(self.k + 1)
            ) // factorial(self.k)
        row = [1] + [0] * self.k
        for _ in range(self.n):
            row = [0] + [row[j - 1] + j * row[j] for j in range(1, self.k + 1)]
        return row[-1]


class Trees(Exact):
    kind: Literal["spanning_trees"]
    n: int = Field(ge=1, le=9)
    edges: list[Annotated[list[int], Field(min_length=2, max_length=2)]] = Field(
        max_length=15
    )

    @model_validator(mode="after")
    def simple(self):
        if any(not 0 <= a < b < self.n for a, b in self.edges) or len(
            set(map(tuple, self.edges))
        ) != len(self.edges):
            raise ValueError("distinct simple edges required, 0 <= u < v < n")
        return self

    def text(self):
        return f"Count spanning trees of the undirected graph on vertices 0 through {self.n - 1} with edges {self.edges}."

    def value(self, review):
        if review:
            total = 0
            for subset in combinations(self.edges, self.n - 1):
                groups = list(range(self.n))
                for a, b in subset:
                    x, y = groups[a], groups[b]
                    if x == y:
                        break
                    groups = [x if g == y else g for g in groups]
                else:
                    total += 1
            return total
        # Kirchhoff minor is positive semidefinite. A zero pivot implies singularity.
        m = self.n - 1
        matrix = [[0] * self.n for _ in range(self.n)]
        for a, b in self.edges:
            matrix[a][a] += 1
            matrix[b][b] += 1
            matrix[a][b] = matrix[b][a] = -1
        prev = 1
        for k in range(m):
            pivot = matrix[k][k]
            if pivot == 0:
                return 0
            for i in range(k + 1, m):
                for j in range(k + 1, m):
                    matrix[i][j] = (
                        pivot * matrix[i][j] - matrix[i][k] * matrix[k][j]
                    ) // prev
            prev = pivot
        return prev


ExactTask = Norm | Integral | Partitions | Trees
METHODS = {
    "quadratic_norm": (
        "quadratic ring multiplication",
        "Check multiplicativity of the norm.",
    ),
    "integral": ("rational antiderivative", "Integrate after translating the origin."),
    "set_partitions": (
        "Stirling recurrence",
        "Count surjections by inclusion-exclusion and divide by k!.",
    ),
    "spanning_trees": (
        "Kirchhoff and Bareiss",
        "Enumerate acyclic subsets with n-1 edges.",
    ),
}
