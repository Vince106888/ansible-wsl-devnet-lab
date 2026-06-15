#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ -d .venv ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

./scripts/with_env.sh ansible-inventory --host sandbox_iosxe --yaml >/tmp/cns4107_inventory_check.yml
./scripts/with_env.sh ansible-playbook playbooks/00_preflight.yml

