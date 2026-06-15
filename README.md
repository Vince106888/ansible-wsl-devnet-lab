# CNS 4107 Ansible WSL DevNet Lab

This repository contains my CNS 4107 Ansible network automation lab for the Cisco IOS XE DevNet sandbox. The control node is Ubuntu 24.04 running locally in WSL 2 on Windows, and Ansible connects outbound to the Cisco Catalyst 8000V sandbox.

## What Is Included

Required deliverables are present in this repository:

- `ansible.cfg`
- `inventories/devnet.yml`
- `group_vars/iosxe.yml`
- `host_vars/sandbox_iosxe.yml`
- `playbooks/00_preflight.yml` through `playbooks/09_generate_report.yml`
- Jinja2 templates in `templates/`
- `outputs/sandbox_iosxe_facts.json`
- `outputs/sandbox_iosxe_interfaces_gathered.json`
- `rendered/sandbox_iosxe_loopbacks.cfg`
- `reports/sandbox_iosxe_report.md`

The private `.env`, Python virtual environment, and running-config backup are intentionally excluded from Git and ZIP submissions.

## Environment Setup

```bash
cd ~/cns4107/ansible-wsl-devnet-lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip wheel
pip install -r requirements.txt
ansible-galaxy collection install -r collections/requirements.yml
ansible --version
```

## Credentials

Cisco DevNet IOS XE Always-On sandboxes now use generated per-session credentials. Launch the Always-On lab in the Cisco DevNet Sandbox portal, choose a duration, wait until the lab is active, then copy the host, username, and password from the Quick Access tab.

Export the active values before running read-only Ansible playbooks:

```bash
export IOSXE_HOST=sandbox-iosxe-latest-1.cisco.com
export IOSXE_USER=<quick-access-username>
export IOSXE_PASSWORD=<quick-access-password>
export IOSXE_ENABLE_PASSWORD=<quick-access-password>
```

Or create a private `.env` file and use the helper:

```bash
cp .env.example .env
chmod 600 .env
nano .env
scripts/live_readonly_check.sh
```

The `.env` file is ignored by Git and should stay inside WSL.

If you do not want to store credentials, use the `getpass` helper instead:

```bash
source .venv/bin/activate
scripts/live_with_getpass.py
```

## Commands That Were Run

Local validation:

```bash
scripts/validate_local.sh
```

Live CLI validation through Ansible `network_cli`:

```bash
scripts/debug_cli_auth.py
scripts/live_readonly_check.sh
ansible-playbook playbooks/01_show_commands.yml
ansible-playbook playbooks/02_gather_facts.yml
ansible-playbook playbooks/03_backup_running_config.yml
ansible-playbook playbooks/08_resource_gathered_readonly.yml
ansible-playbook playbooks/05_check_mode_diff.yml --check --diff
```

Model-driven validation:

```bash
scripts/live_model_driven_check.sh
```

## What Worked

- WSL 2 and Ubuntu 24.04 worked as the local Linux control node.
- Ansible Core 2.21.0 and the Cisco collections installed successfully.
- Inventory, group variables, and host variables loaded correctly.
- `ios_command` ran read-only show commands over SSH.
- `ios_facts` gathered structured device facts and saved JSON evidence.
- `ios_config` backed up the running configuration locally.
- Jinja2 templates rendered IOS XE CLI configuration from YAML variables.
- `ios_interfaces` worked in both `rendered` and `gathered` states.
- Check mode and diff mode showed the planned Loopback150 change without applying it.
- NETCONF and RESTCONF read-only checks also worked.

## What Failed And How It Was Fixed

The lab initially failed at SSH authentication even though RESTCONF and NETCONF worked. The first suspicion was Ansible 2.21 and Paramiko public-key behavior, so `ansible.cfg` was updated with explicit SSH arguments and YAML callback formatting:

```ini
[ssh_connection]
ssh_args = -o PubkeyAuthentication=no -o PreferredAuthentications=password,keyboard-interactive -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null
```

Raw Paramiko was then tested with `look_for_keys=False` and `allow_agent=False`. SSH still failed, so the problem was not local SSH key attempts.

RESTCONF showed that the DevNet portal username was not a local IOS CLI user. I repaired the active sandbox by creating/updating a local IOS user that matches the DevNet portal username through RESTCONF. This solved both SSH password authentication and IOS exec authorization.

If SSH/`network_cli` fails while RESTCONF or NETCONF works, run the sanitized CLI probe:

```bash
scripts/debug_cli_auth.py
```

This confirms whether Paramiko can authenticate with public-key lookup disabled and whether the configured username is a local IOS CLI user.

If the probe shows password authentication works but IOS closes the shell with authorization failure, repair CLI access by creating/updating a local IOS user that matches the DevNet portal username:

```bash
scripts/fix_cli_auth_with_portal_user.py
scripts/live_readonly_check.sh
```

This modifies the active sandbox configuration through RESTCONF. Use it only in your launched lab environment.

## What I Learned

- WSL runs locally on the Windows laptop; the Cisco sandbox is remote.
- Ansible is the control node software, while IOS XE is the managed network device.
- `network_cli`, NETCONF, and RESTCONF are different management paths and can fail for different reasons.
- Authentication and authorization are separate AAA stages.
- Inventory variables, `group_vars`, and `host_vars` control how Ansible connects and what it renders.
- Generated configuration should be reviewed with `--check --diff` before applying changes.
- Secrets must stay in `.env` or interactive prompts, not in Git, reports, or ZIP files.

## Safety

The default is `lab_allow_changes: false`. Read-only playbooks and local rendering are safe. Run configuration changes only with `--check --diff` unless you are in an instructor-approved reserved sandbox.
