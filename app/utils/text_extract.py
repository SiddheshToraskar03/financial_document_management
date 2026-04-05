from pathlib import Path

from fastapi import HTTPException


def extract_text_from_file(file_path: str, original_filename: str) -> str:
    path = Path(file_path)
    if not path.is_file():
        raise HTTPException(status_code=400, detail="Stored file not found")

    suffix = Path(original_filename).suffix.lower()
    try:
        if suffix == ".txt":
            return path.read_text(encoding="utf-8", errors="replace")
        if suffix == ".pdf":
            from pypdf import PdfReader

            reader = PdfReader(str(path))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        if suffix == ".docx":
            import docx

            doc = docx.Document(str(path))
            return "\n".join(p.text for p in doc.paragraphs)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not extract text: {exc!s}") from exc

    raise HTTPException(status_code=400, detail="Unsupported file type for text extraction")
