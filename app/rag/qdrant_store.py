"""Qdrant vector store: collection lifecycle, upsert, delete, search, scroll."""

from __future__ import annotations

import uuid
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    FilterSelector,
    MatchValue,
    PointStruct,
    VectorParams,
)

from app.core.config import settings

_client: QdrantClient | None = None


def client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(url=settings.QDRANT_URL)
    return _client


def collection_name() -> str:
    return settings.QDRANT_COLLECTION


def collection_exists() -> bool:
    return client().collection_exists(collection_name())  


def ensure_collection(vector_size: int) -> None:
    if not client().collection_exists(collection_name()):  
        client().create_collection(
            collection_name=collection_name(),
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )


def delete_by_document_id(document_id: int) -> None:
    if not collection_exists():
        return
    client().delete(
        collection_name=collection_name(),
        points_selector=FilterSelector(
            filter=Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(value=document_id),
                    )
                ]
            )
        ),
    )


def upsert_chunks(
    document_id: int,
    chunks: list[str],
    vectors: list[list[float]],
) -> None:
    points: list[PointStruct] = []
    for i, (chunk, vec) in enumerate(zip(chunks, vectors)):
        point_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{document_id}:{i}"))
        points.append(
            PointStruct(
                id=point_id,
                vector=vec,
                payload={
                    "document_id": document_id,
                    "chunk_index": i,
                    "text": chunk,
                },
            )
        )
    client().upsert(collection_name=collection_name(), points=points)


def search_similar(query_vector: list[float], limit: int) -> list[Any]:
    if not collection_exists():
        return []
    result = client().query_points(
        collection_name=collection_name(),
        query=query_vector,
        limit=limit,
    )
    return result.points  


def scroll_chunks_for_document(document_id: int) -> list[dict[str, Any]]:
    if not collection_exists():
        return []
    records, _ = client().scroll(
        collection_name=collection_name(),
        scroll_filter=Filter(
            must=[
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id),
                )
            ]
        ),
        limit=10_000,
        with_payload=True,
        with_vectors=False,
    )
    out: list[dict[str, Any]] = [
        {
            "chunk_index": int((r.payload or {}).get("chunk_index", 0)),
            "text": str((r.payload or {}).get("text", "")),
        }
        for r in records
    ]
    out.sort(key=lambda x: x["chunk_index"])
    return out