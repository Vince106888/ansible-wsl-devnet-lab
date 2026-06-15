#!/usr/bin/env python3
"""Sanitized SSH/RESTCONF authentication probe for the IOS XE sandbox."""

from __future__ import annotations

import base64
import json
import os
import socket
import ssl
import urllib.error
import urllib.request
from pathlib import Path

import paramiko


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / ".env"


def load_env_file(path: Path) -> None:
    if not path.exists():
        print("Missing .env. Create it from .env.example or use scripts/live_with_getpass.py.")
        raise SystemExit(1)

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def env_required(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        print(f"Missing required environment value: {name}")
        raise SystemExit(1)
    return value


def restconf_get(host: str, username: str, password: str, path: str) -> tuple[int, object | None]:
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
    request = urllib.request.Request(
        f"https://{host}/restconf/data/{path}",
        headers={
            "Accept": "application/yang-data+json",
            "Authorization": f"Basic {token}",
        },
    )
    context = ssl._create_unverified_context()
    try:
        with urllib.request.urlopen(request, context=context, timeout=20) as response:
            body = response.read().decode("utf-8", errors="replace")
            return response.status, json.loads(body) if body.strip() else None
    except urllib.error.HTTPError as exc:
        return exc.code, None


def list_local_cli_users(host: str, username: str, password: str) -> list[str]:
    status, data = restconf_get(
        host,
        username,
        password,
        "Cisco-IOS-XE-native:native/username",
    )
    print(f"RESTCONF username lookup: HTTP {status}")
    if status != 200 or not isinstance(data, dict):
        return []

    names: list[str] = []
    for item in data.get("Cisco-IOS-XE-native:username", []):
        if isinstance(item, dict) and item.get("name"):
            names.append(str(item["name"]))
    return names


def probe_ssh_banner(host: str, port: int) -> None:
    with socket.create_connection((host, port), timeout=10) as sock:
        banner = sock.recv(100).decode(errors="replace").strip()
    print(f"SSH TCP reachability: ok ({banner})")


def probe_paramiko(host: str, port: int, username: str, password: str) -> bool:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(
            host,
            port=port,
            username=username,
            password=password,
            look_for_keys=False,
            allow_agent=False,
            timeout=20,
            auth_timeout=20,
            banner_timeout=20,
        )
        print("Paramiko SSH password authentication: ok")
        return True
    except paramiko.AuthenticationException as exc:
        print(f"Paramiko SSH password authentication: failed ({exc})")
        return False
    finally:
        client.close()


def main() -> int:
    load_env_file(ENV_PATH)

    host = env_required("IOSXE_HOST")
    username = env_required("IOSXE_USER")
    password = env_required("IOSXE_PASSWORD")
    port = int(os.environ.get("IOSXE_PORT", "22"))

    print("Credentials loaded from .env; password is not displayed.")
    print(f"Target: {host}:{port}")
    print(f"Username: {username}")
    print(f"Paramiko version: {paramiko.__version__}")

    probe_ssh_banner(host, port)
    cli_ok = probe_paramiko(host, port, username, password)
    if cli_ok:
        return 0

    users = list_local_cli_users(host, username, password)
    if users:
        print("Local IOS CLI users visible by RESTCONF: " + ", ".join(users))
        if username not in users:
            print(
                "Diagnosis: RESTCONF credentials work, but this username is not a local "
                "IOS CLI user. Use the sandbox's SSH/CLI credential, or create a dedicated "
                "local lab user before running network_cli playbooks."
            )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
