"""Train the ActionLens models.

    python -m backend.scripts.train            # sklearn only
    python -m backend.scripts.train --torch    # also the PyTorch MLP

Prints 5-fold cross-validated accuracy and macro F1 for the sklearn
pipeline, then saves ``backend/app/model.joblib`` (and ``torch_model.pt``
with --torch).
"""

from __future__ import annotations

import argparse

import numpy as np
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from backend.app import model as sk_model
from backend.app import torch_model


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--torch", action="store_true", help="also train the PyTorch MLP")
    args = parser.parse_args()

    texts, labels = sk_model.load_labelled()
    print(f"Labelled utterances: {len(texts)}")

    pipe = sk_model.build_pipeline()
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    preds = cross_val_predict(pipe, texts, labels, cv=cv)
    acc = accuracy_score(labels, preds)
    f1 = f1_score(labels, preds, average="macro")
    fold_accs = []
    for train_idx, test_idx in cv.split(texts, labels):
        fold = sk_model.build_pipeline()
        fold.fit([texts[i] for i in train_idx], [labels[i] for i in train_idx])
        fold_accs.append(
            accuracy_score([labels[i] for i in test_idx], fold.predict([texts[i] for i in test_idx]))
        )
    print(f"5-fold CV accuracy: {acc:.4f} (folds {', '.join(f'{a:.4f}' for a in fold_accs)})")
    print(f"5-fold macro F1:    {f1:.4f}")

    sk_model.train(save=True)
    print("Saved backend/app/model.joblib")

    if args.torch:
        result = torch_model.train_torch(save=True)
        print(
            f"PyTorch MLP train accuracy: {result['train_accuracy']:.4f} "
            f"after {result['epochs']} epochs"
        )
        print("Saved backend/app/torch_model.pt")


if __name__ == "__main__":
    main()
