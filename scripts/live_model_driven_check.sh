#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ -d .venv ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

./scripts/with_env.sh ansible-playbook \
  -i inventories/devnet_model_driven.yml \
  playbooks/10_netconf_readonly.yml

./scripts/with_env.sh ansible-playbook \
  -i inventories/devnet_model_driven.yml \
  playbooks/11_restconf_readonly.yml

