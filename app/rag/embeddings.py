"""Embeddings for financial semantic search (LangChain HuggingFace)."""

from __future__ import annotations

from typing import Any

from app.core.config import settings

_model: Any = None


def get_embedding_model():
    global _model
    if _model is None:
        from langchain_community.embeddings import HuggingFaceEmbeddings

        _model = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)
    return _model


def embed_query(text: str) -> list[float]:
    return get_embedding_model().embed_query(text)


def embed_documents(texts: list[str]) -> list[list[float]]:
    return get_embedding_model().embed_documents(texts)
