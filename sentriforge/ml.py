from functools import lru_cache
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score, confusion_matrix
from .simulator import dataset, FEATURES, LIMITS, violations

@lru_cache(maxsize=1)
def trained_model():
    x,y = dataset(1800, 11)
    return RandomForestClassifier(n_estimators=80, max_depth=8, random_state=11, n_jobs=1, class_weight='balanced').fit(x,y)

def detect(reading):
    x = [list(reading.model_dump().values())]
    model = trained_model()
    return {'prediction': 'anomaly' if model.predict(x)[0] else 'normal', 'anomaly_probability': round(float(model.predict_proba(x)[0,1]),4), 'threshold_violations': violations(reading), 'model':'RandomForestClassifier', 'data_origin':'synthetic simulation'}

def score(y, p):
    return {'accuracy':round(accuracy_score(y,p),4), 'precision':round(precision_score(y,p,zero_division=0),4), 'recall':round(recall_score(y,p,zero_division=0),4), 'f1':round(f1_score(y,p,zero_division=0),4), 'confusion_matrix':confusion_matrix(y,p,labels=[0,1]).tolist()}

@lru_cache(maxsize=1)
def evaluate():
    x,y = dataset(600, 991)
    baseline = (x > np.array([LIMITS[k] for k in FEATURES])).any(axis=1).astype(int)
    return {'training_samples':1800,'held_out_samples':600,'dataset':'synthetic, independently seeded; not real industrial validation','random_forest':score(y,trained_model().predict(x)), 'threshold_baseline':score(y,baseline)}
