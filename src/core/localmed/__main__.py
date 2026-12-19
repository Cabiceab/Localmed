from __future__ import annotations

import argparse
import os
import threading

import uvicorn

from localmed.paths import data_dir, repo_root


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
        while True:
            handle = kernel32.OpenProcess(query, False, parent)
            if not handle:
                os._exit(0)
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
    data_dir()
    _exit_when_parent_dies()
    uvicorn.run("localmed.api:app", host=args.host, port=args.port, reload=False, log_level="info")


if __name__ == "__main__":
    main()
