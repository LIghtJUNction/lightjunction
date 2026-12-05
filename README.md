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

Use `lightjunction e "Hello"` for direct text encryption in version 0.5.3 and later.
It uses the bundled age recipient and prints armored ciphertext. [CLI guide](cli/README.md#encrypt-a-message)

