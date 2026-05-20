import joblib
import os
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import accuracy_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "crisis_model.pkl")

def ensure_dir(path):
    if os.path.exists(path):
        if os.path.isfile(path):
            os.remove(path)
            os.makedirs(path, exist_ok=True)
    else:
        os.makedirs(path, exist_ok=True)

def train_model(X, y, save_model=True):
    tscv = TimeSeriesSplit(n_splits=3)
    acc_scores = []
    for train_idx, test_idx in tscv.split(X):
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        acc_scores.append(accuracy_score(y_test, model.predict(X_test)))
    
    final_model = RandomForestClassifier(n_estimators=100, random_state=42)
    final_model.fit(X, y)
    print(f"Model trained. Avg accuracy: {np.mean(acc_scores):.2f}")
    
    if save_model:
        ensure_dir(MODEL_DIR)
        joblib.dump(final_model, MODEL_PATH)
        print(f"Model saved to {MODEL_PATH}")
    return final_model

def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None