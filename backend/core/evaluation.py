from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score
)
import numpy as np


def evaluate(model, X_test, y_test):
    pred  = model.predict(X_test)
    auc = None
    confidence = 0.0
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X_test)
        confidence = float(np.max(proba, axis=1).mean())
        labels = np.unique(y_test)
        if len(labels) >= 2 and np.array_equal(labels, model.classes_):
            if len(labels) == 2:
                auc = float(roc_auc_score(y_test, proba[:, 1]))
            else:
                auc = float(roc_auc_score(y_test, proba, labels=labels,
                                          multi_class="ovr", average="macro"))

    return {
        "accuracy":   accuracy_score(y_test, pred),
        "precision":  precision_score(y_test, pred, average='macro', zero_division=0),
        "recall":     recall_score(y_test, pred, average='macro', zero_division=0),
        "f1":         f1_score(y_test, pred, average='macro', zero_division=0),
        "roc_auc":    auc,
        "confidence": confidence,
    }
