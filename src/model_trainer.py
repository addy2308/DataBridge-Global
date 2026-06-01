import joblib
import os
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "crisis_model.pkl")
METRICS_PATH = os.path.join(MODEL_DIR, "metrics.json")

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
    precision_scores = []
    recall_scores = []
    f1_scores = []
    
    for train_idx, test_idx in tscv.split(X):
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        acc_scores.append(accuracy_score(y_test, y_pred))
        precision_scores.append(precision_score(y_test, y_pred, zero_division=0))
        recall_scores.append(recall_score(y_test, y_pred, zero_division=0))
        f1_scores.append(f1_score(y_test, y_pred, zero_division=0))
    
    final_model = RandomForestClassifier(n_estimators=100, random_state=42)
    final_model.fit(X, y)
    
    metrics = {
        'accuracy': np.mean(acc_scores),
        'precision': np.mean(precision_scores),
        'recall': np.mean(recall_scores),
        'f1': np.mean(f1_scores)
    }
    print(f"Model trained. Average metrics: {metrics}")
    
    if save_model:
        ensure_dir(MODEL_DIR)
        joblib.dump(final_model, MODEL_PATH)
        with open(METRICS_PATH, 'w') as f:
            json.dump(metrics, f, indent=2)
        print(f"Model saved to {MODEL_PATH}")
        print(f"Metrics saved to {METRICS_PATH}")
    return final_model, metrics

def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None

def load_metrics():
    if os.path.exists(METRICS_PATH):
        with open(METRICS_PATH, 'r') as f:
            return json.load(f)
    return None

def save_model(model):
    ensure_dir(MODEL_DIR)
    joblib.dump(model, MODEL_PATH)