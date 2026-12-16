"""Optional PyTorch backend: a small MLP over the same TF-IDF vectors the
scikit-learn model uses. Training is a few seconds on CPU for 160 rows.
The file ``torch_model.pt`` is only written by ``scripts/train.py --torch``;
when it is missing the API reports ``torch_model: not installed`` and the
scikit-learn backend handles every request.
"""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np

try:
    import torch
    import torch.nn as nn
except ImportError:  # torch is optional, sklearn handles every request
    torch = None
    nn = None

from . import model as sk_model

TORCH_PATH = Path(__file__).resolve().parent / "torch_model.pt"
HIDDEN = 128
EPOCHS = 300
LR = 0.01


if nn is not None:

    class MLP(nn.Module):
        def __init__(self, in_dim: int, n_classes: int, hidden: int = HIDDEN):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(in_dim, hidden),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(hidden, n_classes),
            )

        def forward(self, x):
            return self.net(x)

else:
    MLP = None


def _vectorise(texts: list[str]) -> tuple[np.ndarray, list[str]]:
    """TF-IDF vectors from the trained sklearn pipeline's vectorizer."""
    pipe = sk_model.get_model()
    vec = pipe.named_steps["tfidf"]
    return vec.transform(texts).toarray().astype(np.float32), [str(c) for c in pipe.classes_]


def train_torch(save: bool = True) -> dict:
    if torch is None:
        raise RuntimeError(
            "torch is not installed, install backend/requirements-torch.txt first"
        )
    texts, labels = sk_model.load_labelled()
    X, classes = _vectorise(texts)
    y = np.array([classes.index(lbl) for lbl in labels], dtype=np.int64)
    torch.manual_seed(42)
    net = MLP(X.shape[1], len(classes))
    opt = torch.optim.Adam(net.parameters(), lr=LR)
    loss_fn = nn.CrossEntropyLoss()
    xt = torch.tensor(X)
    yt = torch.tensor(y)
    for _ in range(EPOCHS):
        net.train()
        opt.zero_grad()
        loss = loss_fn(net(xt), yt)
        loss.backward()
        opt.step()
    net.eval()
    with torch.no_grad():
        preds = net(xt).argmax(dim=1).numpy()
    acc = float((preds == y).mean())
    if save:
        torch.save(
            {"state_dict": net.state_dict(), "in_dim": X.shape[1], "classes": classes},
            TORCH_PATH,
        )
    return {"train_accuracy": round(acc, 4), "epochs": EPOCHS, "classes": classes}


def load_torch():
    if torch is None or not TORCH_PATH.exists():
        return None
    try:
        blob = torch.load(TORCH_PATH, map_location="cpu", weights_only=True)
        net = MLP(blob["in_dim"], len(blob["classes"]))
        net.load_state_dict(blob["state_dict"])
        net.eval()
        return net, blob["classes"]
    except Exception:
        return None


def predict_torch(texts: list[str]) -> list[dict] | None:
    loaded = load_torch()
    if loaded is None:
        return None
    net, classes = loaded
    X, _ = _vectorise(texts)
    with torch.no_grad():
        probs = torch.softmax(net(torch.tensor(X)), dim=1).numpy()
    out = []
    for row in probs:
        best = int(row.argmax())
        out.append(
            {
                "label": classes[best],
                "confidence": round(float(row[best]), 4),
                "probs": {
                    classes[i]: round(float(row[i]), 4) for i in range(len(classes))
                },
            }
        )
    return out
