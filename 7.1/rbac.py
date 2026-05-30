
from fastapi import Depends, HTTPException, status

from jwt_utils import get_current_user_payload
from models import Permission, Role, ROLE_PERMISSIONS


def require_role(*allowed_roles: Role):
    def _check(payload: dict = Depends(get_current_user_payload)):
        role_str = payload.get("role")
        try:
            role = Role(role_str)
        except ValueError:
            raise HTTPException(status_code=403, detail="Invalid role in token")

        if role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[r.value for r in allowed_roles]}",
            )
        return payload

    return _check


def require_permission(permission: Permission):
    
    def _check(payload: dict = Depends(get_current_user_payload)):
        role_str = payload.get("role")
        try:
            role = Role(role_str)
        except ValueError:
            raise HTTPException(status_code=403, detail="Invalid role in token")

        if permission not in ROLE_PERMISSIONS.get(role, []):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission.value}' required. Your role: '{role.value}'",
            )
        return payload

    return _check
