from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import BaseModel

from app.core.config import Settings, get_settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

DEMO_USERS: dict[str, dict[str, str]] = {
    "admin@example.com": {"password": "admin123", "role": "admin"},
    "manager@example.com": {"password": "manager123", "role": "manager"},
    "viewer@example.com": {"password": "viewer123", "role": "viewer"},
}


class TokenPayload(BaseModel):
    sub: str
    role: str
    exp: int


def authenticate_user(username: str, password: str) -> dict[str, str] | None:
    user = DEMO_USERS.get(username)
    if user is None:
        return None
    if user["password"] != password:
        return None
    return {"username": username, "role": user["role"]}


def create_access_token(*, subject: str, role: str, settings: Settings) -> str:
    now = datetime.now(timezone.utc)
    expire_at = now + timedelta(minutes=settings.jwt_expires_minutes)
    payload = {
        "sub": subject,
        "role": role,
        "exp": int(expire_at.timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_access_token(token: str, settings: Settings) -> TokenPayload:
    try:
        decoded: dict[str, Any] = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
        return TokenPayload.model_validate(decoded)
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token",
        ) from exc


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TokenPayload:
    return decode_access_token(token, settings)


def require_roles(*allowed_roles: str) -> Callable[[TokenPayload], TokenPayload]:
    def dependency(
        user: Annotated[TokenPayload, Depends(get_current_user)],
    ) -> TokenPayload:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient role. Allowed: {', '.join(allowed_roles)}",
            )
        return user

    return dependency
