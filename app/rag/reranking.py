"""Reranking: vector top-N → financial relevance top-K (cross-encoder)."""

from __future__ import annotations

from typing import Any

from app.core.config import settings

_reranker: Any = None


def get_reranker():
    global _reranker
    if _reranker is None:
        from sentence_transformers import CrossEncoder
        _reranker = CrossEncoder(settings.RERANKER_MODEL)
    return _reranker


def rerank_by_relevance(
    query: str,
    hits: list[Any],
    top_k: int,
) -> list[tuple[Any, float]]:
    """
    hits: Qdrant ScoredPoint objects with payload containing 'text'.
    Returns (hit, rerank_score) sorted best-first, length <= top_k.
    """
    if not hits:
        return []

    pairs = [[query, (h.payload or {}).get("text", "")] for h in hits]
    scores: list[float] = get_reranker().predict(pairs, batch_size=32).tolist()
    ranked = sorted(zip(hits, scores), key=lambda x: x[1], reverse=True)
    return ranked[:top_k]