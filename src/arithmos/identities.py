"""Checked grammar for polynomial identities. Never evaluate user code."""

from arithmos.process import formal_only
import ast
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


def parse(expr):
    if not expr.isascii() or "#" in expr or "\\" in expr:
        raise ValueError("ASCII arithmetic expressions only")
    tree = ast.parse(expr.strip(), mode="eval")
    names = set()

    def visit(n, depth):
        if depth > 16:
            raise ValueError("expression depth")
        if isinstance(n, ast.Name) and n.id in ("x", "y", "z", "w"):
            names.add(n.id)
            return 1, n.id
        if (
            isinstance(n, ast.Constant)
            and type(n.value) == int
            and 0 <= n.value <= 10**6
        ):
            return 0, str(n.value)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            degree, child = visit(n.operand, depth + 1)
            return degree, f"(-({child}))"
        if isinstance(n, ast.BinOp):
            a, x = visit(n.left, depth + 1)
            if isinstance(n.op, ast.Pow):
                if (
                    not isinstance(n.right, ast.Constant)
                    or type(n.right.value) != int
                    or not 1 <= n.right.value <= 6
                    or (a == 0 and n.right.value != 1)
                ):
                    raise ValueError("invalid power")
                return a * n.right.value, f"(({x})^{n.right.value})"
            b, y = visit(n.right, depth + 1)
            op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}.get(type(n.op))
            if op:
                return (a + b if op == "*" else max(a, b)), f"({x} {op} {y})"
        raise ValueError("only x,y,z,w, integers, +, -, *, ** are allowed")

    degree, text = visit(tree.body, 0)
    if degree > 6:
        raise ValueError("degree exceeds six")
    return degree, names, text, tree.body


def evaluate(n, point):
    if isinstance(n, ast.Name):
        return point[n.id]
    if isinstance(n, ast.Constant):
        return n.value
    if isinstance(n, ast.UnaryOp):
        return -evaluate(n.operand, point)
    a, b = evaluate(n.left, point), evaluate(n.right, point)
    if isinstance(n.op, ast.Add):
        return a + b
    if isinstance(n.op, ast.Sub):
        return a - b
    if isinstance(n.op, ast.Mult):
        return a * b
    return a**b


class Identity(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    kind: Literal["identity"]
    left: str = Field(min_length=1, max_length=256)
    right: str = Field(min_length=1, max_length=256)

    @model_validator(mode="after")
    def valid(self):
        try:
            self.parts()
        except SyntaxError as exc:
            raise ValueError("invalid polynomial syntax") from exc
        return self

    def parts(self):
        a, b = parse(self.left), parse(self.right)
        names = sorted(a[1] | b[1])
        if not names:
            raise ValueError("need variables")
        return max(a[0], b[0]), names, a, b

    def text(self):
        return f"For all integer inputs, {self.left} = {self.right}"

    def size(self):
        d, n, _, _ = self.parts()
        return (d + 1) ** len(n)


def identity_search(t, start, end):
    d, names, a, b = t.parts()
    for i in range(start, end):
        point = {k: i // (d + 1) ** j % (d + 1) for j, k in enumerate(names)}
        x, y = evaluate(a[3], point), evaluate(b[3], point)
        if x != y:
            return i + 1, "REFUTED", dict(point=point, left=x, right=y), None
    if end == t.size():
        return (
            end,
            "SYMBOLIC_IDENTITY",
            None,
            dict(
                variables=names,
                degree_bound=d,
                grid=[0, d],
                proof="A univariate degree d polynomial with d+1 roots vanishes. Apply this successively in every variable to the difference.",
            ),
        )
    return end, "UNRESOLVED", None, None


@formal_only
def formal_identity(t, w, cert):
    d, names, a, b = t.parts()
    vs = " ".join(names)
    equation = f"({a[2]} : Int) = ({b[2]} : Int)"
    if w:
        values = " ".join(f"({w['point'][k]})" for k in names)
        return f"""theorem witness : ¬ (∀ {vs} : Int, {equation}) := by
  intro h
  have bad := h {values}
  revert bad
  decide
#print axioms witness
"""
    if not cert:
        raise ValueError("incomplete identity coverage")
    return f"""theorem result ({vs} : Int) : {equation} := by
  grind
#print axioms result
"""
