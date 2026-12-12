"""Receipt format checks never replace fresh execution."""

import hashlib
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Receipt(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    statement: str
    proof_sha256: str
    formal_sha256: str
    kernel: str = Field(pattern=r"^Lean \(version 4\.(12|24)\.0,")
    command: Literal["lean Check.lean"]
    exit_status: Literal[0]
    mathlib: None
    dependencies: list[str]
    sandbox: str
    logs: list[str] = Field(min_length=2, max_length=2)
    scope: Literal["generated formula only"]
    time_ns: int = Field(gt=0)
    independent_kernel: Literal[False]


def allowed_logs(witness, extended):
    name = "witness" if witness else "result"
    allowed = {f"'{name}' does not depend on any axioms"}
    if not witness:
        allowed.update(
            {
                "'result' depends on axioms: [propext, Quot.sound]",
                "'result' depends on axioms: [propext]",
            }
        )
        if extended:
            allowed.add(
                "'result' depends on axioms: [propext, Classical.choice, Quot.sound]"
            )
    return allowed


def check_receipts(p):
    if not p["receipts"]:
        return
    from .verify import generate

    src = generate(p)
    proof = hashlib.sha256(src.encode()).hexdigest()
    statement = hashlib.sha256(
        src.split("theorem ")[-1].split(" := by")[0].encode()
    ).hexdigest()
    allowed = allowed_logs(
        p["witness"],
        (p["statement"].get("task") or {}).get("kind")
        in ("map", "power_sum", "identity", "linear", "linear_family", "progression"),
    )
    for record in p["receipts"]:
        r = Receipt.model_validate(record)
        required = (
            "4.24.0"
            if (p["statement"].get("task") or {}).get("kind")
            in ("map", "power_sum", "identity")
            else "4.12.0"
        )
        if f"version {required}," not in r.kernel:
            raise ValueError("wrong verifier")
        if (
            (r.statement, r.proof_sha256, r.formal_sha256)
            != (p["lock"], proof, statement)
            or r.dependencies != ["Init"]
            or r.logs[0] != r.logs[1]
            or r.logs[0] not in allowed
        ):
            raise ValueError("invalid receipt binding")
