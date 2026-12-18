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
- Public-web search and an isolated, read-only Playwright browser container.
- Domain DNS/TLS metadata inspection and URL/private-network checks.
- Workspace file search/copy/move/delete controls; destructive operations require one-time owner approval.
- PDF, DOCX, XLSX, CSV, JSON, XML and text inspection with bounded extraction.
- Android project scaffolding and isolated debug-APK builder.
- Loopback-only web dashboard with task monitoring and per-action approval queue.
- Bounded safe-tool self-correction and human-approved reusable lessons.
- Unit tests, Python CI and container/Android build verification workflows.

## Important security note

The original prototype's `agent/tools.py` contains direct host-shell and dynamic Python execution. Its command-string denylist is not a security boundary. Do not expose that prototype to untrusted users or use it against important host data. The new runtime's sandbox and policy gateway must be integrated before enabling autonomous execution.

## Development status

The runtime is still under verification and is not yet a finished production agent. Python tests and container builds are checked in GitHub Actions; the Android workflow also attempts a real sample APK build. APK signing, device installation, publishing and authenticated account automation are not included. Public-web tools do not crawl .onion services, bypass logins, scan ports or exploit systems.

## New runtime CLI (experimental integration)

Build the required container images, install dependencies and run the integrated runtime:

```bash
docker build -f Dockerfile.sandbox -t universal-agent-sandbox:py311 .
docker build -f Dockerfile.browser -t universal-agent-browser:pw152 .
docker build -f Dockerfile.android -t universal-agent-android-builder:latest .
pip install -r requirements.txt
cp .env.example .env  # edit model and resource settings if needed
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


## Run the new runtime

The new runtime is separate from the legacy \`main.py\`.

1. Install Python requirements: \`pip install -r requirements.txt\`.
2. Copy \`.env.example\` to \`.env\` and configure the local Ollama model.
3. Start Ollama and download a model supported by your device.
4. Build the isolated containers from the repository root:

   \`\`\`bash
   docker build -f Dockerfile.sandbox -t universal-agent-sandbox:py311 .
   docker build -f Dockerfile.browser -t universal-agent-browser:pw152 .
   docker build -f Dockerfile.android -t universal-agent-android-builder:latest .
   \`\`\`

5. Start the command-line agent: \`python runtime_main.py --workspace ./agent_workspace\`.
6. Or start the local dashboard: \`python dashboard_main.py --workspace ./agent_workspace\`.

The dashboard binds only to loopback. Its access token is printed in the terminal; do not share it. Public web research and Android dependency downloads require network permission. The offline Android build works only when all project dependencies are already cached. The network-enabled Android build requests a separate one-time owner approval.

For Android projects, the builder uses Gradle 8.9 from its container image. The sample project is a build-validation template, not a finished mobile agent application.
