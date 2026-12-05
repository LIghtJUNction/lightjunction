use std::env;
use std::fs;
use std::io::{self, Write};
use std::path::Path;
use std::process::ExitCode;

fn main() -> ExitCode {
    let arguments: Vec<_> = env::args_os().skip(1).collect();
    if !arguments.iter().any(|argument| argument == "--encrypt") {
        return ExitCode::from(2);
    }
    if let Some(index) = arguments
        .iter()
        .position(|argument| argument == "--recipient-file")
    {
        let Some(recipient) = arguments.get(index + 1).map(Path::new) else {
            return ExitCode::from(2);
        };
        if !fs::read(recipient)
            .is_ok_and(|key| key.starts_with(b"-----BEGIN PGP PUBLIC KEY BLOCK-----"))
            || env::var_os("GNUPGHOME").as_deref().map(Path::new) != recipient.parent()
        {
            return ExitCode::from(2);
        }
    }
    let mut output = io::stdout().lock();
    if output.write_all(b"fixture:").is_err()
        || io::copy(&mut io::stdin().lock(), &mut output).is_err()
    {
        return ExitCode::from(3);
    }
    if env::var_os("LIGHTJUNCTION_TEST_FAIL").is_some() {
        return ExitCode::from(23);
    }
    ExitCode::SUCCESS
}
