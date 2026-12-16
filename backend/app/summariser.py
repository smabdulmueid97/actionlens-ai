"""Extractive summary: score each utterance by its TF-IDF weight and keep
the top few, in transcript order. Decisions and actions count double, so
the summary reads as what was agreed and who does what, not as a random
sample of small talk.
"""

from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer

from .parser import Utterance

_WEIGHTS = {"decision": 2.0, "action": 2.0, "question": 1.0, "info": 1.0}


def summarise(
    utterances: list[Utterance],
    labels: list[str],
    max_items: int = 5,
) -> list[dict]:
    """Return up to ``max_items`` utterances as summary bullets."""
    texts = [u.text for u in utterances]
    if not texts:
        return []
    if len(texts) <= max_items:
        picked = list(range(len(texts)))
    else:
        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform(texts)
        scores = matrix.sum(axis=1).A1
        scored = [
            (scores[i] * _WEIGHTS.get(labels[i], 1.0), i)
            for i in range(len(texts))
            if len(texts[i].split()) >= 4
        ]
        scored.sort(reverse=True)
        picked = sorted(i for _, i in scored[:max_items])
    return [
        {
            "index": utterances[i].index,
            "speaker": utterances[i].speaker,
            "text": utterances[i].text,
            "label": labels[i],
        }
        for i in picked
    ]
