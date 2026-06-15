# CNS 4107 Ansible Lab Report

## Lab Summary

This lab built a WSL-based Ansible control node and used it to automate a Cisco IOS XE Catalyst 8000V DevNet sandbox. The work covered inventory design, variables, read-only automation, Jinja2 rendering, resource modules, backups, check mode, diff mode, and safe credential handling.

## Environment

| Component | Value |
|---|---|
| Control node | Ubuntu 24.04 on WSL 2 |
| Host OS | Windows |
| Python | 3.12.3 |
| Ansible Core | 2.21.0 |
| Main collections | `ansible.netcommon`, `cisco.ios`, `community.general` |
| Sandbox | Catalyst 8000 Always-On Sandbox |
| IOS XE device | C8000V |
| IOS XE version verified | 17.15.04c |

## Evidence Commands

The following commands were run successfully:

```bash
scripts/validate_local.sh
scripts/debug_cli_auth.py
scripts/live_readonly_check.sh
ansible-playbook playbooks/01_show_commands.yml
ansible-playbook playbooks/02_gather_facts.yml
ansible-playbook playbooks/03_backup_running_config.yml
ansible-playbook playbooks/08_resource_gathered_readonly.yml
ansible-playbook playbooks/05_check_mode_diff.yml --check --diff
scripts/live_model_driven_check.sh
```

## Results

- `ios_command` returned live `show version`, `show ip interface brief`, and hostname/domain output.
- `ios_facts` saved device facts to `outputs/sandbox_iosxe_facts.json`.
- `ios_config` created a local running-config backup. The backup is excluded from submission because running configs can contain secrets.
- `ios_interfaces` with `state: gathered` saved structured interface data to `outputs/sandbox_iosxe_interfaces_gathered.json`.
- `ios_interfaces` with `state: rendered` generated offline CLI commands from structured data.
- Jinja2 rendered loopback and management service configuration under `rendered/`.
- `--check --diff` showed the planned Loopback150 configuration without applying it.
- NETCONF and RESTCONF read-only checks produced model-driven evidence.

## Problem Debugged

The main failure was SSH CLI access. RESTCONF and NETCONF authenticated, but Ansible `network_cli` failed at first.

Debugging steps:

1. Confirmed DNS and TCP/22 reachability.
2. Added explicit SSH arguments to disable public-key attempts for the CLI path.
3. Tested raw Paramiko with `look_for_keys=False` and `allow_agent=False`.
4. Used RESTCONF to inspect local IOS usernames and AAA behavior without printing secrets.
5. Created/updated a local IOS user matching the DevNet portal username.
6. Verified raw SSH password authentication and IOS shell authorization.
7. Reran Ansible `network_cli` successfully.

The key lesson was that RESTCONF/NETCONF authentication and IOS CLI SSH authorization are related but separate paths.

## Safety

- Secrets are read from `.env` or environment variables.
- `.env`, `.env.*`, `.venv`, and backups are ignored by Git.
- The default `lab_allow_changes: false` prevents accidental changes.
- Real configuration changes were not applied to the public sandbox.
- Check mode and diff mode were used before any possible change.

## What I Learned

I learned how to run Ansible from WSL, structure network inventory, use Cisco IOS XE modules, separate read-only tasks from change tasks, render CLI from Jinja2 templates, gather structured data from resource modules, and debug AAA problems methodically.
