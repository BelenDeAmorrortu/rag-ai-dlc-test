# Guía de la API de documentos

Referencia técnica del backend FastAPI para gestión de documentos indexados.

## Base URL

En desarrollo local:

```text
http://127.0.0.1:8000
```

Documentación interactiva (Swagger): `http://127.0.0.1:8000/docs`

## Endpoints

### Subir documento

```http
POST /api/documents/upload
Content-Type: multipart/form-data
```

Campo del formulario: `file`. Formatos permitidos:

- `.pdf` — `application/pdf`
- `.md` — `text/markdown`
- `.txt` — `text/plain`

**Límites de validación:**

- Tamaño máximo: **10 MB**
- PDF: máximo **50 páginas**

Respuesta exitosa: `200` con metadatos del documento (`id`, `filename`, `status`, `chunk_count`, etc.).

### Listar documentos

```http
GET /api/documents
```

Devuelve la lista de documentos indexados con su estado de procesamiento.

### Obtener documento

```http
GET /api/documents/{document_id}
```

### Eliminar documento

```http
DELETE /api/documents/{document_id}
```

Elimina el registro en SQLite, los vectores en Pinecone y el archivo local. Respuesta: **204 No Content**.

### Reindexar documento

```http
POST /api/documents/{document_id}/reindex
```

Reprocesa el archivo y reemplaza los vectores existentes. Puede devolver **409 Conflict** si el documento ya está en procesamiento.

## Errores comunes

| Código | Causa típica |
|--------|----------------|
| 400 | Tipo de archivo no soportado o archivo vacío |
| 400 | PDF supera 50 páginas |
| 400 | Archivo supera 10 MB |
| 404 | Documento no encontrado |
| 409 | Reindex en conflicto (procesamiento en curso) |
| 500 | Fallo al eliminar vectores en Pinecone |

## Preguntas de prueba sugeridas

- ¿Qué formatos de archivo acepta el upload?
- ¿Cuál es el límite de páginas para PDF?
- ¿Qué endpoint uso para reindexar un documento?
- ¿Qué código HTTP devuelve un delete exitoso?
