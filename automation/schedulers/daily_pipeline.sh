#!/usr/bin/env bash
# Daily/periodic Career OS pipeline entrypoint.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv/bin/activate
career-os run pipeline --max-packs "${MAX_PACKS:-3}"
