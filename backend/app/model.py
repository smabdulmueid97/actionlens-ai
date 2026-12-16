"""Utterance classifier: decision / action / question / info.

TF-IDF (word 1-2 grams) + Logistic Regression, trained on the labelled
utterances in ``backend/data/labelled.jsonl``. The trained pipeline is saved
with joblib next to this module; when the file is missing the model is
trained in-process from the dataset, so the API works from a bare checkout.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

CLASSES = ["decision", "action", "question", "info"]
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "labelled.jsonl"
MODEL_PATH = Path(__file__).resolve().parent / "model.joblib"

_model: Pipeline | None = None


def load_labelled() -> tuple[list[str], list[str]]:
    texts, labels = [], []
    with open(DATA_PATH, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            texts.append(row["text"])
            labels.append(row["class"])
    return texts, labels


def build_pipeline() -> Pipeline:
    return Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    min_df=1,
                    sublinear_tf=True,
                    lowercase=True,
                ),
            ),
            (
                "clf",
                LogisticRegression(
                    alpha=0.25,
                    class_weight="balanced",
                    max_iter=2000,
                ),
            ),
        ]
    )


def train(save: bool = True) -> Pipeline:
    texts, labels = load_labelled()
    model = build_pipeline()
    model.fit(texts, labels)
    if save:
        joblib.dump(model, MODEL_PATH)
    return model


def get_model() -> Pipeline:
    global _model
    if _model is not None:
        return _model
    if os.path.exists(MODEL_PATH):
        _model = joblib.load(MODEL_PATH)
    else:
        _model = train(save=False)
    return _model


def predict(texts: list[str]) -> list[dict]:
    """Classify each text. Returns {label, confidence, probs} per text."""
    model = get_model()
    proba = model.predict_proba(texts)
    labels = list(model.classes_)
    out = []
    for row in proba:
        best = int(row.argmax())
        out.append(
            {
                "label": labels[best],
                "confidence": round(float(row[best]), 4),
                "probs": {
                    labels[i]: round(float(row[i]), 4) for i in range(len(labels))
                },
            }
        )
    return out


def predict_one(text: str) -> dict:
    return predict([text])[0]
