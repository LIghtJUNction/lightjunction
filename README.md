<!--
<p align="center">
  <a href="https://lightjunction.github.io/lightjunction/"><img src="public/readme-hero.svg" alt="LIghtJUNction — simplicity, beauty, openness, freedom, encryption" width="100%"></a>
</p>

## LIghtJUNction

**Simplicity · Beauty · Openness · Freedom · Encryption.**

- AI很垃圾，我废了很大功夫才从一堆垃圾里凑出能用的玩意。

- AI很强，所以我用AI做了这些东西。

- 我很垃圾，所以我用AI做这些东西。

- 我很强，对，我很强。

I build open-source tools that are easy to inspect, run, and own. This repository is also the source for my [interactive profile](https://lightjunction.github.io/lightjunction/); the accounts and assets remain mine.

## Command-line utility

`lightjunction` exports bundled SSH, age, and OpenPGP public keys offline and encrypts files with locally installed `age` or `gpg`.

Linux and macOS:

```sh
installer=$(mktemp) &&
curl -fsSL https://github.com/LIghtJUNction/lightjunction/releases/latest/download/install.sh -o "$installer" &&
sh "$installer" &&
export PATH="$HOME/.local/bin:$PATH"
```

Windows PowerShell:

```powershell
$installer = Join-Path $env:TEMP ("lightjunction-install-{0}.ps1" -f [guid]::NewGuid())
Invoke-WebRequest 'https://github.com/LIghtJUNction/lightjunction/releases/latest/download/install.ps1' -OutFile $installer -UseBasicParsing -ErrorAction Stop
& $installer
$env:Path = "$env:LOCALAPPDATA\Programs\lightjunction\bin;$env:Path"
```

The installers verify the binary checksum and use a directory owned by your user. No Rust or administrator privileges are needed. The `PATH` line applies to the current shell. Run `lightjunction` without arguments to print help and exit.

```sh
lightjunction keys ssh
lightjunction keys age
lightjunction keys gpg
lightjunction keys --json
```

Command timings go to standard error by default, so redirected public-key files contain only the key material.

With Rust 1.99.1+, you can also use `cargo install lightjunction --locked`. If unsigned scripts are blocked, use a [manual download](cli/README.md#manual-download). See the [CLI guide](cli/README.md) for commands, version selection, encryption dependencies, and development.

## Shell library

Reusable scripts live in `lib/`, with [`preload.sh`](lib/preload.sh) as the cloud loader. In Bash or zsh, load logging directly and
use short cloud imports:

```bash
export LIGHTJUNCTION_SHELL_BASE_URL=https://raw.githubusercontent.com/LIghtJUNction/lightjunction/main
. <(curl -fsSL "$LIGHTJUNCTION_SHELL_BASE_URL/lib/log.sh")
ok "Ready"
import str
funcs          # Loaded functions grouped by library
funcs log      # Only logging functions
```

See the [shell guide](SHELL.md) for the preloader, local Bash imports, supported
shells, error handling, and pinned revisions. The preloader also provides
`bootstrap` to open a [categorized software menu](docs/bootstrap.md) on Linux,
Termux, or macOS; use `bootstrap --dry-run` to preview without installing.

## Project Z

A collection of small, composable Rust libraries for protocols, terminals, systems, and AI tooling. Each component has an explicit scope, with attention to runtime cost, memory use, and dependency size.


## Agent evaluation

**[Weight Initialization Benchmark](https://github.com/WeightLang/benchmark)** is an early-stage Harbor + WeightLang benchmark for AI agents that design architecture-aware weight initialization algorithms. Its v0.1 protocol compares candidate weights with random-initialization controls across 24 paired CPU trials spanning MLP, CNN, residual, and Transformer models. I [submitted it to Benchmark Radar](https://github.com/ktwu01/benchmark-radar/issues/1215), where [PR #1269](https://github.com/ktwu01/benchmark-radar/pull/1269) added it to the reader-request discovery list; real-agent results are pending.

**Binance Benchmark** *(in development)* is an experimental benchmark for AI agents analyzing Binance market data. It uses Harbor task packages for execution environments and verification, with SSMCP connecting evaluation clients. The first `market-analysis` task is scaffolded; task-specific tests are still being developed.

## Organizations

Organizations I participate in:

- [TokenNotIncluded](https://github.com/TokenNotIncluded)
- [WeightLang](https://github.com/WeightLang)
- [AstrBotDevs](https://github.com/AstrBotDevs)
- [MemDeco-WG](https://github.com/MemDeco-WG)
- [recipkg](https://github.com/recipkg)

[All repositories](https://github.com/LIghtJUNction?tab=repositories) · [Contributing](CONTRIBUTING.md)

## Contact

[age recipient](public/age-recipients.txt) · [OpenPGP public key](pubkey.asc) · [SSH public keys](https://github.com/LIghtJUNction.keys)

```text
age1yubikey1qgaqxkh32x84vm957584pc0980z3x2agpljavmsh3jwz5q02tlth5suju8n
```

Encrypt a message with the CLI's bundled public keys. For age, install [age](https://github.com/FiloSottile/age) and [age-plugin-yubikey](https://github.com/str4d/age-plugin-yubikey); for OpenPGP, install [GnuPG](https://www.gnupg.org/documentation/).

```sh
lightjunction encrypt age --input message.txt --output message.txt.age
lightjunction encrypt gpg --input message.txt --output message.txt.gpg
```

Encrypting to my age public key does not require a YubiKey; the matching private key and hardware are needed for decryption. The OpenPGP primary fingerprint is `EB21B83AB1E982DF66F08387A67178405F7736FD`. See the [CLI guide](cli/README.md#encrypt-a-message) for file, pipe, and armored output options.

Send the encrypted file to **lightjunction.me@gmail.com**. Never send private keys, passwords, or recovery codes.

## Elsewhere

[Website](https://lightjunction.github.io/lightjunction/) · [Notes](https://msg.lmm.best/@lightjunction) · [Support open-source work](https://donate.lmm.best/?project=lightjunction)

[Challenge I — claimed](https://msg.lmm.best/main/184) · [Challenge II — Asymmetric Signal](https://msg.lmm.best/main/185)

## License

Original material uses [AUL 1.0-draft.1](LICENSE), a custom draft not approved by OSI. Earlier MIT grants and third-party terms remain valid; see [LICENSING.md](LICENSING.md).
-->
<img alt="LIghtJUNction — four assertions, README, source, and file size." src="https://media.githubusercontent.com/media/LIghtJUNction/lightjunction/main/profile/profile.gif" width="100%">

[Open-source project index](https://lightjunction.github.io/index/) · [Project Z documentation](https://lightjunction.github.io/project-z-site/)
