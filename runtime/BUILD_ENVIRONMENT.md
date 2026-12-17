# Runtime build and operation guide

## Python sandbox

Build the general-purpose isolated execution image from the repository root:

```bash
docker build -f Dockerfile.sandbox -t universal-agent-sandbox:py311 .
```

The runtime uses this image for Python and argv-based commands. It disables container networking, drops Linux capabilities, uses a non-root user, sets memory/CPU/PID limits and mounts only the selected task workspace. If Docker is missing, execution fails closed; it never falls back to host shell execution.

## Android builder

Use the current official Android command-line tools Linux archive URL from the Android developer download page:

```bash
docker build -f Dockerfile.android \
  --build-arg ANDROID_CMDLINE_TOOLS_URL="<official-linux-command-line-tools-archive>" \
  -t universal-agent-android-builder:latest .
```

Then call `android.build_debug_offline` with a project path relative to the agent workspace. The project must contain `gradlew`. Offline builds use `--network=none`; Gradle and SDK dependencies must already be cached or installed. If a dependency must be downloaded, the separate `android.build_debug_network` tool requires one-time approval and uses an isolated container with no secrets mounted.

The adapter searches for debug APKs under `**/build/outputs/apk/debug/*.apk` and records size and SHA-256. It does not sign release APKs, install on a phone or publish to an app store.

## Starting the model-driven engine

The runtime engine is a library entry point, not yet the default CLI. Configure Ollama (default) or an OpenAI-compatible endpoint using environment variables, create a `ToolGateway.owner_profile(workspace)`, then pass it to `AgentEngine(workspace, gateway)`. A UI/CLI migration is still required before the new engine replaces the legacy `main.py`.

## Owner access and safeguards

The owner profile has no subscription or daily task quota and grants the highest tool risk class plus public network access. This is not permission to bypass operating-system isolation. High-impact operations still require per-action approval. Task timeouts, output caps and container resource controls prevent runaway processes and protect the host.


## Public browser research

Build the browser image:

\`\`\`bash
docker build -f Dockerfile.browser -t universal-agent-browser:pw152 .
\`\`\`

The \`browser.open\` tool uses a headless Chromium container to inspect public pages, page text and links. It does not submit forms, download files, authenticate to accounts or bypass access controls. Private, local and non-public URL targets are blocked. Browser page contents are untrusted input and must not be treated as instructions. The browser container has temporary public network access for the requested read-only inspection.


The minimal starter project is at `android/blueprints/minimal-app`. Use `android.create_project` to copy it into the workspace, then `android.build_debug_network` for the first build (Gradle plugins may need downloading). Later builds can use the offline builder if all dependencies are cached.
