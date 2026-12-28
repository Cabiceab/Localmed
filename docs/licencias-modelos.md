# Licencias de modelos de terceros

Auditoría hecha el 28 de diciembre de 2026 contra la ficha y el archivo LICENSE oficiales de Hugging Face (API ` /api/models/<repo> ` y `raw/main/LICENSE`). Localmed se comercializa: ningún modelo no comercial puede ser predeterminado ni recomendado.

Los pesos no se redistribuyen dentro del instalador salvo decisión explícita. Si se descargan o se copian desde USB, hay que conservar estos avisos.

## Resultado de la auditoría

| Nombre Localmed | Modelo técnico | Fuente oficial | Licencia verificada | ¿Uso comercial? |
| :--- | :--- | :--- | :--- | :--- |
| Localmed Ligero | Qwen2.5 1.5B Instruct Q4_K_M | [Qwen/Qwen2.5-1.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) | Apache-2.0 | Sí, con avisos |
| Localmed Evaluación 3B | Qwen2.5 3B Instruct Q4_K_M | [Qwen/Qwen2.5-3B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/blob/main/LICENSE) | Qwen RESEARCH LICENSE AGREEMENT | No. Solo evaluación / no comercial |
| Localmed Consultorio | Llama 3.2 3B Instruct Q4_K_M | [meta-llama/Llama-3.2-3B-Instruct](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct) (GGUF: [bartowski/Llama-3.2-3B-Instruct-GGUF](https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF)) | Llama 3.2 Community License | Sí, con atribución y política de uso |
| Localmed Estándar | Qwen2.5 7B Instruct Q4_K_M | [Qwen/Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) | Apache-2.0 | Sí, con avisos |
| Localmed Estándar Plus | Qwen2.5 7B Instruct Q5_K_M | misma familia 7B | Apache-2.0 | Sí, con avisos |
| Localmed Pro | Qwen2.5 14B Instruct Q4_K_M | [Qwen/Qwen2.5-14B-Instruct](https://huggingface.co/Qwen/Qwen2.5-14B-Instruct) | Apache-2.0 | Sí, con avisos |
| Localmed Pro Plus | Qwen2.5 14B Instruct Q5_K_M | misma familia 14B | Apache-2.0 | Sí, con avisos |
| Localmed Índice | multilingual-e5-small ONNX | original [intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small); ONNX [Xenova/multilingual-e5-small](https://huggingface.co/Xenova/multilingual-e5-small) | MIT (modelo original). El repo Xenova no declara otra licencia | Sí, con aviso MIT |

### Modelos Qwen que no están en el catálogo, verificados igual

| Modelo | Licencia oficial | Nota |
| :--- | :--- | :--- |
| Qwen2.5 0.5B Instruct | Apache-2.0 | Comercial, pero más débil que 1.5B para español clínico |
| Qwen2.5 3B Instruct | Qwen RESEARCH LICENSE AGREEMENT | No comercial. El catálogo lo marcaba por error como Apache-2.0 |
| Qwen2.5 72B Instruct | [Qwen LICENSE AGREEMENT](https://huggingface.co/Qwen/Qwen2.5-72B-Instruct/blob/main/LICENSE) | No es Apache-2.0. Permite uso comercial con tope de 100 millones de usuarios activos mensuales y avisos propios. **No se ofrece** en Localmed |

Otras piezas opcionales fuera del catálogo GGUF de texto:

- SmolVLM-500M-Instruct: Apache-2.0 ([HuggingFaceTB](https://huggingface.co/HuggingFaceTB/SmolVLM-500M-Instruct) y [ggml-org](https://huggingface.co/ggml-org/SmolVLM-500M-Instruct-GGUF)).
- densenet121-res224-nih: Apache-2.0. Atribución NIH ChestX-ray14.

## Qué se corrigió

El catálogo listaba Qwen2.5 3B como Apache-2.0 y lo dejaba como opción fuerte del nivel 4–8 GB. La licencia oficial es de investigación: uso no comercial salvo licencia aparte de Alibaba. Queda visible como **Localmed Evaluación 3B**, marcado **solo evaluación / no comercial**, y excluido de recomendaciones y del arranque automático.

## Recomendación por equipo

| Equipo | Nivel | Modelo recomendado |
| :--- | :--- | :--- |
| 4–5,5 GB RAM | Ligero | Localmed Ligero (Qwen2.5 1.5B, Apache-2.0) |
| ~8 GB RAM, p. ej. 8 núcleos, 7,8 GB, GTX 1650 Ti 4 GB | Ligero | Localmed Consultorio (Llama 3.2 3B, Community License) |
| 16 GB RAM | Recomendado | Localmed Estándar (Qwen2.5 7B Q4_K_M, Apache-2.0) |
| 32 GB RAM o GPU con ≥24 GB RAM | Alta precisión | Localmed Pro (Qwen2.5 14B Q4_K_M, Apache-2.0) |

En todos los casos se recomienda también Localmed Índice (embeddings MIT).

## Obligaciones que Localmed cumple

### Apache-2.0 (Qwen 1.5B / 7B / 14B)

Conservar el aviso de copyright y una copia de la licencia. Texto: [docs/licencias/Apache-2.0.txt](licencias/Apache-2.0.txt).

### MIT (multilingual-e5-small)

Conservar el aviso MIT. Texto: [docs/licencias/MIT.txt](licencias/MIT.txt).

### Llama 3.2 Community License (Localmed Consultorio)

La sección 1.b.i exige:

1. Entregar una copia del Acuerdo junto con los materiales Llama.
2. Mostrar de forma destacada **Built with Llama** en la interfaz, la página Acerca de o la documentación del producto.

También aplican la Acceptable Use Policy y el aviso:

> Llama 3.2 is licensed under the Llama 3.2 Community License, Copyright © Meta Platforms, Inc. All Rights Reserved.

Textos incluidos:

- [docs/licencias/LLAMA-3.2-COMMUNITY-LICENSE.txt](licencias/LLAMA-3.2-COMMUNITY-LICENSE.txt)
- [docs/licencias/LLAMA-3.2-ACCEPTABLE-USE-POLICY.txt](licencias/LLAMA-3.2-ACCEPTABLE-USE-POLICY.txt)
- [docs/licencias/NOTICE.txt](licencias/NOTICE.txt)

La UI muestra **Built with Llama** en Modelos locales, en la franja del motor y en Acerca de.

### Qwen RESEARCH LICENSE (Evaluación 3B)

Solo investigación o evaluación. Si alguien lo descarga para pruebas internas, debe conservar [docs/licencias/QWEN-RESEARCH-LICENSE.txt](licencias/QWEN-RESEARCH-LICENSE.txt). No se recomienda ni se activa por defecto.

## Dónde se ve en el producto

- **Modelos locales**: nombre Localmed, detalle técnico plegable, licencia y marca de evaluación.
- **Acerca de**: tabla de licencias de terceros y Built with Llama.
- Arranque automático: si hay varios `.gguf`, se prefiere un modelo comercial del catálogo frente a Qwen2.5 3B.
