# setup-teakit

Prepare a GitHub Actions runner to run real Minecraft tests with [TeaKit](https://github.com/iamkaf/teakit).

```yaml
name: TeaKit
on: [push, pull_request]
permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v7
      - uses: iamkaf/setup-teakit@v1
        with:
          java-version: '25'
      - run: ./gradlew teakitDoctor teakitTypecheck
      - run: >-
          ./gradlew teakitCheck
          -Pteakit.node=26.2-fabric
          -Pteakit.background=true
          -Pteakit.failOnRuntimeIncomplete=true
          -Pteakit.report=build/teakit/ci-summary.json
```

Your project must already have the TeaKit Gradle plugin, matching development runtime mod, and tests configured. Use your own version/loader node in place of `26.2-fabric`. The [TeaKit setup guide](https://github.com/iamkaf/teakit#five-minute-setup) covers that integration.

## What it prepares

- A Temurin JDK, Java 25 by default.
- Gradle caching through `gradle/actions/setup-gradle`, including wrapper validation.
- Xvfb, Mesa software OpenGL, and the Linux native libraries needed by Minecraft.
- A verified OpenGL context before the test starts.

The action supports Ubuntu x64 runners and is tested on `ubuntu-latest`. It uses the runner's signed APT repositories and passwordless sudo when packages are missing. It sets `LIBGL_ALWAYS_SOFTWARE=true` for subsequent steps.

Pass `-Pteakit.background=true` to Gradle, or `--background` to `./teakitw check`. TeaKit starts a private virtual display for each run, silences audio, and owns client/display cleanup. The action's short graphics check leaves no persistent display behind.

The action prepares the environment. Your project's Gradle plugin or `teakitw` resolves its pinned TeaKit version and runs the tests. No separate JavaScript toolchain is needed.

## Inputs

| Input | Default | Purpose |
| --- | --- | --- |
| `java-version` | `25` | JDK for Gradle and TeaKit Runner. Use `21` for projects that need it; Runner requires Java 21 or newer. |
| `cache-read-only` | Automatic | `true` on pull requests, `false` otherwise. Override with `true` or `false`. |

This action includes Java and Gradle setup, so use it in place of separate `setup-java` and `setup-gradle` steps. Enable `org.gradle.caching=true` in your project's `gradle.properties` to reuse cacheable task outputs.

## Runtime test

The [test workflow](.github/workflows/test.yml) uses the action against a small Fabric 26.2 project and published TeaKit artifacts. It boots a real client, places and reads a diamond block, captures a screenshot, checks the result report, and verifies that no Minecraft process or virtual display remains. Reports, screenshots, and game logs are uploaded even when a test fails.
