"""Analysis pipeline: parse -> classify -> extract owners and deadlines ->
summarise -> stats. One function, ``analyse``, drives the API, the CLI and
the demo.
"""

from __future__ import annotations

from datetime import date

from . import model as sk_model
from . import torch_model
from .extractor import extract_deadline, extract_owner
from .parser import Utterance, parse_transcript, speakers_in
from .summariser import summarise

BACKENDS = ("sklearn", "torch")


def _classify(texts: list[str], backend: str) -> tuple[list[dict], str]:
    """Classify with the requested backend; torch falls back to sklearn."""
    if backend == "torch":
        preds = torch_model.predict_torch(texts)
        if preds is not None:
            return preds, "torch (MLP over TF-IDF)"
    return sk_model.predict(texts), "sklearn (TF-IDF + Logistic Regression)"


def analyse(
    raw: str,
    meeting_date: date | None = None,
    backend: str = "sklearn",
) -> dict:
    meeting_date = meeting_date or date.today()
    utterances = parse_transcript(raw)
    speakers = speakers_in(utterances)
    texts = [u.text for u in utterances]

    if texts:
        preds, backend_note = _classify(texts, backend)
    else:
        preds, backend_note = [], "sklearn (TF-IDF + Logistic Regression)"

    labels = [p["label"] for p in preds]
    items: list[dict] = []
    for u, pred in zip(utterances, preds):
        item: dict = {
            "index": u.index,
            "speaker": u.speaker,
            "text": u.text,
            "label": pred["label"],
            "confidence": pred["confidence"],
        }
        if pred["label"] == "action":
            owner, owner_how = extract_owner(u.text, u.speaker, speakers)
            deadline, deadline_phrase = extract_deadline(u.text, meeting_date)
            item["owner"] = owner
            item["owner_how"] = owner_how
            item["deadline"] = deadline.isoformat() if deadline else None
            item["deadline_phrase"] = deadline_phrase
        items.append(item)

    by_label = {lbl: [it for it in items if it["label"] == lbl] for lbl in sk_model.CLASSES}
    actions = by_label["action"]
    with_owner = sum(1 for a in actions if a.get("owner"))
    with_deadline = sum(1 for a in actions if a.get("deadline"))

    summary = summarise(utterances, labels) if utterances else []
    summary_items = [
        {**s, "confidence": items[s["index"]]["confidence"]} for s in summary
    ]

    return {
        "meeting_date": meeting_date.isoformat(),
        "backend": backend,
        "backend_note": backend_note,
        "utterances": len(utterances),
        "speakers": speakers,
        "stats": {
            "decisions": len(by_label["decision"]),
            "actions": len(actions),
            "questions": len(by_label["question"]),
            "info": len(by_label["info"]),
            "actions_with_owner": with_owner,
            "actions_with_deadline": with_deadline,
        },
        "decisions": by_label["decision"],
        "actions": actions,
        "questions": by_label["question"],
        "info": by_label["info"],
        "summary": summary_items,
        "items": items,
    }


def demo_transcript() -> str:
    from pathlib import Path

    path = (
        Path(__file__).resolve().parent.parent.parent
        / "examples"
        / "sample-transcript-sprint.txt"
    )
    return path.read_text(encoding="utf-8")
