from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status

from database import create_tables, get_db_connection
from models import TodoCreate, TodoResponse, TodoUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(title="Задание 8.2 — CRUD Todo + SQLite", lifespan=lifespan)


def row_to_todo(row) -> TodoResponse:

    return TodoResponse(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
    )

@app.post("/todos", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate):

    conn = get_db_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)",
            (todo.title, todo.description, 0),  # 0 = False
        )
        conn.commit()
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (new_id,)).fetchone()
        return row_to_todo(row)
    finally:
        conn.close()

@app.get("/todos/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int):

    conn = get_db_connection()
    try:
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    finally:
        conn.close()

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id={todo_id} not found",
        )
    return row_to_todo(row)


@app.get("/todos", response_model=list[TodoResponse])
def get_all_todos():
    """Возвращает список всех задач."""
    conn = get_db_connection()
    try:
        rows = conn.execute("SELECT * FROM todos").fetchall()
    finally:
        conn.close()
    return [row_to_todo(r) for r in rows]


@app.put("/todos/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, todo: TodoUpdate):
    """
    Обновляет задачу по ID.
    Принимает: {"title": "...", "description": "...", "completed": true/false}
    Если задача не найдена — 404.
    """
    conn = get_db_connection()
    try:
        # Проверяем, существует ли задача
        existing = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()

        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Todo with id={todo_id} not found",
            )

        # Обновляем запись
        conn.execute(
            "UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?",
            (todo.title, todo.description, int(todo.completed), todo_id),
        )
        conn.commit()

        # Возвращаем обновлённую запись
        updated = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        return row_to_todo(updated)
    finally:
        conn.close()


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):

    conn = get_db_connection()
    try:
        existing = conn.execute(
            "SELECT id FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()

        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Todo with id={todo_id} not found",
            )

        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        conn.commit()
    finally:
        conn.close()

    return {"message": f"Todo {todo_id} successfully deleted"}
