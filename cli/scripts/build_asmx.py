"""Build the portable assembly CLI with ASMX and the selected target SDK."""

import argparse
import json
import os
import platform
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIN = "d4f45fafd5c647f19fa3f281fd323815d86d6f77"
TARGETS = {
    "x86_64-unknown-linux-musl", "aarch64-unknown-linux-musl",
    "x86_64-linux-gnu", "aarch64-linux-gnu",
    "x86_64-apple-darwin", "aarch64-apple-darwin",
    "x86_64-pc-windows-msvc", "aarch64-pc-windows-msvc",
}


def native_target():
    machine = platform.machine().lower()
    cpu = {"amd64": "x86_64", "arm64": "aarch64"}.get(machine, machine)
    system = {"linux": "linux-gnu", "darwin": "apple-darwin", "win32": "pc-windows-msvc"}
    return f"{cpu}-{system[sys.platform]}"


def run(*args):
    subprocess.run(args, check=True)


def compiler():
    override = os.environ.get("ASMX")
    if override:
        return Path(override).resolve()
    checkout = ROOT / "build" / "asmx-tool"
    if not (checkout / "asmx").exists():
        checkout.mkdir(parents=True, exist_ok=True)
        run("git", "-C", checkout, "init", "-q")
        run("git", "-C", checkout, "fetch", "--depth=1", "https://github.com/asmrsh/asmx.git", PIN)
        run("git", "-C", checkout, "checkout", "--detach", "FETCH_HEAD")
    revision = subprocess.check_output(["git", "-C", checkout, "rev-parse", "HEAD"], text=True).strip()
    if revision != PIN:
        raise SystemExit(f"ASMX checkout must be at {PIN}. Set ASMX to use another checkout.")
    return checkout / "asmx"


def quote(value):
    return json.dumps(value, ensure_ascii=False)


def program(target):
    version = tomllib.loads((ROOT / "asmr.toml").read_text(encoding="utf-8"))["package"]["version"]
    const = {"version_text": f"lightjunction {version}\n"}
    for language in ("en", "zh"):
        const[f"help_{language}"] = (ROOT / "asm" / f"help-{language}.txt").read_text(encoding="utf-8")
    keys = {
        name: (ROOT / "keys" / filename).read_bytes().decode("utf-8")
        for name, filename in (("age", "age-recipients.txt"), ("gpg", "pubkey.asc"), ("ssh", "ssh-public-keys.txt"))
    }
    const.update({f"key_{name}": value for name, value in keys.items()})
    recipients = [row.strip() for row in keys["age"].splitlines()
                  if row.strip() and not row.lstrip().startswith("#")]
    const["age_recipients"] = "\0".join(recipients) + "\0\0"
    examples = [
        "lightjunction encrypt age --input note.txt --output note.txt.age",
        "lightjunction encrypt gpg --input note.txt --output note.txt.gpg",
    ]
    for lang, title in [("en", "Encrypt a file"), ("zh", "加密文件")]:
        sections = [
            ("age", [keys["age"].rstrip(), "lightjunction keys age"]),
            ("OpenPGP", ["EB21B83AB1E982DF66F08387A67178405F7736FD", "lightjunction keys gpg"]),
            ("SSH", [keys["ssh"].rstrip(), "lightjunction keys ssh"]),
            (title, examples),
        ]
        const[f"summary_{lang}"] = "".join(f"\n  {title}\n\n" + "".join(f"  {line}\n" for line in lines)
                                             for title, lines in sections) + "\n"
        for name, entries in [("all", sections), *((n, [(n, [k])]) for n, k in keys.items())]:
            rendered = json.dumps({"command": "keys", "language": lang, "sections": [
                {"title": title, "lines": lines} for title, lines in entries
            ]}, ensure_ascii=False, separators=(",", ":"))
            # Match the original CLI's escaping for all ASCII controls.
            rendered = rendered.replace(r"\n", r"\u000a").replace(r"\t", r"\u0009").replace(r"\r", r"\u000d")
            const[f"json_{name}_{lang}"] = rendered + "\n"
    data = "".join(f".const {name}, {quote(value + chr(0))}\n"
                   for name, value in const.items())
    assembly = ROOT / "asm"
    sources = sorted(assembly.glob("*.pa"))
    platform = assembly / "platform"
    if target.endswith("-windows-msvc"):
        sources.append(platform / "windows-common.pa")
    else:
        sources.extend([platform / "posix.pa", platform / (
            "darwin.pa" if target.endswith("-apple-darwin") else "linux.pa"
        )])
        if target == "x86_64-apple-darwin":
            constants = (platform / "dirent-darwin-x86_64.pa").read_text(encoding="utf-8")
            data += constants
        else:
            sources.append(platform / "dirent-native.pa")
        if target == "aarch64-apple-darwin":
            data += (platform / "varargs-darwin-arm64.pa").read_text(encoding="utf-8")
        else:
            sources.append(platform / "varargs-native.pa")
    headings, functions = zip(*(path.read_text(encoding="utf-8").split(".func ", 1)
                                for path in sources), strict=True)
    arg_bytes = (7 + 2 * len(recipients)) * 8
    data += f".const age_argument_bytes, {', '.join(map(str, arg_bytes.to_bytes(8, 'little')))}\n"
    return data + "\n".join(headings) + ".func " + "\n.func ".join(functions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("triple", nargs="?", choices=sorted(TARGETS))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--sysroot", type=Path)
    args = parser.parse_args()
    target = args.triple or native_target()
    windows = target.endswith("-windows-msvc")
    musl = target.endswith("-linux-musl")
    if musl and not args.sysroot:
        parser.error("--sysroot is required for a musl target")
    binary = "lightjunction.exe" if windows else "lightjunction"
    output = (args.output or ROOT / "build" / (target if args.triple else "") / binary).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    clang = os.environ.get("CLANG", "clang")
    asmx = compiler()
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        build = Path(scratch)
        source = build / "lightjunction.pa"
        source.write_text(program(target), encoding="utf-8")
        obj = build / ("lightjunction.obj" if windows else "lightjunction.o")
        sdk = ["--sysroot", str(args.sysroot.resolve())] if args.sysroot else []
        run(sys.executable, "-X", "utf8", asmx, source, "--clang", clang, "--target", target, "--emit", "obj", "-o", obj)
        platform_objects = []
        if windows:
            adapter = build / "windows.obj"
            run(sys.executable, "-X", "utf8", asmx, ROOT / "asm" / "platform" / "windows.pa",
                "--clang", clang, "--target", target, "--emit", "obj", "-o", adapter)
            platform_objects.append(adapter)
        darwin_adapter = {
            "x86_64-apple-darwin": "dirent-darwin-x86_64",
            "aarch64-apple-darwin": "varargs-darwin-arm64",
        }.get(target)
        if darwin_adapter:
            adapter = build / f"{darwin_adapter}.o"
            run(clang, f"--target={target}", *sdk, "-c",
                ROOT / "asm" / "platform" / f"{darwin_adapter}.s", "-o", adapter)
            platform_objects.append(adapter)
        link = []
        startup = []
        libraries = []
        if musl:
            lib = args.sysroot.resolve() / "lib"
            startup = [lib / "crt1.o", lib / "crti.o"]
            cpu = target.split("-", 1)[0]
            builtins = Path(subprocess.check_output(
                [clang, f"--target={cpu}-linux-gnu", "-print-libgcc-file-name"], text=True,
            ).strip())
            if not builtins.is_file():
                parser.error(f"Install GCC runtime support for {cpu}-linux-gnu")
            libraries = [lib / "libc.a", builtins, lib / "crtn.o"]
            link += ["-fuse-ld=lld", "-static", "-nostdlib"]
        if windows:
            link += [
                "-Xlinker", "/entry:wmainCRTStartup",
                "-Xlinker", "bcrypt.lib",
                "-Xlinker", "ole32.lib",
                "-Xlinker", "shell32.lib",
            ]
        run(clang, f"--target={target}", *sdk, *link, *startup, obj, *platform_objects,
            *libraries, "-o", build / binary)
        (build / binary).replace(output)
    print(output)


if __name__ == "__main__":
    main()
