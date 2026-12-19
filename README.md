# MedLocal

Repositorio oficial: [github.com/Cabiceab/Localmed](https://github.com/Cabiceab/Localmed)

Software de escritorio descargable de apoyo clínico con IA local y RAG para **Medicina Interna**, **Cirugía General** y **Radiología**. Funciona 100 % offline: el modelo y la base de conocimiento se ejecutan en el equipo del médico.

> MedLocal es una herramienta de apoyo a la decisión clínica. No sustituye el criterio médico; toda salida es un borrador que debe revisar un profesional de la salud.

## Estado

Fase 0 (base técnica) en curso. Este repositorio contiene la estructura inicial, la documentación de arquitectura y las carpetas de los módulos por especialidad.

## Estructura

```text
medlocal/
├── src/                      # Código de la aplicación (interfaz Tauri + núcleo Python)
├── modules/
│   ├── medicina-interna/     # Prompts, esquemas, reglas de red flags, plantillas y casos de prueba
│   ├── cirugia-general/
│   └── radiologia/
├── knowledge-base/
│   ├── sources/              # Fuentes clínicas aprobadas para el RAG, por módulo
│   └── indexes/              # Índices RAG preconstruidos (se generan; no se editan a mano)
├── docs/                     # Arquitectura, especificaciones y guías de colaboración
├── packaging/                # Instaladores (Windows primero)
├── tools/                    # Utilidades (emisión de licencias, construcción de índices)
└── README.md
```

## Documentación

- [Arquitectura técnica del MVP](docs/arquitectura-mvp.md)
- [Especificación del módulo de Radiología](docs/modulo-radiologia-mvp.md)
- [Cómo contribuyen los bots del equipo](docs/colaboracion-bots.md)

## Decisiones técnicas principales

- Interfaz: Tauri 2 + React + TypeScript.
- Núcleo: Python + FastAPI.
- Motor de IA: llama.cpp (`llama-server`) incluido en el instalador.
- RAG y datos: SQLite + `sqlite-vec`, cifrado en reposo.
- Plataforma inicial: Windows 10/11 de 64 bits.
