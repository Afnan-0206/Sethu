import hashlib
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.fixture import Origin

DATA = bytes(range(256)) * 2048
KEY = hashlib.sha256(DATA).hexdigest()


class Transfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.origin = Origin({"/file": DATA, "/empty": b""})

    @classmethod
    def tearDownClass(cls):
        cls.origin.close()

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / (KEY + ".part")
        self.origin.mode = "normal"
        self.origin.delay = 0

    def start(self, data=DATA, path="/file"):
        cmd = [
            EXE,
            "--worker",
            hashlib.sha256(data).hexdigest(),
            str(len(data)),
            "16384",
            "0",
        ]
        p = subprocess.Popen(
            cmd,
            cwd=self.folder.name,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        p.stdin.write(self.origin.url + path + "\n")
        p.stdin.close()
        return p

    def run_job(self, mode, success, data=DATA, path="/file"):
        self.origin.mode = mode
        p = self.start(data, path)
        code = p.wait(timeout=10)
        log = p.stdout.read()
        p.stdout.close()
        self.assertEqual(code, 0 if success else 1, log)
        if success:
            self.assertIn("verified", log)
            self.assertEqual(
                (
                    self.path.parent / (hashlib.sha256(data).hexdigest() + ".part")
                ).read_bytes(),
                data,
            )
        return log

    def test_killed_process(self):
        self.origin.delay = 0.01
        p = self.start()
        try:
            for _ in range(200):
                if self.path.exists() and self.path.stat().st_size > 0:
                    break
                time.sleep(0.005)
        finally:
            p.kill()
            p.wait()
            p.stdout.close()
        offset = self.path.stat().st_size
        self.assertTrue(0 < offset < len(DATA))
        self.origin.delay = 0
        self.run_job("normal", True)
        self.assertEqual(self.origin.hits[-1][1], f"bytes={offset}-")

    def test_bad_resume(self):
        self.run_job("cut", False)
        before = self.path.read_bytes()
        self.assertEqual(before, DATA[: len(DATA) // 2])
        self.assertIn("invalid_range", self.run_job("bad-range", False))
        self.assertEqual(self.path.read_bytes(), before)
        self.run_job("normal", True)

    def test_restart(self):
        for mode in ("ignore", "changed"):
            self.run_job("cut", False)
            self.run_job(mode, True)
            self.path.unlink()

    def test_corrupt_first_block_restarts(self):
        self.run_job("cut", False)
        with self.path.open("r+b") as f:
            f.write(b"bad")
        self.run_job("normal", True)
        self.assertIsNone(self.origin.hits[-1][1])

    def test_corrupt_second_block_keeps_prefix(self):
        self.run_job("cut", False)
        with self.path.open("r+b") as stream:
            stream.seek(140000)
            stream.write(b"corruption")
        self.run_job("normal", True)
        self.assertEqual(self.origin.hits[-1][1], "bytes=131072-")

    def test_torn_checkpoint(self):
        self.run_job("cut", False)
        log = self.path.with_suffix(".chunks")
        log.write_bytes(log.read_bytes()[:39])
        self.run_job("normal", True)
        self.assertEqual(self.origin.hits[-1][1], "bytes=131072-")

    def test_missing_validator_restarts(self):
        self.run_job("cut-no-tag", False)
        self.run_job("normal", True)
        self.assertIsNone(self.origin.hits[-1][1])

    def test_wrong_tag_on_partial(self):
        self.run_job("cut", False)
        before = self.path.read_bytes()
        self.assertIn("invalid_range", self.run_job("wrong-tag", False))
        self.assertEqual(self.path.read_bytes(), before)

    def test_trusted_digest_required(self):
        bad = bytes([42]) * len(DATA)
        self.assertIn("checksum", self.run_job("normal", False, bad))

    def test_linked_metadata(self):
        other = self.path.parent / "original"
        other.write_bytes(b"unchanged")
        self.path.with_suffix(".chunks").hardlink_to(other)
        self.run_job("normal", False)
        self.assertEqual(other.read_bytes(), b"unchanged")

    def test_metadata(self):
        self.run_job("bad-length", False)
        self.run_job("down", False)
        self.run_job("no-length", True)
        self.run_job("normal", True, b"", "/empty")

    def test_symlink(self):
        other = self.path.parent / "user"
        other.write_text("original")
        self.path.symlink_to(other)
        self.run_job("normal", False)
        self.assertEqual(other.read_text(), "original")


if __name__ == "__main__":
    EXE = str(Path(sys.argv.pop(1)).resolve())
    unittest.main()
