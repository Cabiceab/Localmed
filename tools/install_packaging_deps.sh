#!/usr/bin/env bash
# Instala el núcleo y PyInstaller. En macOS Intel, cryptography ya no publica
# wheel x86_64: hay que compilarlo con OpenSSL estático para que el binario
# congelado no cargue un libssl distinto al de la extensión Rust.
set -euo pipefail

python -m pip install -U pip

if [[ "$(uname -s)" == "Darwin" && "$(uname -m)" == "x86_64" ]]; then
  if ! brew list --versions openssl@3 >/dev/null 2>&1; then
    brew install openssl@3
  fi
  export OPENSSL_DIR
  OPENSSL_DIR="$(brew --prefix openssl@3)"
  export OPENSSL_STATIC=1
  echo "macOS Intel: compilando cryptography con OpenSSL estático desde ${OPENSSL_DIR}"
  python -m pip cache remove cryptography >/dev/null 2>&1 || true
  python -m pip install --no-binary cryptography --no-cache-dir "cryptography>=42"
  rust_so="$(python - <<'PY'
import pathlib, cryptography
print(pathlib.Path(cryptography.__file__).resolve().parent / "hazmat" / "bindings" / "_rust.abi3.so")
PY
)"
  echo "cryptography extension: ${rust_so}"
  otool -L "${rust_so}"
  if otool -L "${rust_so}" | grep -Eq 'libssl|libcrypto'; then
    echo "cryptography sigue enlazando OpenSSL de forma dinámica" >&2
    exit 1
  fi
fi

python -m pip install -e "./src/core[packaging]"
