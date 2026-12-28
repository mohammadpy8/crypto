import numpy as np
from sklearn import metrics as m


def scores(frame, task):
    y, p = frame.actual, frame.pred
    if task == "regression":
        return dict(
            MAE=m.mean_absolute_error(y, p),
            MSE=m.mean_squared_error(y, p),
            RMSE=m.root_mean_squared_error(y, p),
            R2=m.r2_score(y, p),
            MAPE=100 * m.mean_absolute_percentage_error(y, p),
        )
    tn, fp, fn, tp = m.confusion_matrix(y, p, labels=[0, 1]).ravel()
    return dict(
        Accuracy=m.accuracy_score(y, p),
        Balanced=m.balanced_accuracy_score(y, p),
        F1=m.f1_score(y, p, zero_division=0),
        Precision=m.precision_score(y, p, zero_division=0),
        Recall=m.recall_score(y, p, zero_division=0),
        AUC=m.roc_auc_score(y, frame.score),
        TN=tn,
        FP=fp,
        FN=fn,
        TP=tp,
    )
