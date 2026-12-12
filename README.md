# ARITHMOS 1.1
An offline mathematical research ledger and Codex Skill. This release investigates divisibility of one-variable integer polynomials on multiples of a positive integer. Other questions can be recorded and explored manually. Read IMPLEMENTATION_STATUS.md for scope and evidence.

## Start with the Skill
From the repository on Linux with Python 3.12, or inside Ubuntu on WSL2 (untested), run

    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements.lock
    python -m pip install --no-build-isolation -e .
    python install_skill.py
    arithmos doctor

For this Cloud workspace the local Skill is already installed. Use the following shell setup in the same environment for the tested CLI and optional Lean binary.

    cd /workspace/arithmos
    export PATH=/workspace/work/clean/bin:/workspace/work/lean-4.12.0-linux/bin:$PATH

For fresh machines use the official Lean 4.12.0 release for your OS. Put its actual bin directory first on PATH. The checker runs in temporary directories with a minimal environment. Elan shims may need to be replaced on PATH by the toolchain directory. No Mathlib required. Native Windows, macOS and WSL have not been tested. Windows users can install Ubuntu with PowerShell command `wsl --install -d Ubuntu` and run the Linux commands there with python3-venv installed.

Launch Codex from the project with the environment active. Invoke **$arithmos Investigate whether 14 divides n^7 − n for all natural numbers. Use DISCOVER with 8 cases and verify the generated theorem.** If necessary restart Codex after installation. The Skill uses the current conversation for reasoning. The CLI never requests a model or paid API. See skills/arithmos/references/index.md for the protocol map.

The installer copies to .agents/skills/arithmos and checks all bytes. Use --repo PATH for another checkout or --user for the documented home location. To uninstall move that directory outside the Skill search path. To update move the old copy aside, inspect local changes and reinstall. Existing Skills are never overwritten. Specification checked at https://developers.openai.com/codex/skills/.

## Reproduce a research session
Use a new empty directory for the database or specify ARITHMOS_DB. These examples assume the repository root. Choose fresh IDs and output names on subsequent runs.

    arithmos init
    arithmos project create example --file examples/newton.json --goal DISCOVER --profile ULTRA_LOW --budget 8
    arithmos literature search example --query Hensel
    arithmos implication search example
    arithmos research start example --limit 4
    arithmos checkpoint create example
    arithmos packet example
    arithmos research resume example
    arithmos proof audit example
    arithmos verify example
    arithmos report example
    arithmos export example --file result.zip
    unzip result.zip -d replay
    (cd replay && sha256sum -c SHA256SUMS && python -m arithmos.cli replay state.json)

Skip verify if Lean is unavailable. Replay of a formal receipt requires the recorded toolchain. The proof checks divisibility by 14. The stronger fixed divisor 42 has an arithmetic certificate only. Inspect the Markdown report and the statement JSON before relying on either. Use examples/square.json for refutation and examples/cube.json for a proof using two divisors.

## Input and command guide
See `arithmos --help` and skills/arithmos/references/commands.md. IDs are 1–64 ASCII letters, digits, hyphens or underscores. Place --db before the command. A project accepts a JSON Statement with original and source required. Optional domain, assumptions, quantifiers and formal are descriptive. The only executable input is formula. Coefficients have magnitude at most a million, degree at most 12, modulus 2–10000 and step 1–10000. Natural numbers include zero. Each formula means that modulus divides P(step k) for every natural k. Preserve different formulations as separate projects. There is no automatic prose translation.

AUTO and SOLVE try local proofs before enumeration. DISCOVER adds a Newton coefficient calculation when a full period is at least degree plus one. REFUTE and experiment run force a scan. For AUDIT use proof audit, NOVELTY use novelty check and FORMALIZE use formalize after obtaining a result with experiment run. research resume restores the saved goal. Each command runs one synchronous slice, then stops. PAUSED is resumable. STOPPED and EXHAUSTED are terminal. checkpoint restore ID --rev N appends a snapshot only at identical consumed coverage and cannot revive a stopped job. Uncommitted changes roll back on interruption.

    arithmos project create a --file examples/recovery.json
    arithmos project create b --file examples/square.json
    arithmos campaign create trial --members a b --budget 10
    arithmos campaign resume trial
    arithmos campaign resume trial
    arithmos campaign status trial

Each campaign resume takes one round-robin pilot of at most eight scan cases. Campaigns and projects have separate scan budgets. Use only AUTO, SOLVE, DISCOVER or REFUTE projects in campaigns. Fixed small lemma checks, replay, verification and auditing are outside scan counts. Use arithmos config for slice limits. No hard memory, disk or model-token quota.

## Validation
Run `python -m unittest discover -s tests -v` then `arithmos benchmark`. Lean tests skip if unavailable. See evidence/ for actual run logs, reports, receipts and self-contained source bundles requiring the listed Python dependencies. The repository uses the MIT license. No remote publication is configured.
