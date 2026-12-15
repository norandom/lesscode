//! Linux x64 process boundary. Run the exact sealed bytes even if a pathname
//! is swapped between a verification and exec.
use super::{remaining, Failure, Record};
use std::fs::{self, File};
use std::io::{Read, Write};
use std::os::fd::{AsRawFd, FromRawFd};
use std::os::unix::fs::MetadataExt;
use std::os::unix::process::CommandExt;
use std::path::PathBuf;
use std::process::{Child, Command, Output, Stdio};
use std::sync::mpsc;
use std::time::{Duration, Instant};

unsafe extern "C" {
    fn memfd_create(name: *const std::ffi::c_char, flags: u32) -> i32;
    fn fcntl(fd: i32, cmd: i32, ...) -> i32;
    fn kill(pid: i32, signal: i32) -> i32;
}

fn seal(bytes: &[u8]) -> Result<File, Failure> {
    const CLOEXEC_ALLOW_SEALING: u32 = 0x0001 | 0x0002;
    const F_ADD_SEALS: i32 = 1033;
    const SEAL_SHRINK_GROW_WRITE: i32 = 1 | 2 | 4 | 8;
    // SAFETY: Linux takes a NUL-terminated name, returning a fresh owned fd.
    let fd = unsafe { memfd_create(c"trial-observer".as_ptr(), CLOEXEC_ALLOW_SEALING) };
    if fd < 0 {
        return Err(std::io::Error::last_os_error().into());
    }
    // SAFETY: We take ownership once, after checking the returned descriptor.
    let mut image = unsafe { File::from_raw_fd(fd) };
    image.write_all(bytes)?;
    // SAFETY: F_ADD_SEALS takes an integer mask on this live memfd.
    if unsafe { fcntl(fd, F_ADD_SEALS, SEAL_SHRINK_GROW_WRITE) } < 0 {
        return Err(std::io::Error::last_os_error().into());
    }
    Ok(image)
}

#[derive(Debug)]
pub(super) struct Image {
    file: File,
    path: PathBuf,
    built: fs::Metadata,
}

impl Image {
    pub(super) fn new(path: PathBuf, bytes: &[u8]) -> Result<Self, Failure> {
        let built = path.symlink_metadata()?;
        Ok(Self {
            file: seal(bytes)?,
            path,
            built,
        })
    }

    fn check_path(&self) -> Result<(), Failure> {
        let key = |m: &fs::Metadata| (m.dev(), m.ino(), m.len(), m.ctime(), m.ctime_nsec());
        let present = self.path.symlink_metadata();
        if present.is_ok_and(|m| m.is_file() && key(&m) == key(&self.built)) {
            return Ok(());
        }
        Err(Failure::Substitution("built executable replaced".into()))
    }

    pub(super) fn read_back(&self) -> Result<Vec<u8>, Failure> {
        self.check_path()?;
        fs::read(&self.path).map_err(|e| Failure::Substitution(e.to_string()))
    }

    pub(super) fn observe(
        &self,
        index: usize,
        input: &[u32],
        deadline: Instant,
    ) -> Result<Record, Failure> {
        self.check_path()?;
        if !matches!(input.len(), 2 | 5) {
            return Err(Failure::Input(format!("invalid input {index}")));
        }
        let mut line = serde_json::to_vec(input).map_err(|e| Failure::Input(e.to_string()))?;
        line.push(b'\n');
        let mut command = Command::new(format!("/proc/self/fd/{}", self.file.as_raw_fd()));
        command.env_clear().current_dir(self.path.parent().unwrap());
        let output = run(command, &line, deadline)?;
        self.check_path()?;
        decode(index, output)
    }
}

fn decode(index: usize, output: Output) -> Result<Record, Failure> {
    if !output.status.success() {
        return Err(Failure::Replay { index, output });
    }
    Record::decode(&output.stdout, &output.stderr).map_err(|reason| Failure::Malformed {
        index,
        reason,
        output,
    })
}

fn read_stream(
    stream: impl Read + Send + 'static,
) -> Result<mpsc::Receiver<Result<Vec<u8>, Failure>>, Failure> {
    let (tx, rx) = mpsc::channel();
    std::thread::Builder::new().spawn(move || {
        const LIMIT: u64 = 1 << 20;
        let mut data = Vec::new();
        let result = stream.take(LIMIT + 1).read_to_end(&mut data);
        let _ = tx.send(match result {
            Err(e) => Err(e.into()),
            Ok(n) if n as u64 > LIMIT => {
                Err(Failure::Process("observer stream exceeded 1 MiB".into()))
            }
            _ => Ok(data),
        });
    })?;
    Ok(rx)
}

fn collect(child: &mut Child, input: &[u8], deadline: Instant) -> Result<Output, Failure> {
    // At most five decimal u32 values. One line always fits an empty pipe.
    child.stdin.take().unwrap().write_all(input)?;
    let stdout = read_stream(child.stdout.take().unwrap())?;
    let stderr = read_stream(child.stderr.take().unwrap())?;
    let finish = |rx: mpsc::Receiver<Result<Vec<u8>, Failure>>| {
        rx.recv_timeout(remaining(deadline)?).map_err(|e| match e {
            mpsc::RecvTimeoutError::Disconnected => {
                Failure::Process("stream reader stopped".into())
            }
            mpsc::RecvTimeoutError::Timeout => Failure::Timeout,
        })?
    };
    let stdout = finish(stdout)?;
    let stderr = finish(stderr)?;
    loop {
        let left = remaining(deadline)?;
        if let Some(status) = child.try_wait()? {
            return Ok(Output {
                status,
                stdout,
                stderr,
            });
        }
        std::thread::sleep(left.min(Duration::from_millis(1)));
    }
}

pub(super) fn run(
    mut command: Command,
    input: &[u8],
    deadline: Instant,
) -> Result<Output, Failure> {
    remaining(deadline)?;
    let mut child = command
        .process_group(0)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|e| Failure::Process(format!("{:?}: {e}", command.get_program())))?;
    let result = collect(&mut child, input, deadline);
    if result.is_err() {
        // SAFETY: This child leads its own group and has not been reaped.
        // SIGKILL covers compiler children and holders of inherited pipes.
        unsafe { kill(-(child.id() as i32), 9) };
        let _ = child.wait();
    }
    result
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn invalid_record_and_crash_keep_the_failed_input_and_raw_bytes() {
        use std::os::unix::process::ExitStatusExt;
        let output = |code| Output {
            status: std::process::ExitStatus::from_raw(code),
            stdout: b"bad record".to_vec(),
            stderr: vec![0xff],
        };
        assert!(matches!(
            decode(8, output(0)),
            Err(Failure::Malformed { index: 8, output, .. }) if output.stderr == [0xff]
        ));
        assert!(matches!(
            decode(9, output(9)),
            Err(Failure::Replay { index: 9, output }) if output.stderr == [0xff]
        ));
    }

    #[test]
    fn deadline_covers_readers_even_if_the_parent_exits() {
        let mut cmd = Command::new("/bin/sh");
        cmd.args(["-c", "sleep 30 &"]);
        let start = Instant::now();
        let result = run(cmd, b"", start + Duration::from_millis(100));
        assert!(matches!(result, Err(Failure::Timeout)));
        assert!(start.elapsed() < Duration::from_secs(5));
    }
}
