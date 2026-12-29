[![Open to Work](https://img.shields.io/badge/Open_to_Work-2027_Campus_%7C_Full--time_%26_Internship-087f70?style=flat-square&labelColor=24292f)](https://github.com/LIghtJUNction)

### Open to Work · Class of 2027

Seeking **2027 Campus / Full-time or Internship** roles in **AI Agent / Agent Engineering**, **FDE (Forward Deployed Engineer)**, and **AI / LLM Application Development**.

- Core member of [**AstrBot**](https://github.com/AstrBotDevs/AstrBot) (AI Agent framework — Python async, Tool Calling, RAG, MCP)
- Creator & maintainer of [**SSMCP**](https://github.com/LIghtJUNction/ssmcp) (Rust/Linux cross-device MCP gateway & permission control)
- Contact: run `lightjunction email` or visit [Personal website](https://lightjunction.github.io/lightjunction/)

```sh
# Download the latest binaries from https://github.com/LIghtJUNction/lightjunction/releases/latest

# Install using one package manager
uv tool install lightjunction
cargo install lightjunction --locked
npm install -g lightjunction
dotnet tool install --global lightjunction
asmr install lightjunction
# Arch Linux (AUR): https://aur.archlinux.org/packages/lightjunction-bin
paru -S lightjunction-bin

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

<!-- readmeter:views -->
![README](https://github.com/LIghtJUNction/gh-readmeter/releases/download/portfolio-readmeters/repo-866676324.gif)![README views (estimated)](https://img.shields.io/github/downloads/LIghtJUNction/gh-readmeter/portfolio-readmeters/repo-866676324.gif.svg?label=README+views+%28estimate%29&style=flat-square&labelColor=24292f&color=087f70&displayAssetName=false)
<!-- /readmeter:views -->
