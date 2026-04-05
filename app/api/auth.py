from fastapi import APIRouter
from app.schemas.auth_schema import RegisterRequest, LoginRequest, TokenResponse
from app.services.auth_service import register_user, login_user

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register")
def register(user: RegisterRequest):
    return register_user(user.username, user.email, user.password)

@router.post("/login", response_model=TokenResponse)
def login(user: LoginRequest):
    return login_user(user.username, user.password)