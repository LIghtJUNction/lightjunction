# lightjunction

A small command-line utility for exporting LIghtJUNction’s public keys and encrypting files with age or OpenPGP.

Built from portable ASMX assembly and managed with ASMR. Public keys are bundled for offline use; encryption uses locally installed tools.

## Install

Choose an installation method for your platform.

| Channel | Install command | Requirements |
| --- | --- | --- |
| [PyPI](https://pypi.org/project/lightjunction/) | `uv tool install lightjunction` | uv |
| [ASMR](https://asmrsh.github.io/asmr-index/li/gh/lightjunction) | `asmr install lightjunction` | ASMR on Linux x86-64 |
| [AUR](https://aur.archlinux.org/packages/lightjunction-bin) | `yay -S lightjunction-bin` | Arch Linux with yay |
| [crates.io](https://crates.io/crates/lightjunction) | `cargo install lightjunction --locked` | Cargo and Rust 1.85+ |
| [npm](https://www.npmjs.com/package/lightjunction) | `npm install -g lightjunction` | Node.js and npm |
| [NuGet](https://www.nuget.org/packages/lightjunction/) | `dotnet tool install --global lightjunction` | .NET 10 SDK |

Run `lightjunction --version` to check the installation. If your shell cannot
find the command, add your package manager’s executable directory to `PATH`.

### GitHub installers

The [latest GitHub release](https://github.com/LIghtJUNction/lightjunction/releases/latest)
provides installers and a [manual download](#manual-download) for each supported
platform. The installers download the matching binary, verify its SHA-256, and
install it for the current user.

#### Linux and macOS

The script needs `curl`, `tar` with gzip support, `awk`, `sed`, `mktemp`, and either `sha256sum` or `shasum`.

```sh
installer=$(mktemp) &&
curl -fsSL https://github.com/LIghtJUNction/lightjunction/releases/latest/download/install.sh -o "$installer" &&
sh "$installer" &&
export PATH="$HOME/.local/bin:$PATH"
```

The default directory is `~/.local/bin`. To inspect the script first or choose a version and directory:

```sh
curl -fsSL https://github.com/LIghtJUNction/lightjunction/releases/latest/download/install.sh -o install-lightjunction.sh &&
sh install-lightjunction.sh --version 0.5.2 --install-dir "$HOME/.local/bin"
```

#### Windows

In PowerShell 5.1 or later, download the script and then run it:

```powershell
$installer = Join-Path $env:TEMP ("lightjunction-install-{0}.ps1" -f [guid]::NewGuid())
Invoke-WebRequest 'https://github.com/LIghtJUNction/lightjunction/releases/latest/download/install.ps1' -OutFile $installer -UseBasicParsing -ErrorAction Stop
& $installer
$env:Path = "$env:LOCALAPPDATA\Programs\lightjunction\bin;$env:Path"
```

The default directory is `$env:LOCALAPPDATA\Programs\lightjunction\bin`. If your system blocks unsigned scripts, use the [manual download](#manual-download). To choose a version and directory:

```powershell
& $installer -Version 0.5.2 -InstallDir "$env:LOCALAPPDATA\Programs\lightjunction\bin"
```

The examples add the default install directory to `PATH` for the current session. Both scripts leave shell profiles and persistent `PATH` settings unchanged. For a custom install directory, add that directory to your session's `PATH` before running `lightjunction`. Rerun the installer to update; a version argument accepts `MAJOR.MINOR.PATCH`, without a `v` prefix. `LIGHTJUNCTION_VERSION` and `LIGHTJUNCTION_INSTALL_DIR` provide optional defaults, with explicit arguments taking precedence.

### Manual download

Download an archive and `SHA256SUMS` from the same [GitHub release](https://github.com/LIghtJUNction/lightjunction/releases/latest). Archive names follow `lightjunction-vVERSION-TARGET.tar.gz` on Linux/macOS and `lightjunction-vVERSION-TARGET.zip` on Windows.

| System | CPU | Target |
| --- | --- | --- |
| Linux | x86_64 | `x86_64-unknown-linux-musl` |
| Linux | ARM64 | `aarch64-unknown-linux-musl` |
| macOS | Intel | `x86_64-apple-darwin` |
| macOS | Apple silicon | `aarch64-apple-darwin` |
| Windows | x86_64 | `x86_64-pc-windows-msvc` |
| Windows | ARM64 | `aarch64-pc-windows-msvc` |

Compute the downloaded archive's checksum with the command for your system. These examples use Linux x86_64, macOS Apple silicon, and Windows x86_64; substitute the filename matching your download.

```sh
# Linux
sha256sum lightjunction-v0.5.2-x86_64-unknown-linux-musl.tar.gz
# macOS
shasum -a 256 lightjunction-v0.5.2-aarch64-apple-darwin.tar.gz
```

```powershell
Get-FileHash .\lightjunction-v0.5.2-x86_64-pc-windows-msvc.zip -Algorithm SHA256
```

Compare the complete hash with that archive's entry in `SHA256SUMS`, then extract it and copy `lightjunction` or `lightjunction.exe` into a directory on `PATH`. The checksum manifest comes from the same GitHub release: it checks download integrity and is not an independent publisher signature. Binaries are not signed with a macOS Developer ID or Windows Authenticode certificate; macOS builds are not notarized.

### Build from source

On x86-64 Linux, install [ASMR 0.10.15 or later](https://github.com/asmrsh/asmr/releases), Python 3.11+, Clang, Git, and the system C development files. From a checkout:

```sh
cd cli
asmr build
./build/lightjunction --version
```

The build fetches a pinned ASMX revision into `build/`. Set `ASMX` to the path of an existing ASMX executable to use that checkout.

### Uninstall a binary installation

Remove only the installed executable. For the default locations:

```sh
rm "$HOME/.local/bin/lightjunction"
```

```powershell
Remove-Item "$env:LOCALAPPDATA\Programs\lightjunction\bin\lightjunction.exe"
```

For a custom install directory, remove the executable there. The installers create no persistent profile or `PATH` entries to undo.

## Commands

```sh
lightjunction --help
lightjunction keys
lightjunction keys --json
lightjunction encrypt age --input message.txt --output message.txt.age
```

With no arguments, the command prints help and exits. Public-key export and encryption use plain text or raw bytes and never take over the terminal.

The 3D avatar and its `play`, `avatar`, and `orbit` commands have been removed, along with `--frames` and `--plain`. Older invocations return a usage error with exit status 2.

## Contact by email

```sh
lightjunction email
lightjunction email "Hello, LIghtJUNction."
```

With no text, `email` prints `lightjunction.me@gmail.com`. With text, it opens
the default mail app and fills in the recipient and message body for you to review
and send. It requires a configured `mailto:` handler. Linux also requires
`xdg-open` from `xdg-utils`. Put `--` before text that starts with a dash.

## Chain commands

```sh
lightjunction keys ssh --then email
lightjunction e "Hello" --pipe email
lightjunction keys age --pipe e --pipe email
```

`--then` runs commands in order with their own arguments. `--pipe` passes the
previous command's output to `encrypt`, `e`, or `email`. Leave out the receiving
command's text or input file. Use `e` or `encrypt --armor` when piping ciphertext
to email. A failed step stops the chain. Place `--` immediately before a literal
`--then` or `--pipe` argument.

## Public keys


Choose a format to print its raw public key to standard output. Timings remain on standard error, so exported files contain only the key material.

```sh
lightjunction keys
lightjunction keys age > lightjunction-age.txt
lightjunction keys gpg > lightjunction-openpgp.asc
lightjunction keys ssh > lightjunction-ssh.pub
lightjunction keys --json
```

The keys are fixed snapshots included in each release. They include the repository's [age recipient](https://github.com/LIghtJUNction/lightjunction/blob/main/public/age-recipients.txt), [OpenPGP key](https://github.com/LIghtJUNction/lightjunction/blob/main/pubkey.asc), and the owner's [GhostKey SSH public key](keys/ssh-public-keys.txt). See [snapshot provenance and fingerprints](keys/README.md) for the exact embedded versions. The OpenPGP primary fingerprint is `EB21B83AB1E982DF66F08387A67178405F7736FD`.

`keys --json` writes a `sections` array. SSH key export leaves `authorized_keys` and SSH access settings unchanged.

## Encrypt a message

Starting with version 0.5.3, use `e` to encrypt one text argument with the
bundled age recipient. It writes armored ciphertext to standard output by default
and accepts `-o FILE` to write it to a new file.

```sh
lightjunction e "Hello, LIghtJUNction."
lightjunction e "Hello, LIghtJUNction." -o hello.age
```

Use `lightjunction e -- "-example"` for text that starts with a dash. The shell
can record the argument in its history, and the argument can be visible in the
system process list. For sensitive text, pipe it to `lightjunction encrypt age --armor`.

Encryption delegates to `age` or `gpg` found on `PATH`. Install the tools for your chosen format using their official documentation:

| Format | Required tools |
| --- | --- |
| age | [age 1.4+](https://github.com/FiloSottile/age#installation) for the bundled ML-KEM-768 + P-256 recipient. |
| OpenPGP | [GnuPG 2.2+](https://www.gnupg.org/documentation/), providing `gpg` with `--recipient-file` support. |

You can encrypt to the age public recipient without a YubiKey. Decryption requires the recipient's corresponding private key and hardware. The CLI provides encryption and public-key export; it does not decrypt or sign messages.

```sh
lightjunction encrypt age --input message.txt --output message.txt.age
lightjunction encrypt gpg --input message.txt --output message.txt.gpg
printf 'Hello, LIghtJUNction.\n' | lightjunction encrypt age --armor --output hello.age
lightjunction encrypt gpg --input message.txt --armor
```

| Encryption option | Behavior |
| --- | --- |
| `--input FILE` | Read the file. Omit it or use `--input -` to read standard input. |
| `--output FILE`, `-o FILE` | Create a new ciphertext file. Omit it or use `--output -` to write to standard output. |
| `--armor` | Produce text-encoded ciphertext suitable for terminal output. |

The long-form `encrypt` command reads plaintext from a file or pipe. Use `--armor` or an output file when standard output is a terminal.

File output is staged and committed only after encryption succeeds, without replacing an existing destination. This atomic no-overwrite commit requires hard-link support on the destination filesystem. There is no overwrite option. The CLI streams plaintext to the encryption tool over standard input. Ciphertext written to standard output can already have been emitted when a later error occurs, so downstream consumers must check the command's exit status. In Bash pipelines, enable `set -o pipefail`.

GPG runs with an isolated temporary home and the bundled key through `--recipient-file`. It skips user configuration, disables automatic key retrieval and agent startup, and leaves the default keyring untouched. Timing and diagnostics stay on standard error for both formats.

## Output options

| Option | Behavior |
| --- | --- |
| `--lang en` / `--lang zh` | Choose English or Chinese help and key descriptions |
| `--json` | Print public-key content as JSON; encryption outputs ciphertext |
| `--no-timing` | Hide timing output |
| `--help`, `-h` | Show commands and controls |
| `--version`, `-V` | Show the installed version |

Output defaults to English. Use `--lang zh` for Chinese help and key descriptions. Output contains no terminal color or cursor-control sequences.

Help, keys, JSON, and ciphertext go to standard output. Timings go to standard error, so exported files and pipelines receive only the requested content. Argument parsing failures still emit a diagnostic timing line, even when `--no-timing` is present.

## Timing

Each command reports its elapsed work time by default. The timer starts inside the running program and excludes operating-system process startup and the timing line's own output. Output I/O and machine load can affect the measurement.

Encryption timings include the external tool and input/output processing.

## Develop

`asmr.toml` defines the package and invokes the ASMX build. The ASMX assembly in `asm/` implements parsing, output, encryption orchestration, and the operating-system adapters. ASMX compiles the project for each target. The resulting program calls the target system libraries for terminal, file, and process operations.

Build all release targets using their corresponding SDK and linker. On an ASMR host, pass the full Clang triple as a positional argument to the build hook:

```sh
asmr build x86_64-unknown-linux-musl --sysroot /path/to/musl-sdk
asmr build aarch64-apple-darwin --sysroot /path/to/MacOSX.sdk
```

On a host without ASMR, use the same build entry point through Python:

```sh
uv run --no-project python scripts/build_asmx.py aarch64-pc-windows-msvc
```

Set `CLANG` to select the target compiler. Explicit targets write to `build/<triple>/lightjunction` or `build/<triple>/lightjunction.exe`. On Windows, use a Clang installation with access to the matching Visual Studio libraries and Windows SDK. The Linux release builds require LLD and a sysroot with the target musl headers under `include/` and the static library and startup objects under `lib/`.

From `cli/`, run the compatibility suite with Rust 1.99.1 or later. Rust compiles the retained black-box tests only.

```sh
asmr test
uv run --no-project python -m unittest discover -s scripts -p 'test_*.py' -v
uv run --no-project python scripts/check_crypto.py --binary build/lightjunction
```

## Release

The [CLI release workflow](https://github.com/LIghtJUNction/lightjunction/blob/main/.github/workflows/cli-release.yml) builds and checks Linux, macOS, and Windows archives on x86-64 and ARM64. A version change in `cli/asmr.toml` on `main` starts the workflow. It can also be run manually with a version bump or an exact newer version.

The `cli-vVERSION` GitHub release includes the six platform archives, a Linux x86-64 ASMR package, both installers, and `SHA256SUMS`.

## Registry packages

The Cargo, npm, PyPI, and NuGet packages use the same verified assembly binaries
as the GitHub release. Prepare them from an existing release:

```sh
gh release download cli-v0.5.2 --pattern 'lightjunction-v*' --pattern SHA256SUMS --dir build/registry-assets
uv run --no-project python scripts/package_distributions.py --version 0.5.2 --assets build/registry-assets --output build/registry-packages
```

Cargo and npm build or pack from their respective generated directories. PyPI
uses the prebuilt wheels under `pypi/`. Run `dotnet pack` from `nuget/` with
the matching `PackageVersion` to produce the .NET tool package.

## License

Original code is licensed under [Agent Upstream License 1.0-draft.1](LICENSE), the repository's custom license. Dependencies retain their own licenses. See the repository's [license scope](https://github.com/LIghtJUNction/lightjunction/blob/main/LICENSING.md) for details.
