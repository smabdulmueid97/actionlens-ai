"""Tests for the extractive summariser."""

from backend.app.parser import Utterance
from backend.app.summariser import summarise


def _utterances(texts, labels):
    return [Utterance(speaker="Sara", text=t, index=i) for i, t in enumerate(texts)], labels


def test_summary_picks_top_items_in_order():
    texts = [
        "We will ship the new checkout flow on Tuesday and hold the homepage redesign until next sprint.",
        "The office internet was upgraded to a gigabit line on Tuesday.",
        "Sara, can you send the updated contract to the client by Friday morning?",
        "The blog post about the migration got 4,200 reads in its first week.",
        "We decided to move the database to Postgres 16 before the end of the month.",
        "The new starter induction takes two days and covers the codebase.",
        "How long will the migration take if we move the whole database in one go?",
    ]
    labels = ["decision", "info", "action", "info", "decision", "info", "question"]
    utts, _ = _utterances(texts, labels)
    out = summarise(utts, labels, max_items=3)
    assert len(out) == 3
    idx = [item["index"] for item in out]
    assert idx == sorted(idx)  # transcript order, not score order


def test_summary_short_transcript_returns_everything():
    texts = ["We ship on Tuesday.", "Any questions?"]
    labels = ["decision", "question"]
    utts, _ = _utterances(texts, labels)
    out = summarise(utts, labels, max_items=5)
    assert len(out) == 2


def test_summary_empty():
    assert summarise([], []) == []
