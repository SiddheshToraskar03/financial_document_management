from fastapi import APIRouter, Depends, HTTPException

from app.core.database import get_db_connection
from app.rbac import enforce_permission
from app.schemas.role_schema import AssignRole, RoleCreate
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/roles", tags=["Roles"])


@router.post("/create")
def create_role(role: RoleCreate, user_id: int = Depends(get_current_user)):
    enforce_permission(user_id, "all")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO roles (name) VALUES (%s) RETURNING id, name",
            (role.name,),
        )
        row = cursor.fetchone()
        conn.commit()
        if not row:
            raise HTTPException(status_code=400, detail="Role creation failed")
        role_id, name = row
        return {"role_id": role_id, "role_name": name}
    except HTTPException:
        conn.rollback()
        raise
    except Exception:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Role creation failed") from None
    finally:
        cursor.close()
        conn.close()
