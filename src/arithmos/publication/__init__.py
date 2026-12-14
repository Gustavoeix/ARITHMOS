"""Offline reports and inert, escaped publication material."""

import html
import json
import shutil
import tempfile
from pathlib import Path

from ..artifacts import store
from ..context import prior
from ..ledger import Statement, audit, encode, graph
from ..process import execute
from ..proofs import correspondence


def escape(s):
    text = str(s)
    special = {
        "\\": r"\textbackslash{}",
        "²": r"\ensuremath{^{2}}",
        "³": r"\ensuremath{^{3}}",
        "⁷": r"\ensuremath{^{7}}",
        "≥": r"\ensuremath{\geq}",
        "≤": r"\ensuremath{\leq}",
        "−": r"\ensuremath{-}",
        "⋅": r"\ensuremath{\cdot}",
        "¹": r"\ensuremath{^{1}}",
        "⁸": r"\ensuremath{^{8}}",
        "ő": r"\H{o}",
        "–": "--",
        "—": "---",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(
        special.get(
            c,
            "\\" + c
            if c in "#%&$_{}"
            else c
            if 32 <= ord(c) < 127 or 192 <= ord(c) <= 255
            else " "
            if ord(c) < 32
            else "[U+%04X]" % ord(c),
        )
        for c in text
    )


def article(p):
    audit(p)
    s = Statement.model_validate(p["statement"])
    f = s.executable()
    prior_art = prior(p)
    t = p["triage"] or {}
    text = [
        r"\documentclass[11pt]{article}",
        r"\usepackage[margin=22mm]{geometry}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage{amsmath}",
        r"\usepackage{xcolor}",
        r"\definecolor{ink}{HTML}{115C52}",
        r"\renewcommand{\familydefault}{\sfdefault}",
        r"\pagestyle{empty}",
        r"\setlength{\parindent}{0pt}",
        r"\setlength{\parskip}{6pt}",
        r"\sloppy",
        r"\begin{document}",
        r"\small {\color{ink}\bfseries ARITHMOS 1.1 \hfill RESEARCH NOTE / INTERNAL REVIEW}\par\hrule",
        r"\section*{"
        + escape(
            {
                "identity": "An integer polynomial identity",
                "map": "An auxiliary polynomial identity",
                "prime": "A quadratic prime conjecture",
                "squares": "Representation by two squares",
                "goldbach": "Goldbach's conjecture on a finite interval",
                "binomial_moment": "A binomial moment by double counting",
                "power_sum": "Summing powers by finite differences",
            }[s.task.kind]
            if s.task
            else "Divisibility"
            if s.formula
            else "Research question"
        )
        + "}",
    ]

    def section(title, *lines):
        text.append(r"{\color{ink}\large\bfseries " + title + r"}\par")
        text.extend(escape(line) + r"\par" for line in lines)

    section(
        "Question and scope",
        s.original,
        "Source: " + s.source,
        f.text() if f else "Manual project",
        correspondence(p, s),
    )
    section(
        "Result",
        p["status"],
        "Only the executable statement is evaluated. No priority claim.",
    )
    if p["witness"]:
        w = p["witness"]
        if s.task and s.task.kind == "prime":
            section(
                "Composite value",
                f"The first failure occurs at n = {w['n']}. The polynomial equals {w['value']} = {w['divisor']} times {w['cofactor']}. Both factors exceed one.",
            )
        elif s.task and s.task.kind == "squares":
            section(
                "Construction",
                f"Take x = {w['x']} and y = {w['y']}. Substitution gives {w['x']}² + {w['y']}² = {s.task.target}.",
            )
        else:
            section("Witness", encode(w))
    if p["discovery"]:
        cert = p["discovery"]
        if "coefficients" in cert:
            from fractions import Fraction

            terms = []
            for j, v in enumerate(map(Fraction, cert["coefficients"])):
                if not v:
                    continue
                num = abs(v.numerator)
                a = (
                    (str(num) if num != 1 or j == 0 else "")
                    if v.denominator == 1
                    else rf"\frac{{{num}}}{{{v.denominator}}}"
                )
                terms.append(
                    ("-" if v < 0 else "+" if terms else "")
                    + a
                    + ("n^{" + str(j) + "}" if j else "")
                )
            section("Polynomial identity", cert["proof"])
            text.append(
                r"\[\sum_{k=1}^{n} k^{"
                + str(s.task.exponent)
                + "}="
                + "".join(terms)
                + r"\]"
            )
        elif "weights" in cert:
            section(
                "Counting argument",
                cert["proof"],
                "Weights in increasing order: " + str(cert["weights"]),
            )
            text.append(
                r"\[\sum_{k=0}^{n}\binom{n}{k} k^{"
                + str(s.task.exponent)
                + r"}=\sum_{j=0}^{\min(n,"
                + str(s.task.exponent)
                + r")}w_j\, n^{\underline{j}}\, 2^{n-j}.\]"
            )
        else:
            section("Exact certificate", encode(cert))
    if s.formula:
        lines = [
            "For n = step times k the residue repeats every "
            + str(s.formula.period())
            + " values of k. Integer polynomials preserve congruence."
        ]
        if t["closed"]:
            lines.append(
                "For each row, lemma residues and differences vanish on complete periods. Their divisors combine by least common multiple."
            )
            lines.extend(
                f"{e['title']}, divisor {e['contributes']}, residues {e['certificate']}, differences {e['bridge_remainders']}"
                for e in t["edges"]
                if e["contributes"] > 1
            )
        if p["status"] == "NEWTON_CERTIFICATE":
            lines.append(
                "Newton interpolation expresses every value as an integral combination of forward differences. Conversely each difference combines values. Their gcd is the fixed divisor."
            )
        section("Argument", *lines)
    section(
        "Computation and limitations",
        t.get("method", "Exact local arithmetic" if f else "Manual"),
        (
            f"Even integers from 4 through {2 * p['cursor'] + 2}, inclusive."
            if s.task and s.task.kind == "goldbach" and p["cursor"]
            else f"Coverage of indices [0,{p['cursor']})."
        )
        + f" Budget {p['budget']} cases.",
        *t.get("obligations", []),
    )
    section(
        "Related work",
        *(r["name"] + " / " + r["url"] for r in p.get("sources", [])),
        prior_art["review"],
        f"Expired references {len(prior_art['expired'])}. Conflicts {prior_art['conflict']}.",
    )
    section(
        "Formal evidence",
        *(r["kernel"] + " / " + r["logs"][0] for r in p["receipts"]),
        "See machine receipts for details." if p["receipts"] else "No Lean receipt.",
    )
    section(
        "Reproduction and disclosure",
        "Run python -m arithmos.cli --legacy replay state.json in the extracted bundle.",
        "Software generated this document. AI assistance may have contributed to research design. Human approval is required before release.",
    )
    text.extend(
        [
            r"\footnotesize SHA-256 / \texttt{" + p["lock"] + "}",
            r"\end{document}",
        ]
    )
    return "\n".join(text)


def publish(p):
    src = article(p)
    files = {"publications/article.tex": src.encode()}
    compiler = shutil.which("pdflatex")
    if compiler:
        with tempfile.TemporaryDirectory() as d:
            Path(d, "article.tex").write_text(src)
            execute(
                compiler,
                [
                    "-no-shell-escape",
                    "-halt-on-error",
                    "-interaction=nonstopmode",
                    "article.tex",
                ],
                d,
            )
            files["publications/article.pdf"] = Path(d, "article.pdf").read_bytes()
    return files


def dashboard(l, path):
    cards = []
    for k in l.names():
        p = l.load(k)
        esc = html.escape
        if k.startswith("@"):
            fields = {"Allocation": p}
        else:
            g = graph(p)
            fields = {
                "Question": p["statement"],
                "Evidence": dict(
                    result=p["status"],
                    witness=p["witness"],
                    certificate=p["discovery"],
                    formal=p["receipts"],
                ),
                "Dependencies and obligations": dict(claims=p["claims"], graph=g),
                "Literature": prior(p),
                "Strategies": p["triage"],
                "Research branches": p.get("branches", {}),
                "Experiments and barriers": p["runs"],
                "History": [
                    dict(time=e["time_ns"], action=e["event"]) for e in l.history(k)
                ],
            }
        details = "".join(
            "<details><summary>"
            + label
            + "</summary><pre>"
            + esc(json.dumps(value, ensure_ascii=False, indent=2))
            + "</pre></details>"
            for label, value in fields.items()
        )
        meta = (
            "Campaign"
            if k.startswith("@")
            else f"{p['goal']} · {p['profile']} · {p['cursor']} / {p['budget']} cases · {p['status']}"
        )
        cards.append(
            f'<article data-state="{esc(p["state"])}"><small>{esc(p["state"])}</small><h2>{esc(k)}</h2><p>{esc(meta)}</p>{details}</article>'
        )
    page = (
        """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>ARITHMOS · Research ledger</title><style>body{margin:5vw;background:#f5f4ee;color:#11352f;font:16px system-ui}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:18px;align-items:start}article{background:white;padding:24px;border-top:3px solid #157360;min-width:0}h1,h2{font-family:Georgia;font-weight:400;overflow-wrap:anywhere}h1{font-size:40px}small{color:#157360;letter-spacing:2px}input,select{padding:12px;margin:0 8px 22px 0}summary{cursor:pointer;border-top:1px solid #ddd;padding:10px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:420px;overflow:auto}</style>
<small>ARITHMOS / 1.1</small><h1>Research ledger</h1><p>Offline snapshot · Local cases are measured. Model tokens unavailable.</p><input type=search placeholder="Filter research" aria-label="Filter research"><select aria-label="State"><option value="">All states</option></select><main>"""
        + "".join(cards)
        + """</main><script>
const q=document.querySelector('input'),s=document.querySelector('select'),cards=[...document.querySelectorAll('article')];
for(const state of new Set(cards.map(c=>c.dataset.state)))s.add(new Option(state,state));
q.oninput=s.onchange=()=>cards.forEach(c=>c.hidden=!!(s.value&&s.value!==c.dataset.state)||!c.textContent.toLowerCase().includes(q.value.toLowerCase()))
</script></html>"""
    )
    store(path, page.encode())
    return dict(file=path, projects=len(cards))
