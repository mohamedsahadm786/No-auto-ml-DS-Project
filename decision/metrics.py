from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    f1_score
)

def multiclass_metrics(y_true, y_pred):
    return {
        "confusion_matrix": confusion_matrix(y_true, y_pred),
        "macro_f1": f1_score(y_true, y_pred, average="macro"),
        "classification_report": classification_report(y_true, y_pred)
    }
