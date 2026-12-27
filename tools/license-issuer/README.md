# Emisor de licencias Localmed

```bash
python tools/license-issuer/issuer.py keygen --out tools/license-issuer/keys
python tools/license-issuer/issuer.py sign --key tools/license-issuer/keys/private.pem --out medico.lic --holder "Dra. Ejemplo" --plan subscription --days 365
```

- `private.pem` no se commitea ni se distribuye.
- La app solo incluye `src/core/localmed/keys/public.pem`.
- `samples/trial.lic` es una licencia de prueba firmada para el prototipo (90 días, módulos de Medicina Interna, Cirugía General, Radiología, Pediatría y Ginecología y Obstetricia).
