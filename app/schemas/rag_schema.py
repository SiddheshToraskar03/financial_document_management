from pydantic import BaseModel


class IndexDocumentBody(BaseModel):
    document_id: int


class SearchBody(BaseModel):
    query: str


class ChunkResult(BaseModel):
    document_id: int
    chunk_text: str
    score: float


class SearchResponse(BaseModel):
    results: list[ChunkResult]


class ContextChunk(BaseModel):
    chunk_index: int
    text: str


class ContextResponse(BaseModel):
    document_id: int
    chunks: list[ContextChunk]
