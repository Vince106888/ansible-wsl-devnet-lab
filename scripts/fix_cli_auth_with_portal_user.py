#!/usr/bin/env python3
"""Create/update a local IOS CLI user that matches the DevNet portal user."""

from __future__ import annotations

import base64
import json
import os
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import paramiko


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / ".env"


def load_env_file(path: Path) -> None:
    if not path.exists():
        print("Missing .env. Create it from .env.example with the active DevNet values.")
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


def create_local_user(host: str, username: str, password: str) -> None:
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
    key = urllib.parse.quote(username, safe="")
    request = urllib.request.Request(
        f"https://{host}/restconf/data/Cisco-IOS-XE-native:native/username={key}",
        data=json.dumps(
            {
                "Cisco-IOS-XE-native:username": {
                    "name": username,
                    "privilege": 15,
                    "secret": {"encryption": "0", "secret": password},
                }
            }
        ).encode("utf-8"),
        headers={
            "Accept": "application/yang-data+json",
            "Content-Type": "application/yang-data+json",
            "Authorization": f"Basic {token}",
        },
        method="PUT",
    )
    context = ssl._create_unverified_context()
    try:
        with urllib.request.urlopen(request, context=context, timeout=30) as response:
            print(f"RESTCONF local-user update: HTTP {response.status}")
    except urllib.error.HTTPError as exc:
        print(f"RESTCONF local-user update failed: HTTP {exc.code}")
        raise SystemExit(2) from exc


def test_ssh_shell(host: str, username: str, password: str) -> None:
    with socket.create_connection((host, 22), timeout=10) as sock:
        banner = sock.recv(100).decode(errors="replace").strip()
    print(f"SSH TCP reachability: ok ({banner})")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(
            host,
            port=22,
            username=username,
            password=password,
            look_for_keys=False,
            allow_agent=False,
            timeout=20,
            auth_timeout=20,
            banner_timeout=20,
        )
        print("SSH password authentication: ok")
        channel = client.invoke_shell(term="vt100", width=160, height=48)
        time.sleep(2)
        output = ""
        while channel.recv_ready():
            output += channel.recv(65535).decode(errors="replace")
            time.sleep(0.1)
        if "Authorization failed" in output:
            print("SSH shell authorization: failed")
            raise SystemExit(3)
        print("SSH shell authorization: ok")
    finally:
        client.close()


def main() -> int:
    load_env_file(ENV_PATH)
    host = env_required("IOSXE_HOST")
    username = env_required("IOSXE_USER")
    password = env_required("IOSXE_PASSWORD")

    print("This updates IOS local user configuration through RESTCONF.")
    print("Password is read from .env and is not displayed.")
    print(f"Target: {host}")
    print(f"Username: {username}")
    create_local_user(host, username, password)
    test_ssh_shell(host, username, password)
    print("CLI auth repair complete. Run scripts/live_readonly_check.sh next.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
