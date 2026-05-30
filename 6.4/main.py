
import random
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from models import LoginRequest, TokenResponse

app = FastAPI(title="Задание 6.4 — JWT Auth")


SECRET_KEY = "super-secret-key-change-in-production"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 30

bearer_scheme = HTTPBearer()


def authenticate_user(username: str, password: str) -> bool:
   
    FAKE_USERS = {"john_doe": "securepassword123", "alice": "qwerty"}
    return FAKE_USERS.get(username) == password


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Создаёт JWT-токен.

    data — полезная нагрузка (payload), например {"sub": "username"}
    expires_delta — время жизни токена

    JWT состоит из трёх частей: header.payload.signature
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    )

    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
  
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    
    token = credentials.credentials
    payload = decode_access_token(token)
    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    return username


@app.post("/login", response_model=TokenResponse)
def login(request: LoginRequest):
   
    if not authenticate_user(request.username, request.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    token = create_access_token(
        data={"sub": request.username},
        expires_delta=timedelta(minutes=TOKEN_EXPIRE_MINUTES),
    )
    return TokenResponse(access_token=token)


@app.get("/protected_resource")
def protected_resource(username: str = Depends(get_current_user)):
    
    return {"message": "Access granted", "user": username}
