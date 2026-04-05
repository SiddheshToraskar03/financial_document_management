from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class DocumentResponse(BaseModel):
    document_id: int
    title: str
    company_name: str
    document_type: str
    uploaded_by: Optional[int] = None
    created_at: datetime


class DocumentSearchResponse(BaseModel):
    documents: List[DocumentResponse]


def document_to_response(doc) -> DocumentResponse:
    return DocumentResponse(
        document_id=doc.id,
        title=doc.title,
        company_name=doc.company_name,
        document_type=doc.document_type,
        uploaded_by=doc.uploaded_by,
        created_at=doc.created_at,
    )
