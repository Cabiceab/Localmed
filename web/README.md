# MedLocal — landing de presentación

Sitio estático de MedLocal. No forma parte de la aplicación de escritorio.

## Despliegue en Vercel

Importe el repositorio [Cabiceab/Localmed](https://github.com/Cabiceab/Localmed) y use estos ajustes:

| Ajuste | Valor |
| :--- | :--- |
| Root Directory | `web` |
| Framework Preset | Other |
| Build Command | vacío (sin comando de build) |
| Output Directory | `.` (la propia carpeta `web`) |
| Install Command | vacío |

`web/vercel.json` fija Framework Other, omite install y build, y sirve los archivos de esta carpeta tal cual.

No use la raíz del repositorio como Root Directory: ahí vive la aplicación de escritorio (`src/`, `packaging/`, `modules/`, `knowledge-base/`).

## Vista local

```bash
python -m http.server 4173 --directory web
```

Abra http://localhost:4173. El modo por defecto es preventa (`<body data-mode="preventa">`). Para previsualizar el modo venta: http://localhost:4173/?modo=venta

Los marcadores `[DOMINIO]`, `[correo de contacto]`, `[Razón social]` y `[NIT]` se dejan como están hasta tener los datos definitivos.
