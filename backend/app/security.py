import jwt

from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from fastapi.security import HTTPAuthorizationCredentials

from bson import ObjectId
from bson.errors import InvalidId

from app.config import (
    JWT_SECRET,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

from app.database import users_collection


password_hash = PasswordHash.recommended()

bearer_scheme = HTTPBearer(auto_error=False)


# Hash password
def hash_password(password: str):
    return password_hash.hash(password)


# Verify password
def verify_password(password: str, hashed_password: str):
    return password_hash.verify(
        password,
        hashed_password
    )


# Generate JWT token
def create_access_token(data: dict):

    payload = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload.update({"exp": expire})

    return jwt.encode(
        payload,
        JWT_SECRET,
        algorithm=JWT_ALGORITHM
    )


# Verify JWT and get current user
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    )
):

    auth_error = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise auth_error

    try:

        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
            options={"require": ["exp", "sub"]}
        )

        user_id = payload.get("sub")

        if not user_id:
            raise auth_error

        object_id = ObjectId(user_id)

    except (jwt.InvalidTokenError, InvalidId, TypeError):
        raise auth_error

    user = users_collection.find_one({
        "_id": object_id
    })

    if not user:
        raise auth_error

    return user