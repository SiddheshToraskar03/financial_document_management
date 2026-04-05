from fastapi import HTTPException
from app.utils.dependencies import get_user_roles

ROLE_PERMISSIONS = {
    "Admin": ["all"],
    "Financial Analyst": ["upload", "edit", "view"],
    "Auditor": ["review", "view"],
    "Client": ["view"],
}


def get_permissions(role_name: str) -> list[str]:
    return ROLE_PERMISSIONS.get(role_name, [])


def enforce_permission(user_id: int, required_permission: str) -> None:
    user_roles = get_user_roles(user_id)
    if not user_roles:
        raise HTTPException(status_code=403, detail="Permission denied: no role assigned")

    user_permissions: list[str] = []
    for role in user_roles:
        user_permissions.extend(get_permissions(role))

    if "all" in user_permissions or required_permission in user_permissions:
        return

    raise HTTPException(status_code=403, detail="Permission denied")
