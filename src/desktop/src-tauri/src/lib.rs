use std::fs::{self, OpenOptions};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use tauri::Manager;

/// Puerto local del núcleo FastAPI (la interfaz lo usa en api.ts).
const CORE_PORT: &str = "8765";

struct CoreProcess(Mutex<Option<Child>>);

#[cfg(windows)]
static CORE_JOB: std::sync::atomic::AtomicIsize = std::sync::atomic::AtomicIsize::new(0);

#[cfg(windows)]
fn bind_kill_on_close(child: &Child) {
    use std::os::windows::io::AsRawHandle;
    #[repr(C)]
    struct BasicLimit {
        per_process_user_time_limit: i64,
        per_job_user_time_limit: i64,
        limit_flags: u32,
        minimum_working_set_size: usize,
        maximum_working_set_size: usize,
        active_process_limit: u32,
        affinity: usize,
        priority_class: u32,
        scheduling_class: u32,
    }
    #[repr(C)]
    struct IoCounters {
        read_operation_count: u64,
        write_operation_count: u64,
        other_operation_count: u64,
        read_transfer_count: u64,
        write_transfer_count: u64,
        other_transfer_count: u64,
    }
    #[repr(C)]
    struct ExtendedLimit {
        basic: BasicLimit,
        io: IoCounters,
        process_memory_limit: usize,
        job_memory_limit: usize,
        peak_process_memory_used: usize,
        peak_job_memory_used: usize,
    }
    #[link(name = "kernel32")]
    extern "system" {
        fn CreateJobObjectW(attrs: *mut core::ffi::c_void, name: *const u16) -> isize;
        fn SetInformationJobObject(job: isize, class: i32, info: *const core::ffi::c_void, len: u32) -> i32;
        fn AssignProcessToJobObject(job: isize, process: isize) -> i32;
    }
    const JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE: u32 = 0x0000_2000;
    const JOB_OBJECT_EXTENDED_LIMIT_INFORMATION: i32 = 9;
    unsafe {
        let job = CreateJobObjectW(std::ptr::null_mut(), std::ptr::null());
        if job == 0 {
            return;
        }
        let mut info: ExtendedLimit = std::mem::zeroed();
        info.basic.limit_flags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
        if SetInformationJobObject(
            job,
            JOB_OBJECT_EXTENDED_LIMIT_INFORMATION,
            &info as *const _ as *const core::ffi::c_void,
            std::mem::size_of::<ExtendedLimit>() as u32,
        ) == 0
        {
            return;
        }
        if AssignProcessToJobObject(job, child.as_raw_handle() as isize) != 0 {
            CORE_JOB.store(job, std::sync::atomic::Ordering::SeqCst);
        }
    }
}

fn exe_name(base: &str) -> String {
    if cfg!(windows) {
        format!("{base}.exe")
    } else {
        base.to_string()
    }
}

/// Busca el ejecutable del núcleo empaquetado (PyInstaller onedir) dentro de los recursos.
fn find_core(resource_dir: &Path) -> Option<PathBuf> {
    let name = exe_name("localmed-core");
    let candidates = [
        resource_dir.join("localmed-core").join(&name),
        resource_dir.join("resources").join("localmed-core").join(&name),
        // Compatibilidad: sidecar de un solo archivo junto al ejecutable principal.
        resource_dir.join(&name),
    ];
    candidates.into_iter().find(|p| p.is_file())
}

/// Busca la carpeta de llama.cpp (llama-server + sus bibliotecas) dentro de los recursos.
fn find_llama_dir(resource_dir: &Path) -> Option<PathBuf> {
    let name = exe_name("llama-server");
    let base = resource_dir.join("llama");
    if base.join(&name).is_file() {
        return Some(base);
    }
    // Los tar.gz oficiales de Linux/macOS extraen en una subcarpeta llama-<build>/.
    if let Ok(entries) = fs::read_dir(&base) {
        for entry in entries.flatten() {
            let p = entry.path();
            if p.is_dir() && p.join(&name).is_file() {
                return Some(p);
            }
        }
    }
    None
}

fn start_core(app: &tauri::App) -> Option<Child> {
    let resource_dir = app.path().resource_dir().ok()?;
    let core = match find_core(&resource_dir) {
        Some(p) => p,
        None => {
            eprintln!("Localmed: no se encontró el núcleo en {}", resource_dir.display());
            return None;
        }
    };

    // Datos escribibles del usuario (la carpeta de instalación puede ser de solo lectura).
    let data_dir = app
        .path()
        .app_local_data_dir()
        .unwrap_or_else(|_| resource_dir.join("data"));
    let _ = fs::create_dir_all(&data_dir);

    let mut cmd = Command::new(&core);
    cmd.args(["--port", CORE_PORT])
        .env("LOCALMED_ROOT", &resource_dir)
        .env("LOCALMED_DATA", &data_dir)
        .env("LOCALMED_PARENT_PID", std::process::id().to_string())
        .stdin(Stdio::null());

    if let Some(llama_dir) = find_llama_dir(&resource_dir) {
        cmd.env("LOCALMED_LLAMA_SERVER", llama_dir.join(exe_name("llama-server")));
        // Las bibliotecas compartidas de llama.cpp viven junto al ejecutable.
        #[cfg(target_os = "linux")]
        {
            let mut paths = vec![llama_dir.clone()];
            if let Some(existing) = std::env::var_os("LD_LIBRARY_PATH") {
                paths.extend(std::env::split_paths(&existing));
            }
            if let Ok(joined) = std::env::join_paths(paths) {
                cmd.env("LD_LIBRARY_PATH", joined);
            }
        }
    }

    let log_dir = data_dir.join("logs");
    if fs::create_dir_all(&log_dir).is_ok() {
        if let Ok(log) = OpenOptions::new()
            .create(true)
            .append(true)
            .open(log_dir.join("core.log"))
        {
            if let Ok(err_log) = log.try_clone() {
                cmd.stdout(Stdio::from(log)).stderr(Stdio::from(err_log));
            }
        }
    }

    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;
        cmd.creation_flags(CREATE_NO_WINDOW);
    }

    // El núcleo y llama-server forman su propio grupo de procesos para poder
    // cerrarlos juntos. En Unix, si la app muere de forma abrupta, el núcleo
    // recibe SIGTERM (PR_SET_PDEATHSIG).
    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        cmd.process_group(0);
    }
    #[cfg(target_os = "linux")]
    {
        use std::os::unix::process::CommandExt;
        let parent = unsafe { libc::getpid() };
        unsafe {
            cmd.pre_exec(move || {
                libc::prctl(libc::PR_SET_PDEATHSIG, libc::SIGTERM);
                // Si la app murió entre el fork y prctl, no quedarse huérfano.
                if libc::getppid() != parent {
                    libc::raise(libc::SIGTERM);
                }
                Ok(())
            });
        }
    }

    match cmd.spawn() {
        Ok(child) => {
            #[cfg(windows)]
            bind_kill_on_close(&child);
            Some(child)
        }
        Err(err) => {
            eprintln!("Localmed: no se pudo iniciar el núcleo: {err}");
            None
        }
    }
}

fn stop_core(child: &mut Child) {
    // Cierre ordenado: SIGTERM al núcleo y a todo su grupo de procesos (incluye
    // llama-server). Con SIGKILL el núcleo no ejecutaría su apagado y llama-server
    // quedaría huérfano.
    #[cfg(unix)]
    {
        let pid = child.id() as i32;
        unsafe {
            libc::kill(-pid, libc::SIGTERM);
            libc::kill(pid, libc::SIGTERM);
        }
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(10);
        while std::time::Instant::now() < deadline {
            let core_done = matches!(child.try_wait(), Ok(Some(_)));
            let group_done = unsafe { libc::kill(-pid, 0) != 0 };
            if core_done && group_done {
                return;
            }
            std::thread::sleep(std::time::Duration::from_millis(100));
        }
        unsafe {
            libc::kill(-pid, libc::SIGKILL);
        }
    }
    // En Windows, terminar también a llama-server, que es hijo del núcleo.
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        let _ = Command::new("taskkill")
            .args(["/PID", &child.id().to_string(), "/T", "/F"])
            .creation_flags(0x0800_0000)
            .status();
    }
    let _ = child.kill();
    let _ = child.wait();
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .manage(CoreProcess(Mutex::new(None)))
        .setup(|app| {
            let child = start_core(app);
            *app.state::<CoreProcess>().0.lock().unwrap() = child;
            Ok(())
        })
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::Destroyed = event {
                if let Some(state) = window.try_state::<CoreProcess>() {
                    if let Ok(mut guard) = state.0.lock() {
                        if let Some(mut child) = guard.take() {
                            stop_core(&mut child);
                        }
                    }
                }
            }
        })
        .build(tauri::generate_context!())
        .expect("error al iniciar Localmed")
        .run(|app, event| {
            if let tauri::RunEvent::Exit = event {
                if let Some(state) = app.try_state::<CoreProcess>() {
                    if let Ok(mut guard) = state.0.lock() {
                        if let Some(mut child) = guard.take() {
                            stop_core(&mut child);
                        }
                    }
                }
            }
        });
}
