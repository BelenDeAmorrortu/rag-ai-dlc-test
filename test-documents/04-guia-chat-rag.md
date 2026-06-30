# Guía del chat RAG

Describe el comportamiento del endpoint de preguntas y respuestas con recuperación semántica.

## Endpoint

```http
POST /api/chat/message
Content-Type: application/json
```

Cuerpo de ejemplo:

```json
{
  "session_id": "mi-sesion-123",
  "message": "¿Cómo funciona el chunking de Markdown?"
}
```

## Flujo de procesamiento

1. **Validación de entrada** — guardrails sobre el mensaje del usuario.
2. **Comprobación de documentos** — si no hay documentos indexados, responde con un mensaje indicando que no hay base de conocimiento.
3. **Recuperación** — busca chunks similares en Pinecone según la pregunta.
4. **Filtrado por umbral** — descarta chunks con score por debajo del umbral configurado (`RETRIEVAL_SCORE_THRESHOLD` en `.env`).
5. **Construcción de contexto** — ensambla los chunks filtrados para el prompt.
6. **Generación** — el LLM (Gemini) produce la respuesta.
7. **Citas** — la respuesta incluye referencias a los chunks utilizados.

## Memoria de conversación

El sistema mantiene historial por `session_id`. Las sesiones expiran tras un TTL configurable para liberar memoria.

Cada turno almacena la pregunta del usuario y la respuesta del asistente.

## Respuesta cuando no hay contexto suficiente

Si la recuperación no encuentra chunks relevantes por encima del umbral, el asistente responde con un mensaje de **contexto insuficiente** en lugar de inventar información.

Este comportamiento es intencional: prioriza **grounding** sobre alucinación.

## Campos de la respuesta

| Campo | Descripción |
|-------|-------------|
| `session_id` | Identificador de la sesión |
| `answer` | Texto generado por el LLM |
| `citations` | Fragmentos fuente con scores |
| `retrieval_performed` | Indica si se ejecutó búsqueda vectorial |

## Variables de entorno relevantes

- `GEMINI_API_KEY` — clave para el LLM
- `PINECONE_API_KEY` y `PINECONE_INDEX_NAME` — vector store
- `MAX_CONTEXT_TOKENS` — presupuesto de tokens para el prompt
- `RETRIEVAL_SCORE_THRESHOLD` — umbral mínimo de similitud

## Preguntas de prueba sugeridas

- ¿Qué pasa si no hay documentos indexados?
- ¿Para qué sirve el session_id?
- ¿Qué significa retrieval_performed?
- ¿Qué variable controla el umbral de recuperación?
