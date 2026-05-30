from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

from database import create_tables, get_db_connection

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield  


app = FastAPI(title="Задание 8.1 — SQLite Register", lifespan=lifespan)


class User(BaseModel):
    username: str
    password: str


@app.post("/register")
def register(user: User):
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (user.username, user.password),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}",
        )
    finally:
        conn.close()

    return {"message": "User registered successfully!"}


@app.get("/users")
def get_users():
    conn = get_db_connection()
    rows = conn.execute("SELECT id, username FROM users").fetchall()
    conn.close()
    return [{"id": row["id"], "username": row["username"]} for row in rows]
