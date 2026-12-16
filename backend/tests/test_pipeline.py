"""Tests for the full analysis pipeline, on the bundled transcripts."""

from datetime import date
from pathlib import Path

from backend.app.pipeline import analyse

EXAMPLES = Path(__file__).resolve().parent.parent.parent / "examples"
MEETING = date(2026, 12, 9)  # Wednesday


def _read(name: str) -> str:
    return (EXAMPLES / name).read_text(encoding="utf-8")


def test_sprint_transcript_counts():
    result = analyse(_read("sample-transcript-sprint.txt"), meeting_date=MEETING)
    assert result["utterances"] == 30
    assert result["speakers"] == ["Sara", "James", "Mei", "Priya", "Tom"]
    assert result["stats"]["decisions"] >= 3
    assert result["stats"]["actions"] >= 8
    assert result["stats"]["questions"] >= 2
    assert result["stats"]["actions_with_owner"] == result["stats"]["actions"]


def test_sprint_action_owners_and_deadlines():
    result = analyse(_read("sample-transcript-sprint.txt"), meeting_date=MEETING)
    by_text = {a["text"]: a for a in result["actions"]}
    contract = by_text["Sara, can you send the updated contract to the client by Friday morning?"]
    assert contract["owner"] == "Sara"
    assert contract["deadline"] == "2026-12-11"
    venue = by_text["James will book the venue for the workshop and confirm the numbers by Wednesday."]
    assert venue["owner"] == "James"
    assert venue["deadline"] == "2026-12-09"


def test_incident_transcript_has_decisions_and_actions():
    result = analyse(_read("sample-transcript-incident.txt"), meeting_date=MEETING)
    assert result["stats"]["decisions"] >= 2
    assert result["stats"]["actions"] >= 5
    assert result["stats"]["questions"] >= 2
    assert len(result["summary"]) == 5


def test_kickoff_transcript():
    result = analyse(_read("sample-transcript-kickoff.txt"), meeting_date=MEETING)
    assert result["utterances"] == 28
    assert result["stats"]["actions"] >= 6
    assert result["stats"]["questions"] >= 3


def test_summary_items_match_utterances():
    result = analyse(_read("sample-transcript-sprint.txt"), meeting_date=MEETING)
    assert 1 <= len(result["summary"]) <= 5
    for item in result["summary"]:
        assert item["text"]
        assert item["label"] in ("decision", "action", "question", "info")


def test_empty_transcript_returns_empty_stats():
    result = analyse("", meeting_date=MEETING)
    assert result["utterances"] == 0
    assert result["stats"] == {
        "decisions": 0,
        "actions": 0,
        "questions": 0,
        "info": 0,
        "actions_with_owner": 0,
        "actions_with_deadline": 0,
    }
    assert result["summary"] == []


def test_torch_backend_matches_sklearn_counts():
    from backend.app import torch_model

    torch_model.train_torch(save=True)  # ensure the .pt file exists first
    raw = _read("sample-transcript-sprint.txt")
    sk = analyse(raw, meeting_date=MEETING, backend="sklearn")
    th = analyse(raw, meeting_date=MEETING, backend="torch")
    assert th["backend_note"].startswith("torch")
    assert th["utterances"] == sk["utterances"]
    assert abs(th["stats"]["actions"] - sk["stats"]["actions"]) <= 2
