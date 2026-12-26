from app.services.gemini_service import (
    generate_fraud_analysis
)

transaction = {
    "Amount": 25000
}

prediction = {
    "status": "Fraudulent",
    "risk_score": 95.6,
    "risk_level": "High"
}

try:
    report = generate_fraud_analysis(
        transaction,
        prediction
    )

    print("Gemini AI Working Successfully!")
    print()
    print(report)

except Exception as e:
    print("AI Error:", e)