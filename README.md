# Repo2Context — Safe Codebase Packer for AI Coding

Pack any repository into a clean **Markdown** or **XML** prompt bundle with automatic **secret redaction** and **token estimation** — in a single zero-dependency Python file.

## Benchmark & Footprint (Verified)

| Metric | Measured Result |
| :--- | :--- |
| **Single-File Size** | **`8.8 KB`** (`318` lines of pure Python 3.9+ stdlib) |
| **External Dependencies** | **`0`** (`pip install` not required, 0 MB `node_modules`) |
| **Cold-Start + Workload** | **`87.9 ms`** median (pack 50 Python files / ~46 KB to Markdown, 5 runs on Python 3.13) |
| **Network / Telemetry** | **`0 bytes`** (100% local offline execution) |

> Part of the **Zero-Dependency Python Dev & SRE Suite** — get the [Pro Kit ($9)](https://letuananhbkhn.gumroad.com/l/mazrdg) or the **[Complete 8-in-1 All-Access Pro Bundle ($42 — save $30)](https://letuananhbkhn.gumroad.com/l/mbztl)**.

## Why Repo2Context?
- **Zero dependencies:** Pure Python 3.9+ standard library (`python repo2context.py`).
- **Safe by default:** Skips `.env*`, binaries, lockfiles, `node_modules`, `.git`, and automatically redacts common API keys/tokens before you paste code into an LLM.
- **Budget-aware:** Shows per-file token estimates and supports `--max-tokens` guardrails.
- **Prompt-ready formats:** Outputs clean Markdown (`-f md`) or Claude/Gemini-friendly XML (`-f xml`).

## Quick Start

```bash
# Pack current directory to context.md
python repo2context.py . -o context.md

# Pack only Python and Markdown files as XML
python repo2context.py ./src -e .py -e .md -f xml -o context.xml

# Enforce a 30,000-token ceiling
python repo2context.py . --max-tokens 30000 -o context.md
```

## Engineering Prompt Pack (`prompts/` — 15 Prompts)
Combine your `context.md` / `context.xml` with the included prompt templates:

**Starter Prompts (Free Open-Core):**
1. `prompts/01-code-review.md` — Deep security, edge-case, and maintainability review.
2. `prompts/02-architecture-audit.md` — Coupling, boundaries, and scalability audit.
3. `prompts/03-bug-triage.md` — Root-cause analysis with minimal safe fix plan.

**Pro Engineering Prompts (Gumroad Pro Kit):**
4. `prompts/04-refactoring-plan.md` — Safe incremental refactoring sequence.
5. `prompts/05-unit-test-generator.md` — High-signal unit & edge-case test suite generator.
6. `prompts/06-security-threat-model.md` — OWASP, injection, auth & secret threat model.
7. `prompts/07-performance-profiler.md` — CPU, memory & I/O bottleneck audit.
8. `prompts/08-pr-summary-and-risks.md` — PR summary, blast radius & rollback plan.
9. `prompts/09-api-contract-review.md` — API design, backward compatibility & error contract review.
10. `prompts/10-database-schema-query-audit.md` — Schema integrity, indexing & N+1 query audit.
11. `prompts/11-onboarding-codebase-guide.md` — 10-minute new engineer onboarding map.
12. `prompts/12-legacy-migration-plan.md` — Dependency upgrade & legacy migration runbook.
13. `prompts/13-observability-logging-audit.md` — Logging, metrics & alerting readiness review.
14. `prompts/14-concurrency-race-audit.md` — Concurrency, async & race-condition audit.
15. `prompts/15-release-readiness-checklist.md` — Production Go/No-Go release gate.

## Run Tests

```bash
python -m unittest test_repo2context.py -v
```

## License
MIT License — free for personal and commercial use.
