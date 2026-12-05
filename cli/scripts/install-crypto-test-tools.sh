#!/usr/bin/env bash
set -euo pipefail

age_only=false
if [[ $# -eq 1 && $1 == --age-only ]]; then
  age_only=true
elif [[ $# -ne 0 ]]; then
  printf 'Usage: %s [--age-only]\n' "$0" >&2
  exit 1
fi

# Test-only tools: keep downloads, installed binaries and build output outside the repo.
if [[ ${GITHUB_ACTIONS:-} != true || $(uname -s) != Linux || $(uname -m) != x86_64 ]]; then
  printf 'This installer requires a GitHub Actions Linux x86_64 runner.\n' >&2
  exit 1
fi
: "${RUNNER_TEMP:?GitHub Actions must provide RUNNER_TEMP}"
: "${GITHUB_PATH:?GitHub Actions must provide GITHUB_PATH}"

tools_dir=$(mktemp -d "${RUNNER_TEMP%/}/lightjunction-crypto.XXXXXX")
age_archive="$tools_dir/age-v1.4.0-linux-amd64.tar.gz"
age_sha256=63d2f666efd5456eff86c956449ecb322f2b6eb6c5a5af4714ebb318650867cd

if [[ $age_only == false ]] && ! command -v gpg >/dev/null 2>&1; then
  printf 'Real crypto checks require GnuPG (gpg) already installed on the runner.\n' >&2
  exit 1
fi

curl --fail --show-error --location --retry 3 --proto '=https' --proto-redir '=https' \
  --output "$age_archive" \
  'https://github.com/FiloSottile/age/releases/download/v1.4.0/age-v1.4.0-linux-amd64.tar.gz'
printf '%s  %s\n' "$age_sha256" "$age_archive" | sha256sum --check --strict -
tar --extract --gzip --file "$age_archive" --directory "$tools_dir" \
  --no-same-owner --no-same-permissions age/
test -x "$tools_dir/age/age"
printf '%s\n' "$tools_dir/age" >> "$GITHUB_PATH"
printf 'Installed checksum-verified age 1.4.0 for crypto checks.\n'
