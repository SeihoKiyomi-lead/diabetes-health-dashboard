"""Utilitas pelatihan dan evaluasi model edukatif."""
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from sklearn.model_selection import train_test_split

FEATURES = [
    "HighBP", "HighChol", "BMI", "Smoker", "Stroke", "HeartDiseaseorAttack",
    "PhysActivity", "Fruits", "Veggies", "HvyAlcoholConsump", "AnyHealthcare",
    "NoDocbcCost", "GenHlth", "MentHlth", "PhysHlth", "DiffWalk", "Sex", "Age",
    "Education", "Income", "CholCheck",
]


def train_random_forest(data: pd.DataFrame, sample_size: int, n_estimators: int, test_size: float):
    sample = data.sample(min(sample_size, len(data)), random_state=42)
    X, y = sample[FEATURES], sample["Diabetes_binary"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, stratify=y
    )
    model = RandomForestClassifier(
        n_estimators=n_estimators, max_depth=16, min_samples_leaf=2,
        class_weight="balanced_subsample", random_state=42, n_jobs=-1,
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    prob = model.predict_proba(X_test)[:, 1]
    metrics = {
        "accuracy": accuracy_score(y_test, pred),
        "precision": precision_score(y_test, pred, zero_division=0),
        "recall": recall_score(y_test, pred, zero_division=0),
        "f1": f1_score(y_test, pred, zero_division=0),
        "roc_auc": roc_auc_score(y_test, prob),
        "matrix": confusion_matrix(y_test, pred),
        "features": pd.DataFrame({"Fitur": FEATURES, "Importance": model.feature_importances_}).sort_values("Importance", ascending=False),
        "train_rows": len(X_train), "test_rows": len(X_test),
    }
    return metrics
