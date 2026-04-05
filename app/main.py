from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api import documents
from app.api.rag import router as rag_router
from app.api.roles import router as roles_router
from app.api.users import router as users_router
from app.core.database import Base, engine

app = FastAPI(title="Financial Document Management API")

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(roles_router)
app.include_router(users_router)
app.include_router(documents.router)
app.include_router(rag_router)


@app.get("/")
def root():
    return {"message": "API is running"}
