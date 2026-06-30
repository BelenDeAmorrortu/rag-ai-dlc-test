# Troubleshooting — Ingesta y indexación

Guía de resolución de problemas al subir y procesar documentos.

## El documento queda en estado fallido

**Síntoma:** el upload termina con `status: failed` y un mensaje de error.

**Causas frecuentes:**

1. **Texto extraído vacío o muy corto** — archivos corruptos o PDF escaneado sin OCR disponible.
2. **Tesseract no instalado** — necesario para OCR en PDFs escaneados. En macOS: `brew install tesseract`.
3. **Poppler ausente** — requerido para el pipeline OCR de PDF. En macOS: `brew install poppler`.
4. **Pinecone inaccesible** — API key inválida o índice con dimensiones incorrectas (debe ser **384**).

**Acción recomendada:** revisar logs del backend, corregir la causa y usar **reindex** sobre el mismo documento.

## Chunks generados: cero o muy pocos

**Síntoma:** `chunk_count` es 0 o 1 en un archivo largo.

**Causas:**

- Contenido por debajo del mínimo de **20 caracteres** por chunk (fragmentos muy cortos se descartan).
- Archivo casi vacío tras la extracción.

**Acción:** verificar que el Markdown tenga secciones con párrafos sustanciales bajo cada encabezado.

## La respuesta del chat no cita el documento correcto

**Síntoma:** respuesta genérica o cita otro archivo.

**Checklist:**

1. Confirmar que el documento está en estado **indexed** (no `processing` ni `failed`).
2. Formular preguntas con términos que aparezcan literalmente en el texto fuente.
3. Revisar `RETRIEVAL_SCORE_THRESHOLD` — un umbral muy alto filtra demasiados chunks.
4. Subir varios documentos sobre temas similares puede competir en la recuperación; prueba con un solo doc primero.

## Reindex devuelve 409

El documento está siendo procesado en paralelo. Esperar a que termine el job anterior antes de reintentar.

## Prueba de humo recomendada

1. Subir `01-fundamentos-rag.md`.
2. Esperar estado **indexed**.
3. Preguntar: *¿Qué modelo de embeddings usa el proyecto?*
4. Verificar que la respuesta mencione **`all-MiniLM-L6-v2`** y que aparezca una cita al documento subido.

## Preguntas de prueba sugeridas

- ¿Qué instalar en macOS para OCR de PDF?
- ¿Cuántos caracteres mínimos necesita un chunk?
- ¿Qué dimensiones debe tener el índice de Pinecone?
- ¿Qué hacer si reindex devuelve 409?
