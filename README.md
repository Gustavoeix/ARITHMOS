# ARITHMOS 3.0
[Instalação 3.0.2 • ChatGPT, Codex e diagnóstico](PLUGIN-3.0.2.md) · [Edição conversacional](dist/ARITHMOS-ChatGPT.md)

[Guia 3.0 • rotas, busca e auditoria](ARITHMOS-3.md) · [Skill portátil](dist/arithmos-3.0-skill.zip) · [Plugin](dist/arithmos-3.0-plugin.zip)

[AION • Arithmos Persistence](ARITHMOS-2.md#aion)

[Descoberta de fórmulas para recorrências](ARITHMOS-2.md#theoria-e-genesis--construções-orientadas-por-obstruções) · [Plugin e Skill em ZIP](dist/)


[Guia do núcleo de descoberta, instalação, Skills e HERMES](ARITHMOS-2.md) · [Triagem de oportunidades e avaliação](benchmarks/protocols/discovery-2.md)

Comece pela [Skill de investigação no ChatGPT](skills/arithmos-discovery/SKILL.md). A investigação convencional usa o modelo ativo, inclusive para perguntas sem representação computacional. Consulte o [guia de transferência e revisão](ARITHMOS-2.md).

As interfaces `arithmos`, `arithmos2` e `arithmos3` usam a mesma metodologia. Para instalar a Skill local rode `python scripts/install_skill.py`. Os comandos e documentos históricos do 1.1 abaixo exigem a opção explícita `--legacy` antes do comando, inclusive nos exemplos que ainda exibem a sintaxe antiga.

## Recursos compatíveis do 1.1
[Busca de invariantes e lemas por indução simultânea](INVESTIGACAO.md)

[Cálculo exato, diálogo POLYMATH e avaliação reservada](MATEMATICA.md)

[Composição de métodos, provas do núcleo Lean e modelos locais](METODOS.md) inclui exemplos reproduzíveis.

Leia o [guia da expedição de Erdős–Straus](EXPEDICAO.md) para reproduzir a busca, as provas e a avaliação externa com SymPy.

See [periodic witnesses](skills/arithmos/references/commands.md#periodic-witnesses) to extend an unsuccessful affine search and verify its new question.

See [indexed memory and adaptive campaigns](skills/arithmos/references/commands.md#indexed-memory-and-adaptive-campaigns) for offline topic search and scheduling.

See [cross-project memory, provider history and linear equations](skills/arithmos/references/commands.md#cross-project-memory-and-literature) for the latest commands.

See [installation](docs/installation/README.md), [architecture](docs/architecture/README.md), [usage](docs/usage/README.md), [mathematics](docs/mathematics/README.md), [verification](docs/verification/README.md) and [development](docs/development/README.md).

An offline-first mathematical research ledger and Codex Skill. The executable domains cover polynomial divisibility, primality of quadratic values, sums of two squares, power sums, binomial moments and finite Goldbach searches. Other questions can be recorded and explored manually. Read IMPLEMENTATION_STATUS.md for scope and evidence.

## Historical environment (1.1 only)
From the repository on Linux with Python 3.12, or inside Ubuntu on WSL2 (untested), run

    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements.lock
    python -m pip install --no-build-isolation -e .
    python scripts/install_skill.py --legacy
    arithmos --legacy doctor

Use the following shell setup in the same environment for the tested CLI and optional Lean binary.

    cd /workspace/arithmos
    export PATH=/workspace/work/clean/bin:/workspace/work/lean-4.12.0-linux/bin:$PATH

For fresh machines use the official Lean 4.12.0 release for your OS. Put its actual bin directory first on PATH. The checker runs in temporary directories with a minimal environment. Elan shims may need to be replaced on PATH by the toolchain directory. No Mathlib required. Native Windows, macOS and WSL have not been tested. Windows users can install Ubuntu with PowerShell command `wsl --install -d Ubuntu` and run the Linux commands there with python3-venv installed.

Launch Codex from the project with the environment active. Invoke **$arithmos Investigate whether 14 divides n^7 − n for all natural numbers. Use DISCOVER with 8 cases and verify the generated theorem.** If necessary restart Codex after installation. The Skill uses the current conversation for reasoning. Only the optional paired benchmark launches independent Codex CLI trials. The research engine uses no paid API. See skills/arithmos/references/index.md for the protocol map.

The installer copies to .agents/skills/arithmos and checks all bytes. Use --repo PATH for another checkout or --user for the documented home location. To uninstall move that directory outside the Skill search path. To update move the old copy aside, inspect local changes and reinstall. Existing Skills are never overwritten. Specification checked at https://developers.openai.com/codex/skills/.

## Reproduce a research session
Use a new empty directory for the database or specify ARITHMOS_DB. These examples assume the repository root. Choose fresh IDs and output names on subsequent runs.

    arithmos --legacy init
    arithmos --legacy project create example --file examples/newton.json --goal DISCOVER --profile ULTRA_LOW --budget 8
    arithmos --legacy literature search example --query Hensel
    arithmos --legacy implication search example
    arithmos --legacy research start example --limit 4
    arithmos --legacy checkpoint create example
    arithmos --legacy packet example
    arithmos --legacy research resume example
    arithmos --legacy proof audit example
    arithmos --legacy verify example
    arithmos --legacy report example
    arithmos --legacy export example --file result.zip
    unzip result.zip -d replay
    (cd replay && sha256sum -c SHA256SUMS && python -m arithmos.cli replay state.json)

Skip verify if Lean is unavailable. Replay of a formal receipt requires the recorded toolchain. The proof checks divisibility by 14. The stronger fixed divisor 42 has an arithmetic certificate only. Inspect the Markdown report and the statement JSON before relying on either. Use examples/square.json for refutation and examples/cube.json for a proof using two divisors.

## Input and command guide
See `arithmos --help` and skills/arithmos/references/commands.md. IDs are 1–64 ASCII letters, digits, hyphens or underscores. Place --db before the command. A project accepts a JSON Statement with original and source required. Optional domain, assumptions, quantifiers and formal are descriptive. Use exactly one executable input, formula or task. For formula projects the following bounds apply. Coefficients have magnitude at most a million, degree at most 12, modulus 2–10000 and step 1–10000. Natural numbers include zero. Each formula means that modulus divides P(step k) for every natural k. Preserve different formulations as separate projects. There is no automatic prose translation.

AUTO and SOLVE try local proofs before enumeration. DISCOVER adds a Newton coefficient calculation when a full period is at least degree plus one. REFUTE and experiment run force a scan. For AUDIT use proof audit, NOVELTY use novelty check and FORMALIZE use formalize after obtaining a result with experiment run. research resume restores the saved goal. Start and resume run a single synchronous slice. The explicit overnight policy can run many slices. PAUSED is resumable. STOPPED and EXHAUSTED are terminal. checkpoint restore ID --rev N appends a snapshot only at identical consumed coverage and cannot revive a stopped job. Uncommitted changes roll back on interruption.

    arithmos --legacy project create a --file examples/recovery.json
    arithmos --legacy project create b --file examples/square.json
    arithmos --legacy campaign create trial --members a b --budget 10
    arithmos --legacy campaign resume trial
    arithmos --legacy campaign resume trial
    arithmos --legacy campaign status trial

Each campaign resume takes at most eight scan cases. Projects receive initial pilots, followed by evidence and cost scoring with oldest-first exploration every third decision by default. Campaigns and projects have separate scan budgets. Use only AUTO, SOLVE, DISCOVER or REFUTE projects in campaigns. Fixed small lemma checks, replay, verification and auditing are outside scan counts. Use arithmos config for slice limits. No hard memory, disk or model-token quota.

## Validation
Run `python -m unittest discover -s tests -v` then `arithmos benchmark`. Lean tests skip if unavailable. See evidence/ for actual run logs, reports, receipts and self-contained source bundles requiring the listed Python dependencies. The repository uses the MIT license. No remote publication is configured.


## Additional workflows
The full invocation guide is in skills/arithmos/references/extended.md. The primary interface remains the project Skill. For example, ask **$arithmos Test the Euler prime polynomial, look for a constructive counterexample and verify the formal refutation.** The equivalent CLI workflow follows.

    arithmos --legacy project create euler --file examples/prime.json --strategy FRONTIER --budget 100
    arithmos --legacy branch synthesize euler --claim factor
    arithmos --legacy proof frontier euler --role adversary
    arithmos --legacy research rank euler
    arithmos --legacy research overnight euler --duration 1h --limit 100
    arithmos --legacy experiment coverage euler
    arithmos --legacy verify euler
    arithmos --legacy publish prepare euler --file euler.zip
    arithmos --legacy dashboard --file snapshot.html
    arithmos --legacy backup --file snapshot.sqlite

The first failing value in the scan is n=40. The method branch gives a different valid witness n=41. In the formal backend positivity and a proper divisor contradict universal primality. The Lean theorem refutes the universal statement. Minimality comes from the recorded scan. The original prose still needs human review.

Use --strategy AUTO, FRONTIER, SYNTHESIZE, EXPERIMENTAL, ADVERSARIAL or EXHAUSTIVE. The last three force direct enumeration on divisibility targets. Case budgets never permit unchecked universal conclusions. The strategies command reports versioned policies and per-policy solver time and outcomes. To review a different strategy create a separate project from the same locked input. No strategy automatically rewrites the running software.

For multi-step work use campaign overnight NAME --duration 4h --limit 500 with --explore-every N at campaign creation. Duration accepts positive integer seconds, minutes or hours up to 72 hours. No daemon is installed. Exit conditions are the deadline checked between slices, a terminal state, the worker case cap, low disk space or cancellation. In another shell targeting the same database issue research pause ID or campaign pause NAME for the active worker. Use resume for a single step or overnight to continue. Leases with no heartbeat for 60 seconds become stale. A caught interrupt rolls back the active transaction. A hard kill may require waiting for lease expiry. Avoid running overlapping campaigns on the same projects. Restore a backup by using --db snapshot.sqlite on the next invocation. Do not replace a live database. The database migrates its worker schema on first use.

## Literature and evidence
Research is offline by default. Explicit lookups send a public identifier to a fixed host and retain source hashes, timestamps, returned metadata and failures. Search queries match the offline cache. Remote records expire after 24 hours. Check novelty and repeat expired lookups before relying on them. Formal Conjectures registry labels may accompany incomplete declarations. No source label promotes a proof.

    arithmos --legacy project create gb --file examples/goldbach.json --budget 10000 --profile HIGH
    arithmos --legacy literature fetch gb --provider crossref --query 10.1090/S0025-5718-2013-02787-1
    arithmos --legacy project create divisor --file examples/newton.json
    arithmos --legacy literature fetch divisor --provider arxiv --query 1709.08026
    arithmos --legacy literature search gb --query Goldbach
    arithmos --legacy research overnight gb --duration 1h --limit 10000
    arithmos --legacy novelty check gb

The arXiv example above is a fixed-divisor survey illustrating the adapter. Use literature import ID --file reference.json for a Citation with name, url, version, location and statement. Manual sources require an HTTPS location. The public examples are already captured under evidence/continued. To inspect saved data copy benchmark.sqlite3 to a new location first. Use the included snapshot.html for a read-only view.

Claims may include a formula in addition to text. The derived CHECKED field applies exclusively to that formula. Explicit assumptions, open obligations or pending dependencies block closure. The ledger shows dependent claims for review on refutation. Packet --claim includes the ancestor closure and full conditions. Proof frontier and branch commands coordinate the current model and retain candidate methods as unverified proposals.

## Tools and optional evaluation
Install TeX Live with LaTeX, geometry, xcolor, amsmath and T1 fonts for PDF generation. Source-only drafts work without pdflatex. The local dashboard needs a web browser. The snapshot contains all project statements and evidence, so keep it private. No analytics or submission service is included. Run python -m unittest discover -s tests -v from this directory.

Only after authorizing separate calls, an authenticated Codex CLI can be tested with `arithmos paired --model MODEL_ID --limit 2`. Even limits from two through six bound the number of invocations. The first failure ends the run. Both arms use the same model, low effort, read-only session and 45-second subprocess timeout. The assisted arm receives a deterministic witness. The outcome measures answer extraction on public quadratic examples, with heavy contamination risk. It cannot establish general research effectiveness. The CLI must supply authentication itself. Do not place credentials in project files.

## Autonomous laboratory and polynomial proof backend

See [LABORATORIO.md](LABORATORIO.md) for the reproducible workflow, results and limits. The English Skill guide is [laboratory.md](skills/arithmos/references/laboratory.md). The new local generator can synthesize polynomial auxiliary functions, fit parameterized identities across projects and verify them. The project uses two pinned Lean releases. Keep Lean 4.12.0 on PATH for legacy tasks. Set ARITHMOS_LEAN24 to the executable of Lean 4.24.0 for map, identity and power_sum tasks. Run the full test suite with both available. Optional compiler tests skip when absent.

    export ARITHMOS_LEAN24=/workspace/work/lean-4.24.0-linux/bin/lean
    arithmos --legacy lab create series --generate 8 --generalize --budget 500 --profile HIGH
    arithmos --legacy lab run series --duration 10m
    arithmos --legacy lab status series
    arithmos --legacy evolution evaluate

The last command evaluates a candidate only. Approval and rollback are separate commands. Timing or token improvements cannot be inferred from search counts.
