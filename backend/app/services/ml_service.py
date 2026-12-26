
import joblib
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# PROJECT PATH
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[3]

MODEL_DIR = BASE_DIR / "machine_learning" / "saved_models"


# --------------------------------------------------
# LOAD TRAINED MODEL
# --------------------------------------------------

model_path = MODEL_DIR / "fraud_model.pkl"
preprocessor_path = MODEL_DIR / "preprocessor.pkl"

model = joblib.load(model_path)
preprocessor = joblib.load(preprocessor_path)


# --------------------------------------------------
# FRAUD PREDICTION FUNCTION
# --------------------------------------------------

def predict_fraud(transaction):

    # Convert transaction dictionary into DataFrame
    df = pd.DataFrame([transaction])

    # Maintain the exact feature order used during training
    feature_names = list(preprocessor.feature_names_in_)

    df = df[feature_names]

    # Apply preprocessing
    processed_data = preprocessor.transform(df)

    # Generate prediction
    prediction = int(model.predict(processed_data)[0])

    # Get fraud probability using the actual class label
    if not hasattr(model, "predict_proba"):
        raise RuntimeError(
            "The trained model does not support probability prediction."
        )

    classes = list(model.classes_)

    if 1 not in classes:
        raise RuntimeError(
            "Fraud class 1 was not found in the trained model."
        )

    fraud_index = classes.index(1)

    probability = float(
        model.predict_proba(processed_data)[0][fraud_index]
    )

    # Calculate risk score
    risk_score = round(probability * 100, 2)

    # Determine risk level
    if probability >= 0.75:
        risk_level = "High"

    elif probability >= 0.50:
        risk_level = "Medium"

    else:
        risk_level = "Low"

    # Return prediction result
    return {
        "prediction": prediction,
        "status": "Fraudulent" if prediction == 1 else "Genuine",
        "risk_score": risk_score,
        "risk_level": risk_level
    }
