
from pathlib import Path

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


# =====================================================
# FILE PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "career_dataset.csv"
MODEL_PATH = BASE_DIR / "career_model.pkl"


# =====================================================
# FEATURES AND TARGET
# =====================================================

FEATURES = [
    "Python",
    "SQL",
    "DSA",
    "Machine Learning",
    "Problem Solving"
]

TARGET = "Career"


# =====================================================
# TRAIN MODEL
# =====================================================

def train_model():

    print("Loading career dataset...")

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    data = pd.read_csv(DATASET_PATH)

    required_columns = FEATURES + [TARGET]

    missing = [
        column
        for column in required_columns
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing dataset columns: {missing}"
        )

    if data[required_columns].isnull().any().any():
        raise ValueError(
            "Dataset contains missing values."
        )

    if not data[TARGET].map(
        lambda value: isinstance(value, str)
        and bool(value.strip())
    ).all():
        raise ValueError(
            "Every row must have a career label."
        )

    if len(data) < 8 or data[TARGET].nunique() < 2:
        raise ValueError(
            "Add more rows and at least two career categories."
        )

    X = data[FEATURES]
    y = data[TARGET]

    print(f"Dataset rows: {len(data)}")
    print(f"Career categories: {y.nunique()}")


    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.5,
        random_state=42,
        stratify=y
    )


    # Create the Random Forest classifier.
    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight="balanced"
    )

    print("\nTraining the model...")

    model.fit(X_train, y_train)

    # Evaluate on the held-out test set.
    predictions = model.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    print("\nTest accuracy on this prototype dataset:")
    print(f"{accuracy * 100:.2f}%")

    print("\nClassification report:")
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    # Save the trained model.
    joblib.dump(model, MODEL_PATH)

    print(f"\nModel saved to: {MODEL_PATH}")

    print(
        "\nIMPORTANT: This dataset contains illustrative "
        "examples, not real student data. The test score "
        "does not demonstrate real-world career accuracy."
    )


if __name__ == "__main__":
    train_model()
