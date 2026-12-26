import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.compose import ColumnTransformer
import joblib

BASE_DIR = Path(__file__).parent


def preprocess_data():

    # 1. Load dataset
    df = pd.read_csv(BASE_DIR / "dataset" / "creditcard.csv")

    print("Original shape:", df.shape)

    # 2. Remove duplicate records
    df = df.drop_duplicates()

    # 3. Remove missing values
    df = df.dropna()

    print("Cleaned shape:", df.shape)

    # 4. Separate features and target
    X = df.drop("Class", axis=1)
    y = df["Class"]

    # 5. Split dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    # 6. Scale Amount and Time
    preprocessor = ColumnTransformer(
        transformers=[
            ("scaler", StandardScaler(), ["Amount", "Time"])
        ],
        remainder="passthrough"
    )

    X_train = preprocessor.fit_transform(X_train)
    X_test = preprocessor.transform(X_test)

    # 7. Save preprocessor
    model_dir = BASE_DIR / "saved_models"
    model_dir.mkdir(exist_ok=True)

    joblib.dump(
        preprocessor,
        model_dir / "preprocessor.pkl"
    )

    # 8. Display results
    print("Training data:", X_train.shape)
    print("Testing data:", X_test.shape)

    print("\nTraining class distribution:")
    print(y_train.value_counts())

    print("\nTesting class distribution:")
    print(y_test.value_counts())

    print("\nPreprocessing completed successfully!")

    return X_train, X_test, y_train, y_test


if __name__ == "__main__":
    preprocess_data()