```sh
uv tool install lightjunction
cargo install lightjunction --locked
npm install -g lightjunction
dotnet tool install --global lightjunction
asmr install lightjunction
paru -S lightjunction

lightjunction --version
```


```sh
lightjunction --help
lightjunction keys ssh > lightjunction.pub
lightjunction keys --json
lightjunction encrypt age --input message.txt --output message.txt.age
lightjunction encrypt gpg --input message.txt --output message.txt.gpg
```

The current source supports `lightjunction e "Hello"` for direct text encryption.
It uses the bundled age recipient and prints armored ciphertext. [Build from source](cli/README.md#build-from-source)

