"""Create and verify an offline snapshot of a SETHU library."""

import argparse
import fcntl
import hashlib
import json
import tarfile
from pathlib import Path


def backup(source: Path, target: Path) -> dict:
    source = source.resolve(strict=True)
    target = target.resolve()
    if not source.is_dir() or target.exists() or source in target.parents:
        raise ValueError("Choose an existing library and a new archive outside it")
    lock_path = source / "coordinator.lock"
    with lock_path.open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Stop the SETHU server before backup") from error
        if not (source / "state.sqlite3").is_file():
            raise ValueError("Library database is missing")
        files = []
        for path in sorted(source.rglob("*")):
            if path.is_symlink():
                raise ValueError(f"Refusing symlink {path}")
            if not path.is_file() or path.name in ("coordinator.lock", "admin.token"):
                continue
            relative = path.relative_to(source).as_posix()
            if relative.startswith("../"):
                raise ValueError("Path escaped library")
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            files.append(
                {"path": relative, "size": path.stat().st_size, "sha256": digest}
            )
        manifest = {"format": 1, "files": files}
        with tarfile.open(target, "x:gz") as archive:
            for row in files:
                archive.add(source / row["path"], arcname=row["path"], recursive=False)
            data = json.dumps(manifest, sort_keys=True).encode()
            import io

            info = tarfile.TarInfo("manifest.json")
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
        return manifest


def verify(archive_path: Path) -> dict:
    with tarfile.open(archive_path, "r:gz") as archive:
        members = archive.getmembers()
        names = [member.name for member in members]
        if len(names) != len(set(names)) or names.count("manifest.json") != 1:
            raise ValueError("Duplicate or missing archive member")
        manifest = json.load(archive.extractfile("manifest.json"))
        if manifest.get("format") != 1:
            raise ValueError("Unknown backup format")
        rows = {row["path"]: row for row in manifest["files"]}
        if set(names) != set(rows) | {"manifest.json"} or "state.sqlite3" not in rows:
            raise ValueError("Manifest does not match archive")
        for member in members:
            if member.name == "manifest.json":
                continue
            if (
                not member.isfile()
                or Path(member.name).is_absolute()
                or ".." in Path(member.name).parts
            ):
                raise ValueError("Unsafe archive member")
            stream = archive.extractfile(member)
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if (
                member.size != rows[member.name]["size"]
                or digest != rows[member.name]["sha256"]
            ):
                raise ValueError(f"Damaged member {member.name}")
        return manifest


def restore(archive_path: Path, target: Path) -> dict:
    manifest = verify(archive_path)
    if target.exists():
        raise ValueError("Restore target already exists")
    target.mkdir(parents=True)
    with tarfile.open(archive_path, "r:gz") as archive:
        for row in manifest["files"]:
            destination = target / row["path"]
            destination.parent.mkdir(parents=True, exist_ok=True)
            with (
                archive.extractfile(row["path"]) as source,
                destination.open("xb") as output,
            ):
                import shutil

                shutil.copyfileobj(source, output)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_subparsers(dest="action", required=True)
    create = action.add_parser("create")
    create.add_argument("library", type=Path)
    create.add_argument("archive", type=Path)
    check = action.add_parser("verify")
    check.add_argument("archive", type=Path)
    recovery = action.add_parser("restore")
    recovery.add_argument("archive", type=Path)
    recovery.add_argument("new_library", type=Path)
    args = parser.parse_args()
    if args.action == "create":
        report = backup(args.library, args.archive)
    elif args.action == "restore":
        report = restore(args.archive, args.new_library)
    else:
        report = verify(args.archive)
    print(f"Verified {len(report['files'])} files")


if __name__ == "__main__":
    main()
