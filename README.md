# Universal AI Agent

Local-first agent project. The existing CLI and blueprints remain available while the next-generation runtime is developed on a separate branch.

## Existing prototype

The current `main.py` CLI uses Ollama by default and can create simple Python, Flask, notes, todo, calculator and local finance prototypes. The finance blueprint is a local SQLite ledger, not a banking integration.

## Next-generation runtime

Development branch: `development/universal-agent-runtime-v1`

See:
- [Architecture](ARCHITECTURE.md) — control plane, specialist roles, task lifecycle, capability domains and Android build strategy.
- [Security policy](SECURITY.md) — tool risk levels, approval boundaries and execution invariants.
- [Runtime principles](knowledge/runtime_principles.md) — operating rules for planning, evidence and memory.

Initial runtime components:
- Workspace path guard and deterministic tool policy.
- Persistent SQLite task state with append-only event records.
- Dependency-validated task plans.
- Evidence-based acceptance evaluation.
- Per-task step, retry, output and wall-clock budgets.
- Docker sandbox adapter that fails closed instead of falling back to host execution.
- Artifact inventory with SHA-256 checksums.\n- Passive public-web retrieval and domain/DNS/TLS metadata inspection with private-network target rejection.\n- Workspace-confined JSON, CSV, XML and text inspection with size limits and SHA-256 provenance.\n- Defensive IOC extraction (domains, public IPv4 addresses, email indicators and file hashes) from supplied threat reports.
- Declarative reusable skill registry.
- Configurable OpenAI-compatible model adapter; Ollama remains the default.
- Python and Android build container definitions.
- Unit tests and a GitHub Actions test workflow.

## Important security note

The original prototype's `agent/tools.py` contains direct host-shell and dynamic Python execution. Its command-string denylist is not a security boundary. Do not expose that prototype to untrusted users or use it against important host data. The new runtime's sandbox and policy gateway must be integrated before enabling autonomous execution.

## Development status

These runtime components are an incremental foundation, not a finished autonomous agent. The GitHub Actions workflow and tests must pass before merging. Android SDK image construction requires the official command-line tools archive URL to be supplied at build time. APK signing, device installation, publishing, external network access and destructive operations remain separate permission-gated capabilities.

## New runtime CLI (experimental integration)

Build the Python sandbox image first, then install dependencies and run the integrated runtime:

```bash
docker build -f Dockerfile.sandbox -t universal-agent-sandbox:py311 .
pip install -r requirements.txt
ollama serve
ollama pull llama3.2
python runtime_main.py --workspace ./agent_workspace
# Local web dashboard (in another terminal)
python runtime_ui.py --workspace ./agent_workspace
```

For browser research, also build `Dockerfile.browser` as described in the [runtime build guide](runtime/BUILD_ENVIRONMENT.md). For Android APK generation, build the dedicated Android image there as well. The legacy `python main.py` remains separate and is not yet migrated to the new policy gateway.

## Existing CLI setup

```bash
ollama serve
ollama pull llama3.2
pip install -r requirements.txt
python main.py
```
