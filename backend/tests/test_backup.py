import tarfile

import pytest

from backend.store import Store
from scripts.backup import backup, restore, verify


def test_offline_backup_and_damage(tmp_path):
    library = tmp_path / "library"
    store = Store(library)
    archive = tmp_path / "snapshot.tar.gz"
    with pytest.raises(RuntimeError, match="Stop"):
        backup(library, archive)
    store.close()
    report = backup(library, archive)
    assert report == verify(archive)
    restored = tmp_path / "restored"
    assert restore(archive, restored) == report
    assert (restored / "state.sqlite3").is_file()
    with pytest.raises(ValueError, match="already exists"):
        restore(archive, restored)
    assert "state.sqlite3" in {row["path"] for row in report["files"]}
    with pytest.raises(ValueError, match="new archive"):
        backup(library, archive)
    with tarfile.open(archive) as stream:
        assert "admin.token" not in stream.getnames()


def test_reject_missing_library(tmp_path):
    with pytest.raises(FileNotFoundError):
        backup(tmp_path / "missing", tmp_path / "new.tar.gz")
