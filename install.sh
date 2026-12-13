#!/usr/bin/env bash
set -euo pipefail

if ! command -v npx >/dev/null 2>&1; then
  echo "npx is required. Install Node.js/npm first." >&2
  exit 1
fi

npx skills add fanshi1234/research-paper-skills \
  --global \
  --agent codex \
  --skill '*' \
  --yes \
  --copy
