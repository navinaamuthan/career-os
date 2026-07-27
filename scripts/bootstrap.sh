#!/usr/bin/env bash
# Bootstrap local Career OS development environment.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "==> Career OS bootstrap"
echo "    root: $ROOT"

if [[ ! -d .venv ]]; then
  echo "==> Creating virtualenv (.venv)"
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

echo "==> Upgrading pip"
python -m pip install --upgrade pip

echo "==> Installing career-os with dev extras"
pip install -e ".[dev]"

if [[ ! -f .env ]]; then
  echo "==> Creating .env from .env.example"
  cp .env.example .env
  echo "    Edit .env before enabling AI or integrations."
fi

echo "==> Ensuring runtime directories"
mkdir -p generated/{resumes,cover_letters,reports,applications} logs database

echo "==> Running doctor"
career-os doctor || true

echo "==> Running tests"
pytest -q

echo "==> Bootstrap complete"
echo "    Activate with: source .venv/bin/activate"
