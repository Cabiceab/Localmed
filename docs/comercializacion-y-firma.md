# Comercialización, firma de instaladores y separación de claves

Este documento describe cómo firmar y notarizar Localmed para una beta cerrada o un lanzamiento comercial, y cómo separar las claves de licencia de producción de las del prototipo.

Localmed sigue siendo una herramienta de apoyo a la decisión clínica. La firma del instalador autentica el software; no sustituye la revisión médica de cada borrador.

## 1. Qué se firma

| Artefacto | Plataforma | Mecanismo |
| :--- | :--- | :--- |
| Instalador NSIS `Localmed_*_x64-setup.exe` | Windows | Authenticode (`signtool`) |
| `Localmed.exe`, `localmed-core.exe`, `llama-server.exe` | Windows | Authenticode, antes de empaquetar si es posible |
| `Localmed.app` y `.dmg` | macOS | Developer ID Application + notarización Apple |

La CI (`.github/workflows/windows-installer.yml`) firma **solo cuando los secretos están configurados**. Si faltan, el trabajo omite la firma y permanece verde. Eso permite desarrollar sin certificados.

Si faltan los secretos de Apple, la CI aplica firma ad-hoc a los binarios Mach-O del `.app` (núcleo PyInstaller y llama.cpp) para que macOS permita arrancar el núcleo. Esa firma no sustituye Developer ID ni la notarización: macOS sigue tratando la app como de desarrollador no identificado. Las instrucciones para abrirla (Privacidad y seguridad, o `xattr -dr com.apple.quarantine`) están en [INSTALACION.md](INSTALACION.md). El artefacto de CI se llama `localmed-macos-dmg`; el archivo interno indica la arquitectura (`Localmed-macos-arm64.dmg` o `Localmed-macos-x86_64.dmg`).

## 2. Secretos de GitHub Actions

Cree estos secretos en el repositorio (Settings → Secrets and variables → Actions). No los suba al código.

### Windows Authenticode

| Secreto | Contenido |
| :--- | :--- |
| `WINDOWS_CERT_PFX_BASE64` | Certificado `.pfx` / `.p12` codificado en Base64 |
| `WINDOWS_CERT_PASSWORD` | Contraseña del PFX |

> **Estado (enero de 2027): este paso solo sirve con un PFX, y las autoridades públicas ya no lo entregan.** Desde junio de 2023 la clave debe vivir en un token físico o en un servicio en la nube (HSM). Hay que adaptar el paso «Sign Windows installer» al proveedor que se elija.
>
> Además, hoy se firma después de empaquetar: queda firmado el instalador, pero no los ejecutables que instala. Al adaptarlo, firme `localmed-core.exe` y los binarios de `llama/` antes de `tauri build`, y use `bundle.windows.signCommand` para la app y el instalador.
>
> Un certificado EV ya no evita el aviso de SmartScreen: según [Microsoft](https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation), la reputación se gana igual que con uno OV. No compensa pagar más por EV solo por eso.

Preparar el PFX (solo si ya se tiene uno):

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("localmed-codesign.pfx")) | Set-Content pfx.b64
```

En el runner, la CI decodifica el PFX a un archivo temporal, firma con `signtool sign /fd SHA256 /td SHA256 /tr http://timestamp.digicert.com` y borra el PFX.

Requisitos del certificado:

- Emitido por una CA de confianza Windows (OV o EV).
- Uso de firma de código.
- Timestamp RFC 3161 para que la firma siga válida al caducar el certificado.

### macOS Developer ID y notarización

| Secreto | Contenido |
| :--- | :--- |
| `APPLE_CERTIFICATE` | Certificado Developer ID Application `.p12` en Base64 |
| `APPLE_CERTIFICATE_PASSWORD` | Contraseña del `.p12` |
| `APPLE_SIGNING_IDENTITY` | Nombre exacto, p. ej. `Developer ID Application: Razón Social (TEAMID)` |
| `APPLE_ID` | Apple ID de la cuenta de desarrollador |
| `APPLE_APP_PASSWORD` | Contraseña de aplicación (appleid.apple.com), no la contraseña principal |
| `APPLE_TEAM_ID` | Team ID de 10 caracteres |

Tauri usa estas variables en `tauri build`. Tras firmar, `xcrun notarytool submit --wait` envía el DMG y `stapler staple` adjunta el ticket.

Comprobar en un Mac de prueba:

```bash
codesign --verify --deep --strict --verbose=2 Localmed.app
spctl --assess --type execute --verbose Localmed.app
xcrun stapler validate Localmed_*.dmg
```

## 3. Separación de claves de licencia

El prototipo incluye `tools/license-issuer/samples/trial.lic` y una clave pública de demostración en `src/core/localmed/keys/public.pem`. **No use ese par en producción.**

Pasos para producción:

1. Genere un par Ed25519 nuevo en una máquina offline o HSM:
   ```bash
   python tools/license-issuer/issuer.py --generate-keys --out /ruta/segura/prod-keys
   ```
   (Si el emisor actual solo firma, genere el par con OpenSSL o `cryptography` y adapte el emisor.)
2. Copie **solo** `public.pem` de producción a `src/core/localmed/keys/public.pem` en la rama de release.
3. Guarde `private.pem` fuera del repositorio, cifrado, con acceso limitado al responsable de licencias.
4. Emita licencias de beta cerrada con caducidad corta, titular nominativo y módulos contratados.
5. Revoque el par del prototipo: no firme licencias comerciales con la clave de `trial.lic`.
6. Documente el hash SHA-256 de la clave pública de producción en el acta de release.

La verificación de licencia es local (Ed25519). El instalador firmado y la licencia son controles distintos: el primero autentica el binario; el segundo habilita módulos.

## 4. Modelos, datos clínicos y cifrado

- Los pesos GGUF/ONNX no se meten en el instalador firmado salvo decisión explícita de redistribución y licencia.
- El médico puede importar un `.gguf` desde USB (instalación 100 % offline).
- El historial de consultas se cifra en reposo (Fernet). Por defecto la clave vive en el llavero del sistema o en un archivo local con permisos restringidos. En Ajustes se puede añadir una frase de cifrado.
- No envíe bases `localmed.db` de pacientes a soporte sin un procedimiento de desidentificación.
- Solo se recomiendan modelos con `commercial_ok`. Qwen2.5 3B es **solo evaluación / no comercial** (Qwen RESEARCH LICENSE AGREEMENT). Qwen2.5 72B no se ofrece.
- En equipos de ~8 GB el modelo recomendado es **Localmed Ligero** (Qwen2.5 1.5B). Localmed Consultorio (Llama 3.2 3B) queda como opcional; si se usa, hay que mostrar **Built with Llama** y conservar la Llama 3.2 Community License. Detalle: [licencias-modelos.md](licencias-modelos.md).

## 5. Lista de comprobación de release

1. `src/core` pytest en verde con `LOCALMED_MOCK_LLM=1`.
2. TypeScript del escritorio (`npx tsc --noEmit`).
3. Instalador Windows generado; si hay secretos, Authenticode válido (`Get-AuthenticodeSignature`).
4. DMG macOS (`localmed-macos-dmg`); si hay secretos, `codesign` + notarización + staple. Si no hay firma, entregar las instrucciones de Gatekeeper de `docs/INSTALACION.md`.
5. Clave pública de producción distinta de la del prototipo.
6. Catálogo `models_catalog.json` con SHA-256 vigentes y licencias contrastadas con la fuente oficial.
7. Ningún modelo recomendado o predeterminado con licencia no comercial.
8. Avisos Apache-2.0, MIT y, si se ofrece Llama, **Built with Llama** más el texto de la Community License.
9. Aviso clínico visible: todo resultado es un borrador para revisión médica.
