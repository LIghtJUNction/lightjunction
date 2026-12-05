"""Decryption cleanup and plaintext handling; no real user keys/devices."""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def isolated_env(tmp_path: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("LIGHTJUNCTION_")}
    home = tmp_path / "home"
    (home / ".ssh").mkdir(parents=True)
    env.update(HOME=str(home), TMPDIR=str(tmp_path), LC_ALL="C.UTF-8")
    return env


def decrypt_fixture(tmp_path: Path, mode: str) -> tuple[dict[str, str], Path]:
    env = isolated_env(tmp_path)
    tools = tmp_path / "bin"
    tools.mkdir()
    for command in ("cat", "mktemp", "rm", "sleep"):
        executable = shutil.which(command)
        assert executable
        (tools / command).symlink_to(executable)
    plugin = tools / "age-plugin-yubikey"
    plugin.write_text("#!/bin/bash\nprintf synthetic-identity\n")
    plugin.chmod(0o755)
    age = tools / "age"
    age.write_text(
        """#!/bin/bash
count=0
[[ ! -f "$HOME/count" ]] || read -r count < "$HOME/count"
count=$((count+1))
printf '%s\\n' "$count" > "$HOME/count"
if [[ "$TEST_MODE" == success ]]; then printf plaintext; exit 0; fi
if [[ "$count" == 1 ]]; then exit 17; fi
if [[ "$TEST_MODE" == interrupt ]]; then
    printf ready > "$HOME/ready"
    sleep 30
fi
exit 29
"""
    )
    age.chmod(0o755)
    env.update(PATH=str(tools), TEST_MODE=mode)
    ciphertext = tmp_path / "ciphertext"
    ciphertext.write_text(
        "-----BEGIN AGE ENCRYPTED FILE-----\nYWJj\n-----END AGE ENCRYPTED FILE-----\n"
    )
    return env, ciphertext


@pytest.mark.parametrize("mode,status", [("success", 0), ("failure", 29)])
def test_decrypt_cleans_temp_identity_and_preserves_status(
    tmp_path: Path, mode: str, status: int
) -> None:
    env, ciphertext = decrypt_fixture(tmp_path, mode)
    bash = shutil.which("bash")
    assert bash
    before = set(tmp_path.iterdir())
    result = subprocess.run(
        [bash, "scripts/decrypt-message.sh", str(ciphertext)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )
    assert result.returncode == status, result.stderr
    assert set(tmp_path.iterdir()) == before
    assert result.stdout == ("plaintext" if mode == "success" else "")


@pytest.mark.parametrize(
    "signum,status", [(signal.SIGTERM, 143), (signal.SIGINT, 130), (signal.SIGHUP, 129)]
)
def test_decrypt_signal_cleans_temp_identity(tmp_path: Path, signum: int, status: int) -> None:
    env, ciphertext = decrypt_fixture(tmp_path, "interrupt")
    bash = shutil.which("bash")
    assert bash
    before = set(tmp_path.iterdir())
    process = subprocess.Popen(
        [bash, "scripts/decrypt-message.sh", str(ciphertext)],
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        deadline = time.monotonic() + 5
        while not (tmp_path / "home/ready").exists() and time.monotonic() < deadline:
            time.sleep(0.01)
        assert (tmp_path / "home/ready").exists()
        assert set(tmp_path.iterdir()) != before
        os.killpg(process.pid, signum)
        _, stderr = process.communicate(timeout=5)
        assert process.returncode == status, stderr
        assert set(tmp_path.iterdir()) == before
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate(timeout=5)


@pytest.mark.parametrize("backend", ["yubikey", "age-default", "gpg"])
@pytest.mark.parametrize(
    "plaintext", [b"", b"line", b"line\n", b"line\n\n", b"a\x00b", b"\x00\xff\n"]
)
@pytest.mark.parametrize("use_stdin", [False, True])
def test_silent_decryption_preserves_plaintext_bytes(
    tmp_path: Path, backend: str, plaintext: bytes, use_stdin: bool
) -> None:
    env, ciphertext = decrypt_fixture(tmp_path, "success")
    payload = tmp_path / "payload"
    payload.write_bytes(plaintext)
    env["PAYLOAD"] = str(payload)
    tools = tmp_path / "bin"
    if backend != "yubikey":
        (tools / "age-plugin-yubikey").unlink()
    if backend == "age-default":
        keys = tmp_path / "home/.config/age/keys.txt"
        keys.parent.mkdir(parents=True)
        keys.write_text("synthetic identity")
    decryptor = tools / ("gpg" if backend == "gpg" else "age")
    decryptor.write_text('#!/bin/bash\ncat >/dev/null\ncat -- "$PAYLOAD"\n')
    decryptor.chmod(0o755)
    bash = shutil.which("bash")
    assert bash
    before = set(tmp_path.iterdir())
    result = subprocess.run(
        [bash, "scripts/decrypt-message.sh", "-" if use_stdin else str(ciphertext)],
        input=ciphertext.read_bytes() if use_stdin else None,
        cwd=ROOT,
        env=env,
        capture_output=True,
        check=False,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == plaintext
    assert set(tmp_path.iterdir()) == before


def test_failed_silent_attempt_does_not_leak_partial_plaintext(tmp_path: Path) -> None:
    env, ciphertext = decrypt_fixture(tmp_path, "failure")
    tools = tmp_path / "bin"
    (tools / "age").write_text("#!/bin/bash\nprintf partial-secret\nexit 17\n")
    gpg = tools / "gpg"
    gpg.write_text("#!/bin/bash\nprintf final-plaintext\n")
    gpg.chmod(0o755)
    bash = shutil.which("bash")
    assert bash
    before = set(tmp_path.iterdir())
    result = subprocess.run(
        [bash, "scripts/decrypt-message.sh", str(ciphertext)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        check=False,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == b"final-plaintext"
    assert set(tmp_path.iterdir()) == before


@pytest.mark.parametrize(
    "plaintext", [b"", b"line", b"line\n", b"line\n\n", b"a\x00b", b"\x00\xff\n"]
)
def test_real_age_decryption_round_trip_is_byte_exact(tmp_path: Path, plaintext: bytes) -> None:
    age, keygen, bash = shutil.which("age"), shutil.which("age-keygen"), shutil.which("bash")
    if not age or not keygen or not bash:
        pytest.skip("age, age-keygen and bash are required")
    env, ciphertext = decrypt_fixture(tmp_path, "success")
    tools = tmp_path / "bin"
    (tools / "age-plugin-yubikey").unlink()
    (tools / "age").unlink()
    (tools / "age").symlink_to(age)
    keys = tmp_path / "home/.config/age/keys.txt"
    keys.parent.mkdir(parents=True)
    subprocess.run([keygen, "-o", str(keys)], capture_output=True, check=True, timeout=10)
    recipient = (
        subprocess.run([keygen, "-y", str(keys)], capture_output=True, check=True, timeout=10)
        .stdout.decode()
        .strip()
    )
    encrypted = subprocess.run(
        [age, "--armor", "-r", recipient],
        input=plaintext,
        capture_output=True,
        check=True,
        timeout=10,
    )
    ciphertext.write_bytes(encrypted.stdout)
    before = set(tmp_path.iterdir())
    result = subprocess.run(
        [bash, "scripts/decrypt-message.sh", str(ciphertext)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        check=False,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == plaintext
    assert set(tmp_path.iterdir()) == before
