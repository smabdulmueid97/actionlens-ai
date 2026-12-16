"""Tests for the utterance classifier."""

from backend.app import model


def test_labelled_set_size_and_classes():
    texts, labels = model.load_labelled()
    assert len(texts) == 160
    assert len(labels) == 160
    assert sorted(set(labels)) == ["action", "decision", "info", "question"]
    for cls in ("decision", "action", "question", "info"):
        assert labels.count(cls) == 40


def test_predict_known_sentences():
    cases = [
        ("We will ship the new checkout flow on Tuesday and hold the homepage redesign until next sprint.", "decision"),
        ("Sara, can you send the updated contract to the client by Friday morning?", "action"),
        ("How long will the migration take if we move the whole database in one go?", "question"),
        ("The checkout page loaded in 1.2 seconds on average last week.", "info"),
    ]
    for text, expected in cases:
        pred = model.predict_one(text)
        assert pred["label"] == expected, f"{text!r} -> {pred['label']}, expected {expected}"
        assert 0.0 < pred["confidence"] <= 1.0
        assert abs(sum(pred["probs"].values()) - 1.0) < 0.01


def test_predict_returns_all_four_probs():
    pred = model.predict_one("We decided to pause the referral programme until the fraud checks are in place.")
    assert set(pred["probs"]) == {"decision", "action", "question", "info"}


def test_train_returns_fitted_pipeline():
    pipe = model.train(save=False)
    assert pipe.predict(["We will ship on Tuesday."])[0] == "decision"
