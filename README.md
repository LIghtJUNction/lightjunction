```sh
# Download the latest binaries from https://github.com/LIghtJUNction/lightjunction/releases/latest

# Install using one package manager
uv tool install lightjunction
cargo install lightjunction --locked
npm install -g lightjunction
dotnet tool install --global lightjunction
asmr install lightjunction
paru -S lightjunction

# Verify the installation
lightjunction --version
lightjunction --help

# Print the email address or open a draft with a message
lightjunction email
lightjunction email "Hello"

# Export public keys
lightjunction keys ssh > lightjunction.pub
lightjunction keys --json

# Encrypt text with age or encrypt a file
lightjunction e "Hello"
lightjunction encrypt age --input message.txt --output message.txt.age
lightjunction encrypt gpg --input message.txt --output message.txt.gpg

# Run two commands in order
lightjunction keys ssh --then email

# Encrypt text and use the ciphertext as the email body
lightjunction e "Hello" --pipe email
```


[Personal website](https://lightjunction.github.io/lightjunction/) · [age recipient](public/age-recipients.txt) · [OpenPGP public key](pubkey.asc)
