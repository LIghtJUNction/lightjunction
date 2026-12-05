"""Run the retained black-box CLI tests against an ASMX executable."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def main():
    executable = "lightjunction.exe" if os.name == "nt" else "lightjunction"
    binary = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "build" / executable
    package = tomllib.loads((ROOT / "asmr.toml").read_text(encoding="utf-8"))["package"]
    environment = os.environ.copy()
    environment.update({
        "CARGO_BIN_EXE_lightjunction": str(binary),
        "CARGO_PKG_VERSION": package["version"],
        "CARGO_MANIFEST_DIR": str(ROOT),
    })
    with tempfile.TemporaryDirectory() as directory:
        for suite in ("cli", "crypto_cli"):
            runner = Path(directory) / f"{suite}{'.exe' if os.name == 'nt' else ''}"
            subprocess.run(
                ["rustc", "--edition=2024", "--test", ROOT / "tests" / f"{suite}.rs", "-o", runner],
                env=environment, check=True,
            )
            subprocess.run([runner], check=True)


if __name__ == "__main__":
    main()
