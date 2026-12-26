
from fastapi import APIRouter, Depends
from datetime import datetime, timedelta, timezone

from app.database import (
    transactions_collection,
    reports_collection,
    chat_collection
)
from app.routes.auth import get_current_user

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


@router.get("/stats")
def get_dashboard_stats(
    current_user: dict = Depends(get_current_user)
):
    user_id = str(current_user["_id"])

    # Get user's transactions
    transactions = list(
        transactions_collection.find({"user_id": user_id})
    )

    total_transactions = len(transactions)

    genuine_transactions = sum(
        1 for t in transactions if t.get("prediction") == 0
    )

    fraud_transactions = sum(
        1 for t in transactions if t.get("prediction") == 1
    )

    fraud_rate = (
        round((fraud_transactions / total_transactions) * 100, 2)
        if total_transactions > 0 else 0
    )

    # Risk distribution
    risk_distribution = {
        "Low": 0,
        "Medium": 0,
        "High": 0
    }

    for transaction in transactions:
        risk = transaction.get("risk_level")

        if risk in risk_distribution:
            risk_distribution[risk] += 1

    # Reports and chats
    total_reports = reports_collection.count_documents(
        {"user_id": user_id}
    )

    total_chats = chat_collection.count_documents(
        {"user_id": user_id}
    )

    # Recent transactions
    recent_transactions = sorted(
        transactions,
        key=lambda t: t.get("created_at", datetime.min.replace(tzinfo=timezone.utc)),
        reverse=True
    )[:5]

    for transaction in recent_transactions:
        transaction["_id"] = str(transaction["_id"])

    return {
        "total_transactions": total_transactions,
        "genuine_transactions": genuine_transactions,
        "fraud_transactions": fraud_transactions,
        "fraud_rate": fraud_rate,
        "risk_distribution": risk_distribution,
        "total_reports": total_reports,
        "total_chats": total_chats,
        "recent_transactions": recent_transactions
    }
