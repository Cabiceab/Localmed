use std::sync::Mutex;
use tauri::Manager;
use tauri_plugin_shell::process::CommandChild;
use tauri_plugin_shell::ShellExt;

struct Sidecars(Mutex<Vec<CommandChild>>);

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .manage(Sidecars(Mutex::new(Vec::new())))
        .setup(|app| {
            let resource_dir = app.path().resource_dir().ok();
            if let Some(dir) = resource_dir {
                std::env::set_var("LOCALMED_ROOT", dir);
            }
            // El sidecar empaquetado se llama localmed-core; en desarrollo se puede lanzar el núcleo aparte.
            if let Ok(sidecar) = app.shell().sidecar("localmed-core") {
                if let Ok((_rx, child)) = sidecar.args(["--port", "8765"]).spawn() {
                    app.state::<Sidecars>().0.lock().unwrap().push(child);
                }
            }
            Ok(())
        })
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::Destroyed = event {
                if let Some(state) = window.try_state::<Sidecars>() {
                    if let Ok(mut children) = state.0.lock() {
                        for child in children.drain(..) {
                            let _ = child.kill();
                        }
                    }
                }
            }
        })
        .run(tauri::generate_context!())
        .expect("error al iniciar Localmed");
}
