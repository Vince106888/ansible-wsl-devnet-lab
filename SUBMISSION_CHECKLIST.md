# Submission Checklist

## Required Files

- [x] `ansible.cfg`
- [x] `inventories/devnet.yml`
- [x] `group_vars/iosxe.yml`
- [x] `host_vars/sandbox_iosxe.yml`
- [x] `playbooks/00_preflight.yml`
- [x] `playbooks/01_show_commands.yml`
- [x] `playbooks/02_gather_facts.yml`
- [x] `playbooks/03_backup_running_config.yml`
- [x] `playbooks/04_render_config_locally.yml`
- [x] `playbooks/05_check_mode_diff.yml`
- [x] `playbooks/06_apply_loopback_reserved.yml`
- [x] `playbooks/07_resource_rendered_offline.yml`
- [x] `playbooks/08_resource_gathered_readonly.yml`
- [x] `playbooks/09_generate_report.yml`
- [x] `templates/loopbacks.j2`
- [x] `templates/management_services.j2`
- [x] `outputs/sandbox_iosxe_facts.json`
- [x] `outputs/sandbox_iosxe_interfaces_gathered.json`
- [x] `rendered/sandbox_iosxe_loopbacks.cfg`
- [x] `reports/sandbox_iosxe_report.md`
- [x] `README.md`

## Excluded From Submission

- `.env`
- `.env.*`
- `.venv/`
- `backups/*.cfg`
- `submissions/`

## Final Verification

Run before submitting:

```bash
cd ~/cns4107/ansible-wsl-devnet-lab
source .venv/bin/activate
scripts/validate_local.sh
scripts/debug_cli_auth.py
scripts/live_readonly_check.sh
ansible-playbook playbooks/01_show_commands.yml
ansible-playbook playbooks/02_gather_facts.yml
ansible-playbook playbooks/08_resource_gathered_readonly.yml
ansible-playbook playbooks/05_check_mode_diff.yml --check --diff
```
