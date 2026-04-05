from fastapi import APIRouter, Depends, HTTPException

from app.core.database import get_db_connection
from app.rbac import enforce_permission, get_permissions
from app.schemas.role_schema import AssignRole, PermissionsResponse, RoleResponse
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/assign-role")
def assign_role(assign: AssignRole, user_id: int = Depends(get_current_user)):
    enforce_permission(user_id, "all")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO user_roles (user_id, role_id) VALUES (%s, %s)",
            (assign.user_id, assign.role_id),
        )
        conn.commit()
        return {"message": "Role assigned successfully"}
    except Exception:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Role assignment failed") from None
    finally:
        cursor.close()
        conn.close()


@router.get("/{user_id}/roles", response_model=list[RoleResponse])
def get_roles_of_user(user_id: int, _: int = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT u.id, u.username, r.name
            FROM users u
            JOIN user_roles ur ON u.id = ur.user_id
            JOIN roles r ON ur.role_id = r.id
            WHERE u.id = %s
            """,
            (user_id,),
        )
        rows = cursor.fetchall()
        return [
            RoleResponse(user_id=r[0], user_name=r[1], role=r[2]) for r in rows
        ]
    finally:
        cursor.close()
        conn.close()


@router.get("/{user_id}/permissions", response_model=PermissionsResponse)
def get_permissions_of_user(user_id: int, _: int = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT r.name
            FROM roles r
            JOIN user_roles ur ON r.id = ur.role_id
            WHERE ur.user_id = %s
            """,
            (user_id,),
        )
        role_names = [r[0] for r in cursor.fetchall()]

        permissions: list[str] = []
        for role in role_names:
            permissions.extend(get_permissions(role))

        return PermissionsResponse(user_id=user_id, permissions=sorted(set(permissions)))
    finally:
        cursor.close()
        conn.close()
