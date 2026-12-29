from __future__ import annotations

import argparse
import os
import threading

import uvicorn

from localmed.paths import data_dir, repo_root


def _boot_log(message: str) -> None:
    """Deja rastro aunque uvicorn todavía no haya abierto el puerto."""
    try:
        from localmed.paths import data_dir

        log_dir = data_dir() / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        with (log_dir / "core-boot.log").open("a", encoding="utf-8") as handle:
            handle.write(message.rstrip() + "\n")
    except Exception:
        pass


def _exit_when_parent_dies() -> None:
    """En Windows, si la app de escritorio muere, el núcleo no debe quedar huérfano."""
    if os.name != "nt":
        return
    parent = int(os.environ.get("LOCALMED_PARENT_PID") or os.getppid())
    if parent <= 0:
        return

    def watch() -> None:
        import ctypes
        import time

        kernel32 = ctypes.windll.kernel32
        query = 0x1000  # PROCESS_QUERY_LIMITED_INFORMATION
        still_active = 259
        missed = 0
        while True:
            handle = kernel32.OpenProcess(query, False, parent)
            if not handle:
                # Un antivirus o un arranque elevado puede denegar OpenProcess
                # un momento. No matar el núcleo al primer fallo.
                missed += 1
                if missed >= 25:
                    _boot_log(f"No se pudo observar el proceso padre {parent}; el núcleo sigue activo.")
                    return
                time.sleep(0.4)
                continue
            missed = 0
            code = ctypes.c_ulong()
            kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
            kernel32.CloseHandle(handle)
            if code.value != still_active:
                os._exit(0)
            time.sleep(0.4)

    threading.Thread(target=watch, daemon=True).start()


def main() -> None:
    parser = argparse.ArgumentParser(description="Núcleo local de Localmed")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.environ.get("LOCALMED_PORT", "8765")))
    parser.add_argument("--mock-llm", action="store_true")
    parser.add_argument("--root", default=None)
    args = parser.parse_args()
    if args.root:
        os.environ["LOCALMED_ROOT"] = args.root
    if args.mock_llm:
        os.environ["LOCALMED_MOCK_LLM"] = "1"
    os.environ.setdefault("LOCALMED_ROOT", str(repo_root()))
    data = data_dir()
    _boot_log(f"Arranque del núcleo puerto={args.port} root={os.environ.get('LOCALMED_ROOT')} data={data}")
    _exit_when_parent_dies()
    uvicorn.run("localmed.api:app", host=args.host, port=args.port, reload=False, log_level="info")


if __name__ == "__main__":
    main()
