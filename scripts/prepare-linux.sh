#!/usr/bin/env bash
set -euo pipefail

if [[ "${RUNNER_OS:-}" != Linux || "${RUNNER_ARCH:-}" != X64 ]]; then
  echo "::error::setup-teakit requires an Ubuntu x64 runner. Use runs-on: ubuntu-latest." >&2
  exit 1
fi

case "${CACHE_READ_ONLY:-}" in
  ''|true|false) ;;
  *) echo "::error::cache-read-only must be true or false." >&2; exit 1 ;;
esac

# GitHub-hosted Ubuntu runners provide passwordless sudo and signed APT repositories.
source /etc/os-release
if [[ "$ID" != ubuntu ]]; then
  echo "::error::setup-teakit supports Ubuntu runners; found $ID." >&2
  exit 1
fi

audio_package=libasound2
if dpkg --compare-versions "$VERSION_ID" ge 24.04; then
  audio_package=libasound2t64
fi
packages=(
  xvfb xauth mesa-utils libgl1-mesa-dri libglx-mesa0 libegl1 libopengl0
  libxrandr2 libxinerama1 libxcursor1 libxi6 libxxf86vm1 "$audio_package"
)
missing=()
for package in "${packages[@]}"; do
  if [[ "$(dpkg-query -W -f='${Status}' "$package" 2>/dev/null || true)" != 'install ok installed' ]]; then
    missing+=("$package")
  fi
done
if ((${#missing[@]})); then
  sudo -n apt-get update -qq
  sudo -n apt-get install -y --no-install-recommends "${missing[@]}"
fi

# Verify a real software OpenGL context, then let TeaKit own each test's display.
export LIBGL_ALWAYS_SOFTWARE=true
xvfb-run --auto-servernum --server-args='-screen 0 1280x720x24 -nolisten tcp' glxinfo -B
printf 'LIBGL_ALWAYS_SOFTWARE=true\n' >> "$GITHUB_ENV"
printf 'TEAKIT_XVFB=%s\n' "$(command -v Xvfb)" >> "$GITHUB_ENV"
