
import sqlite3

DATABASE_NAME = "users.db"


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():

    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    NOT NULL,
            password TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    print("Таблица 'users' создана (или уже существовала).")


# При запуске этого файла напрямую — создаём таблицу
if __name__ == "__main__":
    create_tables()
