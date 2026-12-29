#!/usr/bin/env bash
# Firma ad-hoc el .app dentro de un DMG sin Developer ID y vuelve a empaquetarlo.
# macOS rechaza binarios Mach-O anidados (PyInstaller, llama.cpp) si no están firmados.
set -euo pipefail

dmg="${1:-}"
if [[ -z "$dmg" || ! -f "$dmg" ]]; then
  echo "Uso: $0 <archivo.dmg>" >&2
  exit 1
fi

if [[ -n "${APPLE_CERTIFICATE:-}" && -n "${APPLE_SIGNING_IDENTITY:-}" ]]; then
  echo "Hay identidad Developer ID: se omite la firma ad-hoc."
  exit 0
fi

mount="$(mktemp -d /tmp/localmed-sign-mount.XXXXXX)"
work="$(mktemp -d /tmp/localmed-sign-work.XXXXXX)"
cleanup() {
  hdiutil detach "$mount" -quiet >/dev/null 2>&1 || true
  rm -rf "$mount" "$work"
}
trap cleanup EXIT

hdiutil attach -nobrowse -readonly -mountpoint "$mount" "$dmg" >/dev/null
app_src="$(find "$mount" -maxdepth 1 -name '*.app' -print -quit)"
if [[ -z "$app_src" ]]; then
  echo "El DMG no contiene un .app" >&2
  exit 1
fi
app="$work/$(basename "$app_src")"
cp -R "$app_src" "$app"
hdiutil detach "$mount" -quiet
xattr -cr "$app" || true

# Restaura ejecución en el núcleo y en las bibliotecas nativas del bundle.
find "$app" -type f \( -name 'localmed' -o -name 'localmed-core' -o -name 'llama-server' -o -name '*.dylib' -o -name '*.so' \) -exec chmod +x {} \;

signed=0
while IFS= read -r -d '' candidate; do
  if file "$candidate" | grep -q 'Mach-O'; then
    codesign --force --sign - --timestamp=none "$candidate"
    signed=$((signed + 1))
  fi
done < <(find "$app/Contents" -type f -print0)
codesign --force --deep --sign - --timestamp=none "$app"
codesign --verify --deep --strict "$app"
echo "Firma ad-hoc aplicada a $signed binarios Mach-O"

rm -f "$dmg"
hdiutil create -volname Localmed -srcfolder "$app" -ov -format UDZO "$dmg" >/dev/null
ls -lh "$dmg"
