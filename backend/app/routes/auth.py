from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timezone
from pymongo.errors import DuplicateKeyError

from app.auth_schemas import (
    UserRegister,
    UserLogin,
    TokenResponse
)

from app.database import users_collection

from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


# User Registration
@router.post("/register", status_code=201)
def register(user: UserRegister):

    email = user.email.lower()

    existing_user = users_collection.find_one({
        "email": email
    })

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    new_user = {
        "name": user.name,
        "email": email,
        "password": hash_password(user.password),
        "created_at": datetime.now(timezone.utc)
    }

    try:
        users_collection.insert_one(new_user)

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return {
        "message": "Registration successful"
    }


# User Login
@router.post("/login", response_model=TokenResponse)
def login(user: UserLogin):

    existing_user = users_collection.find_one({
        "email": user.email.lower()
    })

    if not existing_user or not verify_password(
        user.password,
        existing_user["password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token({
        "sub": str(existing_user["_id"])
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# Current User Profile
@router.get("/me")
def get_profile(
    current_user: dict = Depends(get_current_user)
):

    return {
        "id": str(current_user["_id"]),
        "name": current_user["name"],
        "email": current_user["email"]
    }