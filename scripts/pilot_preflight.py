"""Read-only readiness checks for a local or authorized private-LAN pilot."""

import argparse
import ipaddress
import json
import shutil
import socket
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def assess(host: str, port: int, data: Path) -> list[dict]:
    checks = []

    def record(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "ok": ok, "detail": detail})

    try:
        address = ipaddress.IPv4Address(host)
        valid = (
            address.is_private
            and not address.is_unspecified
            and not address.is_reserved
        )
        record("bind address", valid, str(address))
        if not valid:
            return checks
    except ipaddress.AddressValueError:
        record("bind address", False, "Enter a numeric private IPv4 interface address")
        return checks

    record(
        "engine",
        (ROOT / "engine/build/release/sethu-engine").is_file(),
        "Release worker",
    )
    record(
        "frontend",
        (ROOT / "frontend/dist/index.html").is_file(),
        "Production browser bundle",
    )
    try:
        import fastapi  # noqa: F401
        import uvicorn  # noqa: F401

        record("Python runtime", True, sys.executable)
    except ImportError as error:
        record("Python runtime", False, str(error))

    target = data.resolve()
    record("data directory", target != ROOT, str(target))
    if target.exists():
        record(
            "data access",
            target.is_dir() and target.stat().st_mode & 0o200 != 0,
            str(target),
        )
    free = shutil.disk_usage(target if target.exists() else ROOT).free
    record(
        "free disk",
        free > 0,
        f"{free // 1_048_576} MiB free; compare with your storage budget",
    )
    if address.is_loopback:
        record("device route", True, "Host only; a phone needs a private interface")
    else:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
                probe.bind((host, port))
            record("interface and port", True, f"{host}:{port} can bind in this OS")
        except OSError as error:
            record("interface and port", False, str(error))
    return checks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--data", type=Path, default=ROOT / "var/library")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Port must be between 1 and 65535")
    checks = assess(args.host, args.port, args.data)
    if args.json:
        print(json.dumps(checks, indent=2))
    else:
        for row in checks:
            print(f"{'PASS' if row['ok'] else 'FAIL'}  {row['check']}  {row['detail']}")
    return 0 if all(row["ok"] for row in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
