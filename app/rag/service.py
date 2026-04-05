"""
RAG orchestration: text → chunk → embed → Qdrant (assignment pipeline).
Vector search → rerank → top results.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.document import Document
from app.rag import chunking, embeddings, qdrant_store, reranking
from app.utils.text_extract import extract_text_from_file


def delete_embeddings_for_document(document_id: int) -> None:
    qdrant_store.delete_by_document_id(document_id)


def index_document(db: Session, document_id: int) -> dict[str, Any]:
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise ValueError("Document not found")

    text = (doc.content_text or "").strip()
    if not text and doc.file_path:
        filename = doc.file_path.split("/")[-1].split("\\")[-1]
        text = extract_text_from_file(doc.file_path, filename).strip()
    if not text:
        raise ValueError("No text content to index")

    chunks = chunking.split_text_into_chunks(text)
    if not chunks:
        raise ValueError("No chunks produced from document")

    vectors = embeddings.embed_documents(chunks)
    qdrant_store.ensure_collection(len(vectors[0]))
    qdrant_store.delete_by_document_id(document_id)
    qdrant_store.upsert_chunks(document_id, chunks, vectors)

    return {"document_id": document_id, "chunks_indexed": len(chunks)}


def search_semantic(query: str) -> list[dict[str, Any]]:
    if not query.strip():
        raise ValueError("Query must not be empty")

    qvec = embeddings.embed_query(query)
    hits = qdrant_store.search_similar(qvec, settings.VECTOR_SEARCH_LIMIT)
    if not hits:
        return []

    ranked = reranking.rerank_by_relevance(query, hits, settings.RERANK_TOP_K)
    results: list[dict[str, Any]] = []
    for h, score in ranked:
        payload = h.payload or {}
        results.append(
            {
                "document_id": int(payload.get("document_id", 0)),
                "chunk_text": str(payload.get("text", "")),
                "score": float(score),
            }
        )
    return results


def get_document_context(document_id: int) -> list[dict[str, Any]]:
    return qdrant_store.scroll_chunks_for_document(document_id)
