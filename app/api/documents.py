import os
import shutil
import uuid
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.document import Document
from app.rbac import enforce_permission
from app.schemas.document_schema import DocumentResponse, DocumentSearchResponse, document_to_response
from app.utils.dependencies import get_current_user
from app.utils.text_extract import extract_text_from_file

router = APIRouter(prefix="/documents", tags=["Documents"])

ALLOWED_TYPES = {"invoice", "report", "contract"}


def _ensure_upload_dir() -> Path:
    path = Path(settings.UPLOAD_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    title: str = Form(...),
    company_name: str = Form(...),
    document_type: str = Form(...),
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if document_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="document_type must be invoice, report, or contract")

    enforce_permission(user_id, "upload")

    upload_root = _ensure_upload_dir()
    safe_name = file.filename or "document"
    stored_name = f"{uuid.uuid4().hex}_{safe_name}"
    dest_path = upload_root / stored_name

    try:
        with dest_path.open("wb") as out:
            shutil.copyfileobj(file.file, out)
    finally:
        await file.close()

    content_text = extract_text_from_file(str(dest_path), safe_name)

    new_doc = Document(
        title=title,
        company_name=company_name,
        document_type=document_type,
        uploaded_by=user_id,
        file_path=str(dest_path),
        content_text=content_text,
    )
    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)
    return document_to_response(new_doc)


@router.get("/search", response_model=DocumentSearchResponse)
def search_documents(
    title: Optional[str] = None,
    company_name: Optional[str] = None,
    document_type: Optional[str] = None,
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_permission(user_id, "view")

    q = db.query(Document)
    if title:
        q = q.filter(Document.title.ilike(f"%{title}%"))
    if company_name:
        q = q.filter(Document.company_name.ilike(f"%{company_name}%"))
    if document_type:
        q = q.filter(Document.document_type == document_type)

    rows = q.all()
    return DocumentSearchResponse(documents=[document_to_response(d) for d in rows])


@router.get("/", response_model=List[DocumentResponse])
def list_documents(
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_permission(user_id, "view")
    rows = db.query(Document).all()
    return [document_to_response(d) for d in rows]


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int,
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_permission(user_id, "view")
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return document_to_response(doc)


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_permission(user_id, "all")
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    if doc.file_path and os.path.isfile(doc.file_path):
        try:
            os.remove(doc.file_path)
        except OSError:
            pass

    db.delete(doc)
    db.commit()
    return {"message": "Document deleted successfully"}
