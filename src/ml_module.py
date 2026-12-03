import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

FEATURES = ["tipo", "categoria", "sucursal", "metodo_pago", "monto", "costo_operativo", "mes"]
TARGET = "riesgo_financiero"
MODEL_PATH = "models/best_model.pkl"


def train_and_select_model(df: pd.DataFrame, model_path: str = MODEL_PATH):
    """Entrena 3 modelos, los compara y guarda automáticamente el mejor."""
    X = df[FEATURES]
    y = df[TARGET].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    cat_cols = ["tipo", "categoria", "sucursal", "metodo_pago"]
    num_cols = ["monto", "costo_operativo", "mes"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ]
    )

    algorithms = {
        "Regresión Logística": LogisticRegression(max_iter=1000, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
        "Gradient Boosting": GradientBoostingClassifier(random_state=42),
    }

    results = []
    best_model = None
    best_name = ""
    best_f1 = -1.0

    for name, clf in algorithms.items():
        pipe = Pipeline(steps=[("preprocessor", preprocessor), ("classifier", clf)])
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)

        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)

        results.append(
            {
                "Algoritmo": name,
                "Accuracy": round(acc, 4),
                "Precision": round(prec, 4),
                "Recall": round(rec, 4),
                "F1-Score": round(f1, 4),
            }
        )

        if f1 > best_f1:
            best_f1 = f1
            best_model = pipe
            best_name = name

    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(best_model, model_path)

    results_df = pd.DataFrame(results).sort_values(by="F1-Score", ascending=False).reset_index(drop=True)
    return results_df, best_name


def predict_single(input_data: dict, model_path: str = MODEL_PATH):
    """Carga el modelo guardado y realiza una predicción real para un nuevo registro."""
    if not os.path.exists(model_path):
        raise FileNotFoundError("No se encontró el modelo entrenado. Entrena el modelo primero.")
    model = joblib.load(model_path)
    df_input = pd.DataFrame([input_data])[FEATURES]
    pred = int(model.predict(df_input)[0])
    proba = float(model.predict_proba(df_input)[0][1]) if hasattr(model, "predict_proba") else None
    return pred, proba
