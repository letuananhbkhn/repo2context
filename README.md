# Repo2Context — Safe Codebase Packer for AI Coding

Pack any repository into a clean **Markdown** or **XML** prompt bundle with automatic **secret redaction** and **token estimation** — in a single zero-dependency Python file.

## Why Repo2Context?
- **Zero dependencies:** Pure Python 3.9+ standard library (`python repo2context.py`).
- **Safe by default:** Skips `.git`, `node_modules`, `.venv`, binaries, lockfiles, and `.env*`, and automatically redacts common API keys/tokens before you paste code into an LLM.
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

## Starter Prompt Templates (`prompts/`)
Included free in this open-core repository:
1. `prompts/01-code-review.md` — Deep security, edge-case, and maintainability review.
2. `prompts/02-architecture-audit.md` — Coupling, boundaries, and scalability audit.
3. `prompts/03-bug-triage.md` — Root-cause analysis with minimal safe fix plan.

> **Want the full 15-Prompt Engineering Pack?** Get the **Repo2Context Pro Kit ($9)** on Gumroad (adds 12 battle-tested prompts for Refactoring, Unit Test Generation, Security Threat Modeling, Performance Profiling, PR Summaries, API Contracts, DB Audits, Concurrency, Observability & Release Readiness): https://letuananhbkhn.gumroad.com/l/mazrdg

## Run Tests

```bash
python -m unittest test_repo2context.py -v
```

## License
MIT License — free for personal and commercial use.
