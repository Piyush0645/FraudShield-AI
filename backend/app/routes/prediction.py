from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timezone
from pymongo.errors import PyMongoError

from app.schemas import Transaction
from app.services.ml_service import predict_fraud
from app.database import transactions_collection
from app.security import get_current_user


router = APIRouter(
    prefix="/api",
    tags=["Fraud Prediction"]
)


@router.post("/predict")
def predict_transaction(
    transaction: Transaction,
    current_user: dict = Depends(get_current_user)
):

    transaction_data = transaction.model_dump()

    result = predict_fraud(transaction_data)

    record = {
        "user_id": str(current_user["_id"]),
        "transaction": transaction_data,
        "prediction": result["prediction"],
        "status": result["status"],
        "risk_score": result["risk_score"],
        "risk_level": result["risk_level"],
        "created_at": datetime.now(timezone.utc)
    }

    try:

        inserted = transactions_collection.insert_one(
            record
        )

    except PyMongoError:

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    return {
        "transaction_id": str(inserted.inserted_id),
        **result
    }


@router.get("/transactions")
def get_transactions(
    current_user: dict = Depends(get_current_user)
):

    try:

        records = list(
            transactions_collection.find({
                "user_id": str(current_user["_id"])
            })
            .sort("created_at", -1)
            .limit(100)
        )

        for record in records:
            record["_id"] = str(record["_id"])

        return {
            "total": len(records),
            "transactions": records
        }

    except PyMongoError:

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )