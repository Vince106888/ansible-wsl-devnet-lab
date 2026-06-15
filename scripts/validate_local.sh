#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

yamllint inventories group_vars host_vars playbooks
ansible-inventory --graph
ansible-inventory -i inventories/devnet_model_driven.yml --graph

for playbook in playbooks/*.yml; do
  case "$playbook" in
    playbooks/10_netconf_readonly.yml|playbooks/11_restconf_readonly.yml)
      ansible-playbook -i inventories/devnet_model_driven.yml "$playbook" --syntax-check
      ;;
    *)
      ansible-playbook "$playbook" --syntax-check
      ;;
  esac
done

ansible-playbook playbooks/04_render_config_locally.yml
ansible-playbook playbooks/07_resource_rendered_offline.yml
ansible-playbook playbooks/09_generate_report.yml
