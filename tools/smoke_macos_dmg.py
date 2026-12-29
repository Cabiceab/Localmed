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


def wait_health(timeout: int = 90) -> dict:
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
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
    bins = [p for p in macos.iterdir() if p.is_file()]
    if not bins:
        raise SystemExit(f"No hay ejecutable en {macos}")
    return bins[0]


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
        print(" binary:", binary)
        file_out = subprocess.run(["file", str(binary)], check=False, text=True, capture_output=True)
        print(file_out.stdout.strip() or file_out.stderr.strip())
        lipo = subprocess.run(["lipo", "-info", str(binary)], check=False, text=True, capture_output=True)
        print((lipo.stdout or lipo.stderr).strip())
        print(" uname:", os.uname().machine)

        log_path = work / "launch.log"
        proc = subprocess.Popen(
            [str(binary)],
            stdout=log_path.open("w"),
            stderr=subprocess.STDOUT,
            cwd=str(work),
        )
        health = wait_health()
        print("health:", health)
        if health.get("status") != "ok":
            raise SystemExit(f"Health inesperado: {health}")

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
