# Android build environment

This repository now includes a dedicated Android build image definition in `Dockerfile.android`. It is intentionally separate from the general Python sandbox because Android builds need a JDK, Android SDK platform, build-tools and Gradle caches.

## Build the image

Obtain the current official Linux command-line tools archive URL from the Android developer tools download page, then pass it as a build argument:

```bash
docker build -f Dockerfile.android \
  --build-arg ANDROID_CMDLINE_TOOLS_URL="<official-linux-command-line-tools-archive>" \
  -t universal-agent-android-builder:latest .
```

Do not paste credentials or signing keys into the build command, Dockerfile or repository.

## Build an APK

Mount a project directory into the container and run the project's Gradle wrapper:

```bash
docker run --rm \
  --network=none \
  --memory=4g --cpus=4 --pids-limit=256 \
  -v "$PWD/my-android-project:/workspace" \
  -w /workspace \
  universal-agent-android-builder:latest \
  ./gradlew --no-daemon assembleDebug
```

The project should write its debug APK under `app/build/outputs/apk/debug/`. Copy the output to the agent's artifact workspace and create a SHA-256 manifest using `ArtifactRegistry`.

## Release signing and device tests

Release signing is not part of the default build image. A signing adapter must obtain credentials from a secret manager at runtime, keep them out of logs and workspace files, and require explicit approval. Device installation, emulator access, Play publishing and uploading artifacts are separate permission-gated integrations.

## Limits

The Dockerfile needs the official command-line tools archive URL at build time and requires Docker plus network access while building the image. Runtime builds can run offline only after required SDK packages and Gradle dependencies are cached. A build image definition is not evidence that an APK has already been built.
