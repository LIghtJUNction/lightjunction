use std::env;
use std::fs::{self, DirBuilder, OpenOptions};
use std::io::{self, Write};
use std::path::PathBuf;
use std::process::{self, Command};
use std::time::{SystemTime, UNIX_EPOCH};

#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
const BINARY: &[u8] = include_bytes!("../binaries/linux-x64/lightjunction");
#[cfg(all(target_os = "linux", target_arch = "aarch64"))]
const BINARY: &[u8] = include_bytes!("../binaries/linux-arm64/lightjunction");
#[cfg(all(target_os = "macos", target_arch = "x86_64"))]
const BINARY: &[u8] = include_bytes!("../binaries/osx-x64/lightjunction");
#[cfg(all(target_os = "macos", target_arch = "aarch64"))]
const BINARY: &[u8] = include_bytes!("../binaries/osx-arm64/lightjunction");
#[cfg(all(target_os = "windows", target_arch = "x86_64"))]
const BINARY: &[u8] = include_bytes!("../binaries/win-x64/lightjunction.exe");
#[cfg(all(target_os = "windows", target_arch = "aarch64"))]
const BINARY: &[u8] = include_bytes!("../binaries/win-arm64/lightjunction.exe");

struct PrivateDirectory(PathBuf);

impl PrivateDirectory {
    fn create() -> io::Result<Self> {
        let parent = env::temp_dir();
        let stamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
            .as_nanos();
        let mut builder = DirBuilder::new();
        #[cfg(unix)]
        {
            use std::os::unix::fs::DirBuilderExt;
            builder.mode(0o700);
        }
        for sequence in 0..64 {
            let path = parent.join(format!(
                "lightjunction-{}-{stamp:x}-{sequence}",
                process::id()
            ));
            match builder.create(&path) {
                Ok(()) => return Ok(Self(path)),
                Err(error) if error.kind() == io::ErrorKind::AlreadyExists => continue,
                Err(error) => return Err(error),
            }
        }
        Err(io::Error::new(
            io::ErrorKind::AlreadyExists,
            "Could not create a private directory",
        ))
    }
}

impl Drop for PrivateDirectory {
    fn drop(&mut self) {
        let _ = fs::remove_file(
            self.0
                .join(format!("lightjunction{}", env::consts::EXE_SUFFIX)),
        );
        let _ = fs::remove_dir(&self.0);
    }
}

fn run() -> io::Result<i32> {
    let directory = PrivateDirectory::create()?;
    let executable = directory
        .0
        .join(format!("lightjunction{}", env::consts::EXE_SUFFIX));
    let mut options = OpenOptions::new();
    options.write(true).create_new(true);
    #[cfg(unix)]
    {
        use std::os::unix::fs::OpenOptionsExt;
        options.mode(0o700);
    }
    options.open(&executable)?.write_all(BINARY)?;
    let status = Command::new(executable)
        .args(env::args_os().skip(1))
        .status()?;
    Ok(status.code().unwrap_or(1))
}

fn main() {
    let status = match run() {
        Ok(status) => status,
        Err(error) => {
            eprintln!("error: Could not run lightjunction: {error}");
            1
        }
    };
    process::exit(status);
}
