"""Prepare stable ASMR package versions (Python 3.11+)."""

from __future__ import annotations

import argparse
import json
import os
import re
import tomllib
from pathlib import Path

NAME = "lightjunction"
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z")
MAX_COMPONENT = 2**64 - 1


def version_parts(value: str) -> tuple[int, int, int]:
    if not VERSION.fullmatch(value):
        raise ValueError(f"Expected a stable MAJOR.MINOR.PATCH version, got {value!r}")
    major, minor, patch = map(int, value.split("."))
    if max(major, minor, patch) > MAX_COMPONENT:
        raise ValueError("Version components must fit an unsigned 64-bit integer")
    return major, minor, patch


def next_version(current: str, bump: str, custom: str) -> str:
    parts = version_parts(current)
    if custom:
        if bump != "none":
            raise ValueError("An exact version cannot be combined with a version bump")
        if version_parts(custom) <= parts:
            raise ValueError(
                "An exact version must be newer; use bump=none for the current version"
            )
        return custom
    major, minor, patch = parts
    match bump:
        case "none":
            return current
        case "patch":
            result = f"{major}.{minor}.{patch + 1}"
        case "minor":
            result = f"{major}.{minor + 1}.0"
        case "major":
            result = f"{major + 1}.0.0"
        case _:
            raise ValueError(f"Unsupported bump: {bump!r}")
    version_parts(result)
    return result


def replace_version(block: str, value: str) -> str:
    updated, count = re.subn(
        r'(?m)^version\s*=\s*"[^"\n]*"(?:\s*#[^\n]*)?$',
        f'version = "{value}"',
        block,
    )
    if count != 1:
        raise ValueError("Expected exactly one standalone version in the package table")
    return updated


def prepare(project: Path, bump: str = "none", custom: str = "") -> tuple[str, bool]:
    manifest_path = project / "asmr.toml"
    manifest = manifest_path.read_text(encoding="utf-8")
    package = tomllib.loads(manifest)["package"]
    if package["name"] != NAME:
        raise ValueError("Refusing to release a different package")
    current = package["version"]
    target = next_version(current, bump, custom)
    if target == current:
        return target, False
    package_table = re.search(r"(?ms)^\[package\]\n.*?(?=^\[|\Z)", manifest)
    if package_table is None:
        raise ValueError("Expected a standalone [package] table")
    updated = (
        manifest[: package_table.start()]
        + replace_version(package_table.group(), target)
        + manifest[package_table.end() :]
    )
    tomllib.loads(updated)
    manifest_path.write_text(updated, encoding="utf-8", newline="\n")
    return target, True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    prepare_parser = subcommands.add_parser("prepare", help="Validate and update the ASMR version")
    prepare_parser.add_argument("--bump", choices=["none", "patch", "minor", "major"], default="none")
    prepare_parser.add_argument("--version", default="")
    args = parser.parse_args()
    project = Path(__file__).resolve().parents[1]
    try:
        version, changed = prepare(project, args.bump, args.version)
        outputs = {
            "version": version,
            "tag": f"cli-v{version}",
            "changed": str(changed).lower(),
        }
        print(json.dumps(outputs))
        if output := os.environ.get("GITHUB_OUTPUT"):
            with Path(output).open("a", encoding="utf-8") as target:
                target.write("".join(f"{key}={value}\n" for key, value in outputs.items()))
    except (ValueError, KeyError, OSError) as error:
        parser.exit(1, f"Release failed: {error}\n")


if __name__ == "__main__":
    main()
