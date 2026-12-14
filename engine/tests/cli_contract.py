"""Black-box checks for the built engine. CTest supplies the path and version."""

import subprocess
import sys
import unittest
from pathlib import Path

USAGE = "Usage: sethu-engine --version | --help\n"


class EngineCliTest(unittest.TestCase):
    executable: Path
    version: str

    def check_cli(
        self, *arguments: str, code: int, out: str = "", err: str = ""
    ) -> None:
        result = subprocess.run(
            [self.executable, *arguments],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertEqual(result.stdout, out)
        self.assertEqual(result.stderr, err)

    def test_version(self) -> None:
        self.check_cli("--version", code=0, out=f"sethu-engine {self.version}\n")

    def test_help(self) -> None:
        self.check_cli("--help", code=0, out=USAGE)

    def test_missing_option(self) -> None:
        self.check_cli(code=2, err=USAGE)

    def test_unknown_option(self) -> None:
        self.check_cli("--download", code=2, err=USAGE)

    def test_extra_option(self) -> None:
        self.check_cli("--version", "--help", code=2, err=USAGE)


if __name__ == "__main__":
    EngineCliTest.executable = Path(sys.argv.pop(1)).resolve()
    EngineCliTest.version = sys.argv.pop(1)
    unittest.main()
