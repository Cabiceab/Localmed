#!/usr/bin/env python3
"""Monta el DMG, abre Localmed y comprueba API, 5 módulos y vista previa de Radiología."""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
API = "http://127.0.0.1:8765"
NEEDED = [
    "medicina-interna",
    "cirugia-general",
    "radiologia",
    "pediatria",
    "ginecologia_obstetricia",
]


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=True, text=True, capture_output=True, **kwargs)


def request(path: str, token: str | None = None, data: bytes | None = None, headers: dict | None = None, method: str | None = None):
    hdrs = dict(headers or {})
    if token:
        hdrs["X-Localmed-Token"] = token
    req = urllib.request.Request(API + path, data=data, headers=hdrs, method=method)
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read()
        ctype = resp.headers.get("Content-Type", "")
        if "json" in ctype:
            return json.loads(body.decode())
        return body


def wait_health(timeout: int = 180, proc: subprocess.Popen | None = None) -> dict:
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        if proc is not None and proc.poll() is not None:
            raise SystemExit(f"La aplicación terminó antes de abrir {API} (código {proc.returncode})")
        try:
            return request("/api/v1/health")
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1)
    raise SystemExit(f"El núcleo no respondió en {API}: {last}")


def find_dmg() -> Path:
    env = os.environ.get("LOCALMED_DMG")
    if env:
        path = Path(env)
        if path.is_file():
            return path
    matches = sorted(Path("src/desktop/src-tauri/target/release/bundle/dmg").glob("*.dmg"))
    if not matches:
        matches = sorted(Path("dist-macos").glob("*.dmg"))
    if not matches:
        raise SystemExit("No se encontró ningún DMG")
    return matches[0]


def find_app_binary(app: Path) -> Path:
    macos = app / "Contents" / "MacOS"
    preferred = macos / "localmed"
    if preferred.is_file():
        return preferred
    bins = [p for p in macos.iterdir() if p.is_file()]
    if not bins:
        raise SystemExit(f"No hay ejecutable en {macos}")
    return bins[0]


def bundled_core(app: Path) -> Path:
    core = app / "Contents" / "Resources" / "localmed-core" / "localmed-core"
    if not core.is_file():
        listing = []
        resources = app / "Contents" / "Resources"
        if resources.is_dir():
            listing = sorted(str(p.relative_to(app)) for p in resources.rglob("*") if p.is_file())[:40]
        raise SystemExit(f"No está el núcleo empaquetado en {core}. Recursos: {listing}")
    return core


def dump_text(path: Path, title: str) -> None:
    print(f"--- {title}: {path} ---")
    if path.is_file():
        print(path.read_text(encoding="utf-8", errors="replace")[-8000:])
    else:
        print("(no existe)")


def dump_failure(app: Path, work: Path, proc: subprocess.Popen | None, launch_log: Path) -> None:
    print("Smoke macOS falló; diagnóstico:")
    if proc is not None:
        print(f" app pid={proc.pid} exit={proc.poll()}")
    core = app / "Contents" / "Resources" / "localmed-core" / "localmed-core"
    print(f" core exists={core.is_file()} executable={os.access(core, os.X_OK) if core.exists() else False}")
    if core.is_file():
        file_out = subprocess.run(["file", str(core)], check=False, text=True, capture_output=True)
        print(" ", (file_out.stdout or file_out.stderr).strip())
        sign = subprocess.run(["codesign", "-dv", str(core)], check=False, text=True, capture_output=True)
        print(" ", (sign.stderr or sign.stdout).strip())
    ps = subprocess.run(["ps", "aux"], check=False, text=True, capture_output=True)
    for line in (ps.stdout or "").splitlines():
        if "localmed" in line.lower() or "llama-server" in line:
            print(" ", line)
    dump_text(launch_log, "launch.log")
    data_logs = Path.home() / "Library" / "Application Support" / "com.localmed.desktop" / "logs"
    dump_text(data_logs / "core-launch.log", "core-launch.log")
    dump_text(data_logs / "core.log", "core.log")
    dump_text(data_logs / "core-boot.log", "core-boot.log")
    dump_text(work / "bundled-core.log", "bundled-core.log")


def smoke_bundled_core(core: Path, work: Path) -> None:
    log_path = work / "bundled-core.log"
    env = os.environ.copy()
    env["LOCALMED_MOCK_LLM"] = "1"
    env["LOCALMED_DATA"] = str(work / "core-data")
    proc = subprocess.Popen(
        [str(core), "--port", "8798"],
        stdout=log_path.open("w"),
        stderr=subprocess.STDOUT,
        cwd=str(core.parent),
        env=env,
    )
    try:
        deadline = time.time() + 90
        last = None
        while time.time() < deadline:
            if proc.poll() is not None:
                dump_text(log_path, "bundled-core.log")
                raise SystemExit(f"El núcleo dentro del .app terminó con código {proc.returncode}")
            try:
                req = urllib.request.Request("http://127.0.0.1:8798/api/v1/health")
                with urllib.request.urlopen(req, timeout=5) as resp:
                    print("bundled core health:", resp.read().decode())
                    return
            except Exception as exc:  # noqa: BLE001
                last = exc
                time.sleep(1)
        dump_text(log_path, "bundled-core.log")
        raise SystemExit(f"El núcleo dentro del .app no respondió: {last}")
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()


def png_bytes() -> bytes:
    buf = io.BytesIO()
    Image.fromarray(np.linspace(20, 220, 320 * 320, dtype=np.uint8).reshape(320, 320), mode="L").save(buf, format="PNG")
    return buf.getvalue()


def multipart(filename: str, content: bytes, content_type: str) -> tuple[bytes, str]:
    boundary = "----LocalmedSmokeBoundary"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="files"; filename="{filename}"\r\n'
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode() + content + f"\r\n--{boundary}--\r\n".encode()
    return body, f"multipart/form-data; boundary={boundary}"


def main() -> int:
    dmg = find_dmg()
    print(f"DMG: {dmg} size={dmg.stat().st_size}")
    mount = Path(tempfile.mkdtemp(prefix="localmed-dmg-"))
    work = Path(tempfile.mkdtemp(prefix="localmed-app-"))
    proc = None
    try:
        run(["hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", str(mount), str(dmg)])
        apps = list(mount.glob("*.app"))
        if not apps:
            raise SystemExit(f"El DMG no contiene un .app: {list(mount.iterdir())}")
        src_app = apps[0]
        dest_app = work / src_app.name
        shutil.copytree(src_app, dest_app, symlinks=True)
        subprocess.run(["xattr", "-cr", str(dest_app)], check=False)
        binary = find_app_binary(dest_app)
        core = bundled_core(dest_app)
        os.chmod(binary, 0o755)
        os.chmod(core, 0o755)
        print(" binary:", binary)
        print(" core:", core)
        file_out = subprocess.run(["file", str(binary)], check=False, text=True, capture_output=True)
        print(file_out.stdout.strip() or file_out.stderr.strip())
        lipo = subprocess.run(["lipo", "-info", str(binary)], check=False, text=True, capture_output=True)
        print((lipo.stdout or lipo.stderr).strip())
        print(" uname:", os.uname().machine)
        smoke_bundled_core(core, work)

        log_path = work / "launch.log"
        proc = subprocess.Popen(
            [str(binary)],
            stdout=log_path.open("w"),
            stderr=subprocess.STDOUT,
            cwd=str(work),
        )
        try:
            health = wait_health(proc=proc)
        except SystemExit:
            dump_failure(dest_app, work, proc, log_path)
            raise
        print("health:", health)
        resources = dest_app / "Contents" / "Resources"
        print(" resources:", sorted(p.name for p in resources.iterdir()) if resources.is_dir() else "(sin Resources)")
        if health.get("status") != "ok":
            raise SystemExit(f"Health inesperado: {health}")
        if not health.get("modules_loaded"):
            dump_failure(dest_app, work, proc, log_path)
            raise SystemExit(f"El núcleo arrancó sin módulos: {health.get('modules_loaded')}")

        session = request("/api/v1/session")
        token = session["token"]
        license_path = ROOT / "tools" / "license-issuer" / "samples" / "trial.lic"
        request(
            "/api/v1/license/activate",
            token=token,
            data=license_path.read_bytes(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        modules = request("/api/v1/modules", token=token)["modules"]
        by_id = {item["id"]: item for item in modules}
        for need in NEEDED:
            item = by_id.get(need)
            if not item:
                raise SystemExit(f"Falta el módulo {need}: {sorted(by_id)}")
            if not item.get("enabled"):
                raise SystemExit(f"El módulo {need} no quedó habilitado")
        print("modules ok:", ", ".join(NEEDED))

        body, ctype = multipart("torax.png", png_bytes(), "image/png")
        ingest = request(
            "/api/v1/radiology/ingest",
            token=token,
            data=body,
            headers={"Content-Type": ctype},
            method="POST",
        )
        images = ingest.get("images") or []
        if not images or images[0].get("error"):
            raise SystemExit(f"Ingesta de Radiología falló: {ingest}")
        image = images[0]
        preview = request(image["preview_url"], token=token)
        if not preview:
            raise SystemExit("La vista previa de Radiología llegó vacía")
        pixels = request(f"/api/v1/radiology/images/{image['image_id']}/pixels?frame=0", token=token)
        if not pixels:
            raise SystemExit("Los píxeles de Radiología llegaron vacíos")
        print(f"radiology preview ok: preview_bytes={len(preview)} pixel_bytes={len(pixels)}")

        for module_id, payload in [
            ("medicina-interna", {"chief_complaint": "Dolor torácico de prueba"}),
            ("cirugia-general", {"chief_complaint": "Dolor abdominal de prueba"}),
            ("pediatria", {"chief_complaint": "Fiebre de prueba"}),
            ("ginecologia_obstetricia", {"chief_complaint": "Control prenatal de prueba"}),
        ]:
            created = request(
                "/api/v1/cases",
                token=token,
                data=json.dumps({"module_id": module_id, "input": payload}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            if not created.get("id"):
                raise SystemExit(f"No se pudo crear caso en {module_id}: {created}")
        print("casos de los módulos clínicos ok")
        print("Smoke test macOS OK")
        return 0
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")
        raise SystemExit(f"HTTP {exc.code} en smoke test: {detail}") from exc
    finally:
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proc.kill()
        subprocess.run(["pkill", "-f", "localmed-core"], check=False)
        subprocess.run(["pkill", "-f", "llama-server"], check=False)
        subprocess.run(["hdiutil", "detach", str(mount), "-quiet"], check=False)
        shutil.rmtree(mount, ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
