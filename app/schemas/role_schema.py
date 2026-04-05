from pydantic import BaseModel
from typing import List


class RoleCreate(BaseModel):
    name: str


class AssignRole(BaseModel):
    user_id: int
    role_id: int

class RoleResponse(BaseModel):
    user_id: int
    user_name: str
    role: str

class PermissionsResponse(BaseModel):
    user_id: int
    permissions: List[str]