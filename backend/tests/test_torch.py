"""Tests for the optional PyTorch backend."""

import pytest

torch = pytest.importorskip("torch")

from backend.app import torch_model


def test_torch_train_and_predict():
    result = torch_model.train_torch(save=True)
    assert result["train_accuracy"] >= 0.9
    preds = torch_model.predict_torch(
        [
            "We will ship the new checkout flow on Tuesday.",
            "Sara, can you send the contract by Friday?",
        ]
    )
    assert preds is not None
    assert preds[0]["label"] == "decision"
    assert preds[1]["label"] == "action"


def test_torch_missing_file_returns_none(tmp_path, monkeypatch):
    monkeypatch.setattr(torch_model, "TORCH_PATH", tmp_path / "missing.pt")
    assert torch_model.predict_torch(["We will ship on Tuesday."]) is None
