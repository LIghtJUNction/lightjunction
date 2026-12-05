"""Run the retained black-box CLI tests against an ASMX executable."""

import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def check_windows_backend(binary, directory):
    base = Path(directory) / '拡張 テスト'
    tools = base / "tools"
    temporary = base / "temp space"
    tools.mkdir(parents=True)
    temporary.mkdir()
    age = tools / "age.exe"
    subprocess.run(["rustc", "--edition=2024", ROOT / "tests/windows-backend.rs", "-o", age], check=True)
    shutil.copyfile(age, tools / "gpg.exe")
    input_path = base / "输入.txt"
    input_path.write_bytes(b"plaintext\0bytes\xff\n")
    environment = dict(os.environ, PATH=str(tools), TMP=str(temporary), TEMP=str(temporary))
    for backend in ("age", "gpg"):
        output = base / f"{backend} 密文.out"
        arguments = [binary, "--no-timing", "encrypt", backend, "--input", input_path, "-o", output]
        completed = subprocess.run(arguments, env=environment, capture_output=True)
        assert completed.returncode == 0, completed.stderr
        assert output.read_bytes() == b"fixture:" + input_path.read_bytes()
        failed = subprocess.run(arguments, env=environment, capture_output=True)
        assert failed.returncode == 1, failed.stderr
        output.unlink()
        failed = subprocess.run(arguments, env=dict(environment, LIGHTJUNCTION_TEST_FAIL="1"), capture_output=True)
        assert failed.returncode == 1, failed.stderr
        assert not output.exists()
        assert not list(temporary.iterdir()), list(temporary.iterdir())
    for literal in ("", '拡張 "quoted"\\test\n' * 1_000):
        completed = subprocess.run(
            [binary, "--no-timing", "e", literal],
            env=environment, capture_output=True, timeout=30,
        )
        assert completed.returncode == 0, completed.stderr
        assert completed.stdout == b"fixture:" + literal.encode("utf-8")
    completed = subprocess.run(
        [binary, "email", "--pipe", "e", "--pipe", "encrypt", "age"],
        env=environment, capture_output=True, timeout=30,
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stdout == b"fixture:fixture:lightjunction.me@gmail.com\n"
    assert not list(temporary.iterdir()), list(temporary.iterdir())
    print("PASS: Windows backend arguments, Unicode paths, chained input and staged output")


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
        if os.name == "nt":
            check_windows_backend(binary, directory)


if __name__ == "__main__":
    main()
