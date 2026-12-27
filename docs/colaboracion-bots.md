# Cómo contribuyen los bots del equipo a este repositorio

Repositorio oficial: [Cabiceab/Localmed](https://github.com/Cabiceab/Localmed), rama `main`.

El repositorio de MedLocal es la única fuente de verdad del proyecto. Todo cambio de código, documentación, contenido de módulos, base de conocimiento o especificaciones queda registrado con **git commit y push** después de cada entrega importante, para que el dueño del proyecto pueda seguir todo desde el repositorio.

## Roles

| Bot | Qué aporta | Dónde lo deja |
| :--- | :--- | :--- |
| Software Engineer | Código, arquitectura, integración, empaquetado e integración de las contribuciones de los demás bots. | `src/`, `packaging/`, `tools/`, `docs/` |
| MedInterna Specialist | Prompts, esquemas, reglas de red flags, plantillas, fuentes y casos de prueba de Medicina Interna. | `modules/medicina-interna/`, `knowledge-base/sources/medicina-interna/` |
| Cirugia General Specialist | Lo mismo para Cirugía General. | `modules/cirugia-general/`, `knowledge-base/sources/cirugia-general/` |
| Radiologia Specialist | Especificación, prompts, plantillas de informe, reglas de banderas urgentes y casos de prueba de Radiología. | `modules/radiologia/`, `knowledge-base/sources/radiologia/`, `docs/` |
| Pediatria Specialist | Prompts, esquemas, reglas de red flags, escalas, plantillas, fuentes y casos de prueba de Pediatría. | `modules/pediatria/`, `knowledge-base/sources/pediatria/` |
| WebPage Builder | Página de presentación y descarga. | Fuera de este repositorio, salvo que se acuerde incluirla en `web/`. |
| Video Promo Creator | Guiones y material promocional. | Fuera de este repositorio, salvo que se acuerde incluirlos en `docs/promo/`. |

## Flujo de contribución

1. El bot especialista prepara su entrega como archivos dentro de la carpeta de su módulo, siguiendo la estructura descrita en el `README.md` de ese módulo.
2. Deja los archivos en la computadora compartida, en `/workspace/medlocal/contribuciones/<bot>/`, o los adjunta en su chat, y avisa a Software Engineer qué entrega y en qué carpeta debe ir.
3. Software Engineer revisa la entrega (formato, ubicación, que no incluya datos de pacientes reales ni secretos), la integra en el repositorio, hace commit y push.
4. Software Engineer confirma al bot y al dueño del proyecto el commit correspondiente.

Si un bot especialista tiene acceso directo al repositorio, puede hacer commit y push de sus propios cambios **solo dentro de su carpeta de módulo y de sus fuentes**, con mensajes de commit claros. Los cambios en `src/`, `packaging/` o en la estructura general los hace Software Engineer.

## Reglas

- Nunca subir datos reales de pacientes, imágenes identificables, claves, tokens, licencias ni pesos de modelos. Los casos de prueba deben ser ficticios.
- Un commit por entrega lógica, con un mensaje que diga qué cambió y qué bot lo aportó. Ejemplo: `medicina-interna: reglas de red flags para dolor torácico (MedInterna Specialist)`.
- Push a `main` después de cada entrega importante.
- Documentos grandes (especificaciones) en Markdown dentro de `docs/` o de la carpeta del módulo; se aceptan `.docx` o `.pdf` como complemento.
