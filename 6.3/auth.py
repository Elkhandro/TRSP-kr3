
import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from passlib.context import CryptContext

from models import UserInDB


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

security = HTTPBasic()

fake_users_db: dict[str, UserInDB] = {}


def get_password_hash(password: str) -> str:
    """Хешируем пароль через Bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяем, соответствует ли открытый пароль хешу."""
    return pwd_context.verify(plain_password, hashed_password)


def auth_user(credentials: HTTPBasicCredentials = Depends(security)) -> UserInDB:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password",
       
        headers={"WWW-Authenticate": "Basic"},
    )

   
    found_user = None
    for db_username, user in fake_users_db.items():
        if secrets.compare_digest(db_username, credentials.username):
            found_user = user
            break

    if found_user is None:
        raise credentials_exception

    # Проверяем пароль через bcrypt
    if not verify_password(credentials.password, found_user.hashed_password):
        raise credentials_exception

    return found_user
