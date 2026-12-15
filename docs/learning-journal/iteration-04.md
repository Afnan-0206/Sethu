# Follow-up workshop • Protecting pilot data

Objective — Create, verify and restore a library snapshot while the coordinator is stopped. Prerequisites are a local Ubuntu environment, a library fixture and the Python runtime. Expected time is 45–60 minutes. Files are `scripts/backup.py`, `backend/tests/test_backup.py` and the pilot guide. Completion requires a verified archive and a fresh restored directory with matching content.

The coordinator holds an exclusive file lock during operation. A backup takes the same lock without waiting and refuses an active server. It records a digest for every included file and verifies every archived member. The restored path must be new. The rotating operator credential is excluded. Archive verification catches accidental damage, while a digest inside the same archive cannot establish authenticity against an attacker who can rewrite the archive and manifest together.

Pseudocode

```text
acquire exclusive nonblocking library lock
walk managed files, reject symlinks
hash each file and add it to a new archive
write manifest
reopen archive, compare names, lengths and hashes
restore only to a new directory
```

Hashing uses O(B) time for B bytes and bounded streaming memory. Two targeted backup tests and all 36 Python tests passed. Ruff checks passed. The installed Starlette test client issued one deprecation warning. A full power interruption and live user pilot remain open.

Independent exercise — Add a test that corrupts one archived member and proves verification fails without touching the original library. Explain why a backup should live on another physical drive.

Interview questions

1. Why must backup acquire the coordinator lock?
2. What does the file digest detect?
3. Why is restoring into an existing directory risky?
4. What can fail between archive creation and copying it to another drive?
5. How would you make recovery from a power cut measurable?

Suggested commit message — `feat(deploy): add offline verified library backup`.
