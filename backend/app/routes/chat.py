from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone
from pymongo.errors import PyMongoError

from app.chat_schemas import ChatRequest
from app.security import get_current_user
from app.database import chat_collection
from app.services.gemini_service import (
    generate_chat_response
)


router = APIRouter(
    prefix="/api/chat",
    tags=["AI Chatbot"]
)


@router.post("/message")
def send_message(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user)
):

    try:
        reply = generate_chat_response(
            request.message
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI service temporarily unavailable"
        )

    chat_data = {
        "user_id": str(current_user["_id"]),
        "message": request.message,
        "response": reply,
        "created_at": datetime.now(timezone.utc)
    }

    try:
        inserted = chat_collection.insert_one(
            chat_data
        )

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    return {
        "chat_id": str(inserted.inserted_id),
        "message": request.message,
        "response": reply
    }


@router.get("/history")
def get_chat_history(
    current_user: dict = Depends(get_current_user)
):

    try:
        chats = list(
            chat_collection.find({
                "user_id": str(current_user["_id"])
            })
            .sort("created_at", -1)
            .limit(100)
        )

        for chat in chats:
            chat["_id"] = str(chat["_id"])

        return {
            "total": len(chats),
            "history": chats
        }

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )