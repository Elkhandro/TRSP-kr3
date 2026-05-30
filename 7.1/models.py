
from enum import Enum

from pydantic import BaseModel


class Role(str, Enum):
    """Роли пользователей."""
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"


class Permission(str, Enum):
    """Разрешения (операции)."""
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"


# Таблица разрешений для каждой роли
ROLE_PERMISSIONS: dict[Role, list[Permission]] = {
    Role.ADMIN: [Permission.CREATE, Permission.READ, Permission.UPDATE, Permission.DELETE],
    Role.USER:  [Permission.READ, Permission.UPDATE],
    Role.GUEST: [Permission.READ],
}


class UserBase(BaseModel):
    username: str


class User(UserBase):
    password: str
    role: Role = Role.GUEST  # По умолчанию — гость


class UserInDB(UserBase):
    hashed_password: str
    role: Role


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
