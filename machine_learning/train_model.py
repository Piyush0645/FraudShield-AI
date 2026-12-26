import joblib
import pandas as pd
import json

from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.model_selection import train_test_split

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    confusion_matrix,
    classification_report
)

from preprocess import preprocess_data

BASE_DIR = Path(__file__).parent
MODEL_DIR = BASE_DIR / "saved_models"

MODEL_DIR.mkdir(exist_ok=True)

# 1. Load preprocessed data
X_train, X_test, y_train, y_test = preprocess_data()

# 2. Create validation dataset for model selection
X_fit, X_val, y_fit, y_val = train_test_split(
    X_train,
    y_train,
    test_size=0.2,
    random_state=42,
    stratify=y_train
)

# 3. Define machine learning models
models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=50,
        max_depth=15,
        class_weight="balanced",
        random_state=42,
        n_jobs=2
    )
}

results = []

best_model = None
best_model_name = None
best_score = -1

# 4. Train and compare models
for name, model in models.items():

    print(f"\nTraining {name}...")

    model.fit(X_fit, y_fit)

    # Validation predictions
    predictions = model.predict(X_val)
    probabilities = model.predict_proba(X_val)[:, 1]

    accuracy = accuracy_score(y_val, predictions)
    precision = precision_score(
        y_val, predictions, zero_division=0
    )
    recall = recall_score(
        y_val, predictions, zero_division=0
    )
    f1 = f1_score(
        y_val, predictions, zero_division=0
    )

    ap = average_precision_score(
        y_val, probabilities
    )

    print("Accuracy:", accuracy)
    print("Precision:", precision)
    print("Recall:", recall)
    print("F1 Score:", f1)
    print("Average Precision:", ap)

    results.append({
        "model": name,
        "accuracy": float(accuracy),
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "average_precision": float(ap)
    })

    # Select best model using validation AP
    if ap > best_score:
        best_score = ap
        best_model = model
        best_model_name = name

# 5. Retrain selected model on full training data
print("\nBest Model:", best_model_name)

best_model.fit(X_train, y_train)

# 6. Final evaluation on test data
y_pred = best_model.predict(X_test)
y_prob = best_model.predict_proba(X_test)[:, 1]

print("\nFinal Test Results:")

print(classification_report(
    y_test, y_pred, zero_division=0
))

print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))

test_metrics = {
    "model": best_model_name,
    "accuracy": float(accuracy_score(y_test, y_pred)),
    "precision": float(precision_score(
        y_test, y_pred, zero_division=0
    )),
    "recall": float(recall_score(
        y_test, y_pred, zero_division=0
    )),
    "f1_score": float(f1_score(
        y_test, y_pred, zero_division=0
    )),
    "average_precision": float(
        average_precision_score(y_test, y_prob)
    )
}

# 7. Save best model
joblib.dump(
    best_model,
    MODEL_DIR / "fraud_model.pkl"
)

# 8. Save evaluation metrics
with open(
    MODEL_DIR / "metrics.json", "w"
) as file:

    json.dump({
        "validation_results": results,
        "test_results": test_metrics
    }, file, indent=4)

# 9. Display model comparison
print("\nModel Comparison:")
print(pd.DataFrame(results))

print("\nModel saved successfully!")
print("Training completed!")