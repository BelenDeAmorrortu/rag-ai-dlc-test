# Fundamentos de RAG

Este documento describe los conceptos básicos de **Retrieval-Augmented Generation (RAG)** para pruebas del asistente de conocimiento técnico.

## ¿Qué es RAG?

RAG combina recuperación de información con generación de texto. En lugar de confiar únicamente en el conocimiento del modelo, el sistema busca fragmentos relevantes en una base documental y los usa como contexto para responder.

El flujo típico es: **ingesta → chunking → embeddings → indexación → consulta → recuperación → generación**.

## Componentes principales

| Componente | Función |
|------------|---------|
| Vector store | Almacena embeddings y permite búsqueda semántica |
| Retriever | Recupera los chunks más similares a la pregunta |
| LLM | Genera la respuesta usando el contexto recuperado |
| Chunking | Divide documentos largos en fragmentos indexables |

## Chunking en este proyecto

El sistema usa **512 tokens** por chunk con **50 tokens de solapamiento** como estrategia por defecto para PDF.

Para Markdown, el chunking es **consciente de la estructura**: divide por encabezados (`#`, `##`, `###`). Si una sección supera el tamaño máximo, se subdivide con la estrategia fija.

## Embeddings

Los embeddings se generan localmente con el modelo **`all-MiniLM-L6-v2`**, que produce vectores de **384 dimensiones**. El índice de Pinecone debe usar métrica **cosine** y dimensiones **384**.

## Preguntas de prueba sugeridas

- ¿Qué modelo de embeddings usa el proyecto?
- ¿Cuántas dimensiones tienen los vectores?
- ¿Cómo se hace el chunking de archivos Markdown?
- ¿Cuál es el tamaño de chunk por defecto?
