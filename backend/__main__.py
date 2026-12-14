"""Operator entry point. Catalog changes are local, with the server stopped."""

import argparse
import os
from pathlib import Path

from .store import ROOT, Store


def main():
    parser = argparse.ArgumentParser(prog="python -m backend")
    parser.add_argument("--data", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    serve = sub.add_parser("serve")
    serve.add_argument("--demo", action="store_true")
    serve.add_argument("--port", type=int, default=8787)
    serve.add_argument(
        "--lan-address", help="Explicit private interface IP for an authorized LAN"
    )
    for command in ("approve", "import"):
        p = sub.add_parser(command)
        p.add_argument("location")
        p.add_argument("--title", required=True)
        p.add_argument("--category", default="General")
        p.add_argument("--credit", required=True)
        p.add_argument("--mime", default="application/octet-stream")
        if command == "approve":
            p.add_argument("--bytes", type=int, required=True)
            p.add_argument("--sha256", required=True)
    a = parser.parse_args()
    demo = getattr(a, "demo", False)
    base = a.data or ROOT / "var" / ("demo" if demo else "library")
    if demo and a.data:
        parser.error("Demo uses its own private directory")
    os.umask(0o077)
    if a.command == "serve":
        import ipaddress

        import uvicorn

        from .api import create

        host = a.lan_address or "127.0.0.1"
        ip = ipaddress.IPv4Address(host)
        if (
            ip.is_unspecified
            or not ip.is_private
            or ip.is_reserved
            or (demo and not ip.is_loopback)
        ):
            parser.error("Select a private interface. Demo is loopback only.")
        uvicorn.run(
            create(base, None, demo, host),
            host=host,
            port=a.port,
            proxy_headers=False,
            access_log=False,
            limit_concurrency=160,
            ws_max_size=4096,
        )
        return
    s = Store(base)
    try:
        if a.command == "approve":
            s.approve(
                a.sha256, a.title, a.category, a.mime, a.credit, a.bytes, a.location
            )
            print(a.sha256)
        else:
            print(s.ingest(Path(a.location), a.title, a.category, a.mime, a.credit))
    finally:
        s.close()


if __name__ == "__main__":
    main()
