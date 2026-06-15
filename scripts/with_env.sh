#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ ! -f .env ]]; then
  cat >&2 <<'MSG'
Missing .env.
Create it from .env.example with the current Cisco DevNet Quick Access values.
MSG
  exit 1
fi

set -a
# shellcheck disable=SC1091
source .env
set +a

exec "$@"

