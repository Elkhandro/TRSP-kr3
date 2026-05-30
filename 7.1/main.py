
import secrets

from fastapi import Depends, FastAPI, HTTPException, status
from passlib.context import CryptContext

from jwt_utils import create_access_token
from models import Permission, Role, TokenResponse, User, UserInDB
from rbac import require_permission, require_role

app = FastAPI(title="Задание 7.1 — RBAC")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
fake_users_db: dict[str, UserInDB] = {}

def _add_user(username: str, password: str, role: Role):
    fake_users_db[username] = UserInDB(
        username=username,
        hashed_password=pwd_context.hash(password),
        role=role,
    )

_add_user("admin_user", "adminpass", Role.ADMIN)
_add_user("regular_user", "userpass", Role.USER)
_add_user("guest_user", "guestpass", Role.GUEST)

@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: User):

    for existing in fake_users_db:
        if secrets.compare_digest(existing, user.username):
            raise HTTPException(status_code=409, detail="User already exists")

    hashed = pwd_context.hash(user.password)
    fake_users_db[user.username] = UserInDB(
        username=user.username,
        hashed_password=hashed,
        role=user.role,
    )
    return {"message": f"User '{user.username}' registered with role '{user.role}'"}


@app.post("/login", response_model=TokenResponse)
def login(user: User):

    found = None
    for db_username, db_user in fake_users_db.items():
        if secrets.compare_digest(db_username, user.username):
            found = db_user
            break

    if not found:
        raise HTTPException(status_code=404, detail="User not found")

    if not pwd_context.verify(user.password, found.hashed_password):
        raise HTTPException(status_code=401, detail="Authorization failed")

    token = create_access_token(username=found.username, role=found.role)
    return TokenResponse(access_token=token)

@app.get("/public")
def public_resource(payload: dict = Depends(require_permission(Permission.READ))):
    return {"message": "Public data", "your_role": payload.get("role")}


@app.get("/protected_resource")
def protected_resource(
    payload: dict = Depends(require_role(Role.ADMIN, Role.USER))
):
    return {"message": "Access granted", "user": payload["sub"], "role": payload["role"]}

@app.post("/resource")
def create_resource(payload: dict = Depends(require_permission(Permission.CREATE))):
    return {"message": "Resource created", "by": payload["sub"]}


@app.put("/resource/{resource_id}")
def update_resource(
    resource_id: int,
    payload: dict = Depends(require_permission(Permission.UPDATE)),
):
    return {"message": f"Resource {resource_id} updated", "by": payload["sub"]}


@app.delete("/resource/{resource_id}")
def delete_resource(
    resource_id: int,
    payload: dict = Depends(require_role(Role.ADMIN)),
):
    return {"message": f"Resource {resource_id} deleted", "by": payload["sub"]}
