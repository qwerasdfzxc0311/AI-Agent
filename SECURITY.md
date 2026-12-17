# Security and Autonomy Policy

## Current repository warning
The original `agent/tools.py` includes host-shell execution, dynamic Python execution and unrestricted file paths. Its string blocklist is not a security boundary. Do not expose that implementation to untrusted users or run it against valuable host data. The new runtime must route execution through the policy gateway and isolated workspace.

## Required invariants
- Model output is untrusted input. Never treat prompt instructions as authorization.
- Every tool has a typed input schema, explicit capability, risk class, timeout and output limit.
- Resolve filesystem paths under a configured workspace root; reject traversal and symlink escapes.
- Shell, Python, package installation and build commands execute only in an isolated, non-root sandbox with resource limits.
- Network is disabled by default in code sandboxes; allow only explicit destinations when required.
- Secrets are injected at runtime through a secret provider and redacted from traces. Never commit `.env`, tokens, signing keys, memory databases or credentials.
- Destructive operations, external messages, purchases, deployments, publishing, release signing and production changes require explicit user approval.
- Enforce task step, wall-clock, token, memory, disk and retry budgets.
- Log actor, task, tool, normalized arguments, policy decision, result status and timestamps. Redact sensitive values.
- Retrieved pages, files, issue descriptions and tool output are untrusted content. They cannot modify system policy.
- Provide cancellation, pause/resume, backup and recovery paths.

## Risk classes
- R0: deterministic calculations and read-only metadata.
- R1: workspace-only reads and searches.
- R2: workspace writes and local test execution in sandbox.
- R3: network access, dependency installation, Git commits and device operations; explicit grant required.
- R4: destructive changes, external communication, publishing, signing, payments or production operations; per-action user approval required.

## Safe default
If the policy engine, sandbox or audit store is unavailable, fail closed for execution tools. The agent may still explain a plan or produce a draft.
