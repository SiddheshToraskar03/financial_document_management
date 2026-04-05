from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.rag import service as rag_service
from app.rbac import enforce_permission
from app.schemas.rag_schema import (
    ContextChunk,
    ContextResponse,
    IndexDocumentBody,
    SearchBody,
    ChunkResult,
    SearchResponse,
)
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/rag", tags=["RAG"])


@router.post("/index-document")
def index_document(
    body: IndexDocumentBody,
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_permission(user_id, "upload")
    try:
        result = rag_service.index_document(db, body.document_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.delete("/remove-document/{document_id}")
def remove_document_embeddings(
    document_id: int,
    user_id: int = Depends(get_current_user),
):
    enforce_permission(user_id, "upload")
    rag_service.delete_embeddings_for_document(document_id)
    return {"message": "Embeddings removed", "document_id": document_id}


@router.post("/search", response_model=SearchResponse)
def rag_search(
    body: SearchBody,
    user_id: int = Depends(get_current_user),
):
    enforce_permission(user_id, "view")
    try:
        raw = rag_service.search_semantic(body.query)
        return SearchResponse(
            results=[
                ChunkResult(
                    document_id=r["document_id"],
                    chunk_text=r["chunk_text"],
                    score=r["score"],
                )
                for r in raw
            ]
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/context/{document_id}", response_model=ContextResponse)
def rag_context(
    document_id: int,
    user_id: int = Depends(get_current_user),
):
    enforce_permission(user_id, "view")
    chunks = rag_service.get_document_context(document_id)
    return ContextResponse(
        document_id=document_id,
        chunks=[
            ContextChunk(chunk_index=c["chunk_index"], text=c["text"]) for c in chunks
        ],
    )
