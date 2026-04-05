import psycopg2
from fastapi import HTTPException
from app.core.security import hash_password, verify_password, create_access_token
from app.core.database import get_db_connection



def register_user(username: str, email: str, password: str):
    conn = get_db_connection()
    cursor = conn.cursor()

    hashed_pwd = hash_password(password)

    try:
        cursor.execute(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, hashed_pwd)
        )
        conn.commit()

        return {"message": "User registered successfully"}

    except Exception as e:
        conn.rollback() 
        raise HTTPException(status_code=400, detail="User already exists")

    finally:
        cursor.close()
        conn.close()


def login_user(username: str, password: str):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, password FROM users WHERE username=%s",
        (username,)
    )
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if not result:
        raise HTTPException(status_code=401, detail="Invalid username")

    user_id, hashed_pwd = result

    if not verify_password(password, hashed_pwd):
        raise HTTPException(status_code=401, detail="Invalid password")

    token = create_access_token({"user_id": user_id})

    return {
        "access_token": token,
        "token_type": "bearer"
    }