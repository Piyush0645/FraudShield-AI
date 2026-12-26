from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from app.database import (
    transactions_collection,
    reports_collection
)

from app.security import get_current_user
from app.services.gemini_service import (
    generate_fraud_analysis
)


router = APIRouter(
    prefix="/api/ai",
    tags=["Artificial Intelligence"]
)


@router.post("/report/{transaction_id}")
def create_report(
    transaction_id: str,
    current_user: dict = Depends(get_current_user)
):

    try:
        object_id = ObjectId(transaction_id)

    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid transaction ID"
        )

    transaction = transactions_collection.find_one({
        "_id": object_id,
        "user_id": str(current_user["_id"])
    })

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    try:
        report = generate_fraud_analysis(
            transaction["transaction"],
            transaction
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI report generation failed"
        )

    report_data = {
        "user_id": str(current_user["_id"]),
        "transaction_id": transaction_id,
        "report": report,
        "risk_score": transaction["risk_score"],
        "risk_level": transaction["risk_level"],
        "created_at": datetime.now(timezone.utc)
    }

    inserted = reports_collection.insert_one(
        report_data
    )

    return {
        "report_id": str(inserted.inserted_id),
        "transaction_id": transaction_id,
        "report": report
    }


@router.get("/reports")
def get_reports(
    current_user: dict = Depends(get_current_user)
):

    reports = list(
        reports_collection.find({
            "user_id": str(current_user["_id"])
        })
        .sort("created_at", -1)
        .limit(100)
    )

    for report in reports:
        report["_id"] = str(report["_id"])

    return {
        "total": len(reports),
        "reports": reports
    }