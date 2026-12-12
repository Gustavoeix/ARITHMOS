# Architecture
The CLI dispatches to local services in src/arithmos. Scientific packages in modules expose stable imports for those services. For example, import Ledger from arithmos.modules.mnemosyne and use arithmos.modules.oikonomia.compile_packet for a dependency closure. See [ownership and limits](../../ARCHITECTURE_DECISIONS.md). The packages share one runtime and SQLite ledger.
