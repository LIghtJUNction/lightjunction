# Public key snapshots

The CLI embeds these public key snapshots. Update a snapshot when the owner rotates its key.

| File | Public source |
| --- | --- |
| `age-recipients.txt` | [Repository age recipient](https://github.com/LIghtJUNction/lightjunction/blob/18376fd2c29e604173e395b7408ecde8a319b2f4/public/age-recipients.txt) |
| `pubkey.asc` | [Repository OpenPGP public key](https://github.com/LIghtJUNction/lightjunction/blob/18376fd2c29e604173e395b7408ecde8a319b2f4/pubkey.asc) |
| `ssh-public-keys.txt` | Owner-provided GhostKey public key |

## age

The [bundled recipient](age-recipients.txt) uses ML-KEM-768 + P-256 (`age1tagpq1…`). Encrypt with age 1.4 or newer. Decryption requires [`age-plugin-yubikey` 0.6 or newer](https://github.com/str4d/age-plugin-yubikey) and the corresponding YubiKey.

## OpenPGP / GPG

Primary fingerprint:

```text
EB21B83AB1E982DF66F08387A67178405F7736FD
```

Encryption subkey fingerprint:

```text
2135EC6E1EC54E54B96CF64DE78F1DC59509F8E9
```

The primary key uses Ed25519; the encryption subkey uses Curve25519. Neither has an expiration field in this snapshot. GnuPG 2.4.7 successfully encrypted a fixed test message using this public key in an isolated keyring; the resulting packet targeted encryption subkey `E78F1DC59509F8E9`. This checks encryption, not possession of the private key or a decryption round trip.

## SSH

The GhostKey snapshot contains one `sk-ssh-ed25519@openssh.com` public key. On 2026-12-05, `ssh-keygen` reported this fingerprint:

```text
SHA256:kVR9+zNNrKXHEqjaaDeJ4pWEFf/ZtKgQe+sFhX3n6ug
```

The CLI outputs this key for inspection or copying. It does not install it into `authorized_keys` or change SSH access.

## Snapshot checksums

SHA-256 of the exact source bytes, including line endings:

```text
ef3dda13332dfa92f3d07171fbd87512dce2a4594835c2e9aa1038a9a2e834c5  age-recipients.txt
139eee87cf79d013d32802d971af660017540381000ec2267444933cf209d494  pubkey.asc
b216733efc5a0bc626cd44f26d478a95aa9bc7660424b865171b05805a5f57b6  ssh-public-keys.txt
```
