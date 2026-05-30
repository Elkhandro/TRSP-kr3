
import secrets

from fastapi import Depends, FastAPI, HTTPException, Request, status
from passlib.context import CryptContext
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from jwt_utils import create_access_token, get_current_user
from models import TokenResponse, User, UserInDB


limiter = Limiter(key_func=get_remote_address)

app = FastAPI(title="Задание 6.5 — JWT + Register + Rate Limiter")


app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

fake_users_db: dict[str, UserInDB] = {}


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


@app.post("/register", status_code=status.HTTP_201_CREATED)
@limiter.limit("1/minute")
def register(request: Request, user: User):
 
    
    for existing_username in fake_users_db:
        if secrets.compare_digest(existing_username, user.username):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already exists",
            )

    hashed = get_password_hash(user.password)
    fake_users_db[user.username] = UserInDB(
        username=user.username,
        hashed_password=hashed,
    )
    return {"message": "New user created"}


@app.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
def login(request: Request, user: User):
    
    found_user = None
    for db_username, db_user in fake_users_db.items():
        if secrets.compare_digest(db_username, user.username):
            found_user = db_user
            break

    if found_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if not verify_password(user.password, found_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization failed",
        )

    token = create_access_token(username=found_user.username)
    return TokenResponse(access_token=token)


@app.get("/protected_resource")
def protected_resource(username: str = Depends(get_current_user)):

    return {"message": "Access granted", "user": username}
