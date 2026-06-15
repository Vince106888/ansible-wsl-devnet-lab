#!/usr/bin/env python3
"""Run a live Ansible command after prompting for DevNet credentials."""

import getpass
import os
import subprocess
import sys


def prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{label}{suffix}: ").strip()
    return value or default


def main() -> int:
    env = os.environ.copy()
    env["IOSXE_HOST"] = prompt("IOSXE_HOST", "devnetsandboxiosxec8k.cisco.com")
    env["IOSXE_USER"] = prompt("IOSXE_USER")
    password = getpass.getpass("IOSXE_PASSWORD: ")
    enable_password = getpass.getpass("IOSXE_ENABLE_PASSWORD [same as password]: ")
    env["IOSXE_PASSWORD"] = password
    env["IOSXE_ENABLE_PASSWORD"] = enable_password or password

    command = sys.argv[1:] or ["ansible-playbook", "playbooks/00_preflight.yml"]
    return subprocess.run(command, env=env, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())

