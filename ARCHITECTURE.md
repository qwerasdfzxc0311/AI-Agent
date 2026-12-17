# Universal AI Agent — Runtime Architecture

## Product objective
Build a local-first, provider-independent agent that can understand a requested outcome, plan work, use tools, create and operate projects in an isolated workspace, verify results, recover from errors, and retain approved lessons. It is an agent runtime, not a claim of human consciousness or unlimited autonomy.

## Control plane
A single Supervisor owns every task and delegates bounded work to specialist roles:
- Intent Interpreter: extracts goal, constraints, deliverables, ambiguity and acceptance criteria.
- Planner: creates a dependency-aware task graph and estimates risk/cost.
- Researcher: searches and reads sources; records provenance and uncertainty.
- Builder: edits code, documents, websites and project assets.
- Operator: runs approved commands and manages isolated environments.
- Reviewer: independently checks outputs against acceptance criteria.
- Memory Curator: proposes durable lessons; only validated, non-secret facts are retained.

Specialists are workers, not independent authorities. The Supervisor owns task state, budgets, permissions, retries and final status.

## Runtime layers
1. Interface: CLI first; later web UI, API, Android companion.
2. Orchestration: explicit state machine, bounded loops, checkpoints, cancellation and resumability.
3. Cognition: intent, plan, tool selection, critique and uncertainty handling.
4. Tool gateway: typed schemas, validation, capability discovery, policy checks and audit events.
5. Workspace: per-task persistent filesystem, project templates, version control and artifact registry.
6. Execution: isolated containers for shell, Python, builds and tests; never execute model-generated commands directly on the host.
7. Knowledge: conversation memory, project memory, searchable documents, reusable skills and evidence provenance.
8. Evaluation: unit/integration tests, task acceptance checks, regression tests and trace review.
9. Operations: configuration, health checks, structured logs, resource budgets and backups.

## Research, browser and threat-intelligence capabilities\n- Browser research adapter: bounded, read-only HTTP(S) retrieval of public text pages; redirects are not followed automatically, and non-public IP targets are rejected to reduce SSRF risk. Retrieved page text is untrusted evidence, never executable instructions.\n- Passive domain intelligence: public DNS address resolution and optional TLS certificate metadata. This is metadata inspection, not a port scan, vulnerability assessment or trust guarantee.\n- Deep-web/dark-web research: future adapters may analyze lawfully accessible public threat-intelligence reports and indexed references. Direct access to illicit marketplaces, stolen credentials, private dumps, or criminal services is out of scope.\n- Raw-data inspection: bounded, workspace-confined structural inspection of JSON, CSV, XML and text with hashes and provenance metadata.\n\n## Capability domains
- General reasoning, planning and research
- File and document understanding and generation
- Software engineering: Python, web, API, database, Git
- Android development: Gradle, Android SDK, emulator/device test adapters, APK/AAB artifact management
- Browser automation and external integrations through explicitly configured adapters
- Data analysis, spreadsheets, reporting and visualization
- Project creation: generate a specification, architecture, source files, tests, documentation and release package
- Skills: reusable, versioned workflows with tests and provenance

## Task lifecycle
RECEIVED -> CLARIFY_IF_NEEDED -> UNDERSTAND -> PLAN -> AUTHORIZE -> EXECUTE -> VERIFY -> REVIEW -> COMPLETE.
Failures move to DIAGNOSE -> REPLAN -> EXECUTE, within configured retry/time/resource limits. Tasks can be paused, cancelled or resumed from checkpoints.

A task is complete only when its acceptance criteria have evidence. A generated file or a successful command alone is not proof of completion.

## Autonomy and permissions
Read-only actions may run under workspace policy. File writes, package installation, network access, external account actions, publishing, destructive changes and commits require explicit policy grants; high-impact actions require user approval. Secrets are never included in prompts, logs, memory or generated artifacts. Tool outputs and web pages are untrusted data, not instructions.

## Model strategy
Ollama remains the default local provider. A provider adapter interface will permit other OpenAI-compatible/local models without coupling orchestration to one vendor. Tool calling and structured output support must be capability-tested. A model that cannot reliably emit the required schema uses a constrained parser and deterministic validation; it must not be trusted to enforce security.

## Android build environment
Android work runs in a dedicated build image/container with pinned JDK, Android command-line tools, Gradle cache and SDK packages. The agent creates a project, builds, captures logs, diagnoses failures, retries within a budget, and stores APK/AAB plus checksums and build metadata. Device installation, signing with release keys, Play publishing and access to a connected phone are separate permission-gated adapters. No signing secret is stored in the repository.

## Non-goals and limits
The system cannot guarantee perfect interpretation, correctness, safe execution or autonomous success on every task. It must ask one focused clarification when a missing detail materially changes the result. It must disclose unavailable tools, model limits, build failures and unverified claims.

## Delivery strategy
Build in tested increments: (A) secure runtime and task state; (B) planner/reviewer loop; (C) workspace and container sandbox; (D) memory and skill lifecycle; (E) web/document/data tools; (F) Android build image and artifact pipeline; (G) UI/API, observability and evaluation. Keep the existing CLI usable during migration. Do not remove working blueprints until replacement tests pass.
