---
id: ped-transversal-readme-base-conocimiento
modulo: pediatria
especialidad: transversal
sindrome: indice
tipo: indice
poblacion: pediatrico_y_neonatal
fuentes:
  - nombre: "Índice de la base de conocimiento de Pediatría de Localmed"
    organizacion: "Localmed / Pediatria Specialist"
    anio: 2026
    url: "interno"
    licencia: "Contenido original del proyecto"
version: "0.1.0"
fecha_revision: "2026-12-27"
estado: borrador_pendiente_revision_medica
idioma: es
---

# Base de conocimiento clínico — Módulo de Pediatría (Localmed)

> **Aviso importante:** todo el contenido de esta carpeta es un **borrador clínico de apoyo a la decisión** pendiente de revisión médica formal (`estado: borrador_pendiente_revision_medica`). No constituye prescripción autónoma ni reemplaza el juicio clínico presencial.

## 1. Alcance y cobertura clínica (v0.1.0)

Base de conocimiento RAG 100 % offline para el módulo `pediatria` de Localmed (repositorio destino: `Cabiceab/Localmed`), en español y con contexto colombiano (AIEPI clínico / Herramienta Clínica Primera Infancia y PAI).

| Documento | Contenido |
| :--- | :--- |
| `general/signos-vitales-y-tep-por-edad.md` | TEP, FC, FR, PA, temperatura, SpO2, llenado capilar, glucemia y peso |
| `neonatologia/fiebre-y-sepsis-neonatal-lactante-menor.md` | Fiebre ≤ 28 días y 29–90 días, signos de peligro, hipoglucemia neonatal, meningitis/petequias |
| `neumologia/bronquiolitis-y-neumonia-pediatrica.md` | Bronquiolitis, Wood-Downes-Ferrés, neumonía OMS, crup y Westley, oxígeno |
| `gastroenterologia-nutricion/diarrea-aguda-y-deshidratacion-aiepi.md` | Clasificación OMS/AIEPI, CDS, planes A, B y C, zinc |
| `neurologia-urgencias/convulsiones-febriles-y-estatus-epileptico.md` | Convulsión febril simple/compleja, estatus, benzodiacepinas ponderales |
| `urgencias-alergologia/anafilaxia-pediatrica.md` | Reconocimiento, adrenalina IM 0,01 mg/kg, líquidos, observación |
| `crecimiento-vacunacion/crecimiento-desarrollo-y-pai-colombia.md` | Estándares OMS, banderas rojas del desarrollo, esquema PAI 2026 |
| `farmacologia-ponderal/tabla-dosificacion-ponderal-referenciada.md` | Dosis por kg de medicamentos pediátricos esenciales con fuente |
| `motivos-consulta/*.md` | Motivos pediátricos añadidos en v0.2: fiebre por edad, respiratorio, diarrea, desnutrición, neonatología, neurología, CAD, sepsis, dengue, riñón, hematología, cáncer, maltrato, adolescencia, PAI y desarrollo. Borrador pendiente de revisión médica. |

## 2. Esquema de metadatos (YAML front matter)

Igual que Medicina Interna: `id`, `modulo`, `especialidad`, `sindrome`, `tipo`, `poblacion`, `fuentes` (lista con `nombre`, `organizacion`, `anio`, `url`, `licencia`), `version`, `fecha_revision`, `estado`, `idioma`.

## 3. Notas de integración

- `rag.py` omite `README.md` y `catalogo-fuentes-y-licencias.md` al indexar; los 8 documentos clínicos sí se indexan, divididos por encabezados `##` / `###`.
- Las secciones se redactaron cortas para que los primeros 1200 caracteres de cada fragmento (`orchestrator.py`) contengan la orientación completa.
- Fuentes y licencias: ver [catalogo-fuentes-y-licencias.md](./catalogo-fuentes-y-licencias.md).
