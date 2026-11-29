#!/usr/bin/env bash
# Runs the WhatsUp test layers in Docker (no Python or Node needed on the host).
# Usage, from anywhere (WSL or Git Bash):
#   bash test/run-tests.sh [smoke|acceptance|requirements|monkey|all|cyber]
#   cyber = the cyber profile (edge 80/443 + nftables firewall + Fail2ban + ClamAV), story CY
set -euo pipefail

cd "$(dirname "$0")/.."

mode="${1:-all}"
marker="not cyber"
case "$mode" in
  smoke) target="smoke" ;;
  acceptance) target="acceptance" ;;
  requirements) target="requirement_tests" ;;
  monkey) target="monkey_tests" ;;
  all) target="smoke acceptance requirement_tests monkey_tests" ;;
  cyber) target="smoke acceptance monkey_tests"; marker="cyber" ;;
  *) echo "Usage: bash test/run-tests.sh [smoke|acceptance|requirements|monkey|all|cyber]" >&2; exit 2 ;;
esac

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example."
fi

if [ "$mode" = cyber ]; then
  compose=(docker compose -f compose.yaml -f compose.cyber.yaml -f test/compose.test.yaml -f test/compose.cyber.test.yaml --profile test)
  echo "== Starting the cyber profile (edge 80/443, firewall, Fail2ban, ClamAV)…"
  echo "   The first start downloads the ClamAV virus database: allow several minutes."
  "${compose[@]}" up --build --detach --wait edge guard clamav backend frontend
  echo "== Loading the demo accounts (local development data only)…"
  "${compose[@]}" --profile devtools run --rm dev-seed
  echo "== Collecting host-side evidence…"
  bash test/cyber-probe.sh
else
  compose=(docker compose -f compose.yaml -f test/compose.test.yaml --profile test)
  echo "== Starting the stack (database, backend, frontend :3000)…"
  "${compose[@]}" up --build --detach --wait frontend
fi

echo "== Running: pytest -m \"${marker}\" ${target}"
# shellcheck disable=SC2086  # word splitting of $target is intended
"${compose[@]}" run --rm --build tests python -m pytest -m "${marker}" ${target}

echo "== Done. JUnit report: test/reports/junit.xml"
echo "   Stop the stack with: ${compose[*]/--profile test/} down"
