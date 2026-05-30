from fastapi import Depends, FastAPI, HTTPException, status

from auth import auth_user, fake_users_db, get_password_hash
from models import User, UserInDB

app = FastAPI(title="Задание 6.2 — Hashed Passwords + Register/Login")

@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: User):
   
    if user.username in fake_users_db:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists",
        )

    hashed = get_password_hash(user.password)

    user_in_db = UserInDB(username=user.username, hashed_password=hashed)
    fake_users_db[user.username] = user_in_db

    return {"message": f"User '{user.username}' successfully registered"}



@app.get("/login")
def login(current_user: UserInDB = Depends(auth_user)):
    return {"message": f"Welcome, {current_user.username}!"}
