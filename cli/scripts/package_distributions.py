"""Prepare registry packages from the checksum-verified six GitHub binaries."""

import argparse
import base64
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import stat
import zipfile

from package_binary import PROJECT, archive_name, binary_name, check_version, read_archive

REPOSITORY = "https://github.com/LIghtJUNction/lightjunction"
DESCRIPTION = "Public-key export and local age and OpenPGP file encryption."
LICENSE = "LicenseRef-AUL-1.0-draft.1"
PLATFORMS = {
    "x86_64-unknown-linux-musl": ("linux-x64", "manylinux_2_17_x86_64.musllinux_1_2_x86_64"),
    "aarch64-unknown-linux-musl": ("linux-arm64", "manylinux_2_17_aarch64.musllinux_1_2_aarch64"),
    "x86_64-apple-darwin": ("osx-x64", "macosx_11_0_x86_64"),
    "aarch64-apple-darwin": ("osx-arm64", "macosx_11_0_arm64"),
    "x86_64-pc-windows-msvc": ("win-x64", "win_amd64"),
    "aarch64-pc-windows-msvc": ("win-arm64", "win_arm64"),
}
README = b"""# lightjunction

Export the bundled GhostKey SSH, age, and OpenPGP public keys and encrypt files
locally with age or GnuPG. This package ships the native ASMX executable.

Run `lightjunction --help` for commands.

[Source and documentation](https://github.com/LIghtJUNction/lightjunction/tree/main/cli)
"""


def read_binaries(assets, version):
    sums = dict((name, digest) for digest, name in (
        row.split() for row in (assets / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    ))
    binaries = {}
    for target in PLATFORMS:
        archive = assets / archive_name(version, target)
        with archive.open("rb") as source:
            digest = hashlib.file_digest(source, "sha256").hexdigest()
        if digest != sums.get(archive.name):
            raise ValueError(f"Invalid release checksum for {archive.name}")
        binaries[target] = read_archive(archive, target)[binary_name(target)]
    return binaries


def create_project(root, binaries):
    root.mkdir()
    (root / "LICENSE").write_bytes((PROJECT / "LICENSE").read_bytes())
    (root / "README.md").write_bytes(README)
    for target, content in binaries.items():
        platform = PLATFORMS[target][0]
        destination = root / "binaries" / platform / binary_name(target)
        destination.parent.mkdir(parents=True)
        destination.write_bytes(content)
        destination.chmod(0o755)


def write_cargo(root, version, binaries):
    create_project(root, binaries)
    (root / "src").mkdir()
    shutil.copyfile(PROJECT / "packaging/cargo/main.rs", root / "src/main.rs")
    (root / "Cargo.toml").write_text(f'''[package]
name = "lightjunction"
version = "{version}"
edition = "2024"
rust-version = "1.85"
description = "{DESCRIPTION}"
repository = "{REPOSITORY}"
license-file = "LICENSE"
readme = "README.md"
include = ["src/**", "binaries/**", "LICENSE", "README.md"]

[lints.rust]
unsafe_code = "forbid"
''', encoding="utf-8")


def write_npm(root, version, binaries):
    create_project(root, binaries)
    launcher = root / "lightjunction.cjs"
    shutil.copyfile(PROJECT / "packaging/npm/lightjunction.cjs", launcher)
    launcher.chmod(0o755)
    metadata = {
        "name": "lightjunction", "version": version, "description": DESCRIPTION,
        "license": "SEE LICENSE IN LICENSE",
        "repository": {"type": "git", "url": f"git+{REPOSITORY}.git", "directory": "cli"},
        "bin": {"lightjunction": "lightjunction.cjs"}, "files": ["lightjunction.cjs", "binaries"],
        "os": ["linux", "darwin", "win32"], "cpu": ["x64", "arm64"],
    }
    (root / "package.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


def write_nuget(root, binaries):
    create_project(root, binaries)
    for source in (PROJECT / "packaging/nuget").iterdir():
        if source.is_file():
            shutil.copyfile(source, root / source.name)


def write_wheel(root, version, target, binary):
    platform = PLATFORMS[target][1]
    stem = f"lightjunction-{version}"
    info = f"{stem}.dist-info"
    metadata = f"""Metadata-Version: 2.4
Name: lightjunction
Version: {version}
Summary: {DESCRIPTION}
License-Expression: {LICENSE}
License-File: LICENSE
Project-URL: Repository, {REPOSITORY}
Description-Content-Type: text/markdown

""".encode() + README
    wheel = "Wheel-Version: 1.0\nRoot-Is-Purelib: false\n"
    wheel += "".join(f"Tag: py3-none-{tag}\n" for tag in platform.split("."))
    executable = f"{stem}.data/scripts/{binary_name(target)}"
    files = {
        executable: binary,
        f"{info}/METADATA": metadata,
        f"{info}/WHEEL": wheel.encode(),
        f"{info}/licenses/LICENSE": (PROJECT / "LICENSE").read_bytes(),
    }
    record = io.StringIO()
    rows = csv.writer(record, lineterminator="\n")
    for name, content in files.items():
        digest = base64.urlsafe_b64encode(hashlib.sha256(content).digest()).decode().rstrip("=")
        rows.writerow((name, f"sha256={digest}", len(content)))
    rows.writerow((f"{info}/RECORD", "", ""))
    files[f"{info}/RECORD"] = record.getvalue().encode()
    with zipfile.ZipFile(root / f"{stem}-py3-none-{platform}.whl", "x") as archive:
        for name, content in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            permissions = 0o755 if name == executable else 0o644
            entry.external_attr = (stat.S_IFREG | permissions) << 16
            archive.writestr(entry, content, compress_type=zipfile.ZIP_DEFLATED)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    check_version(args.version)
    binaries = read_binaries(args.assets, args.version)
    args.output.mkdir(parents=True, exist_ok=False)
    write_cargo(args.output / "cargo", args.version, binaries)
    write_npm(args.output / "npm", args.version, binaries)
    write_nuget(args.output / "nuget", binaries)
    wheels = args.output / "pypi"
    wheels.mkdir()
    for target, binary in binaries.items():
        write_wheel(wheels, args.version, target, binary)


if __name__ == "__main__":
    main()
