# Prototipo Localmed — notas de implementación

Este prototipo sigue `docs/MedLocal_Arquitectura_MVP.md` con recortes conscientes para llegar a un producto usable:

- SQLite estándar (sin SQLCipher todavía).
- Un solo usuario local implícito.
- Visor de radiología por PNG renderizado en el núcleo (ventana/nivel DICOM cuando existe).
- Sin clasificador ONNX de RX ni Orthanc en esta versión.
- LLM real vía llama-server si hay GGUF; modo mock para pruebas y equipos sin pesos.
- Instalador Windows NSIS preparado en CI; los modelos se documentan aparte por tamaño.
