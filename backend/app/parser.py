"""Parse a raw meeting transcript into speaker utterances.

Accepted line shapes (one utterance per line, continuation lines join the
utterance above them):

    Sara: we will ship on Tuesday
    Sara (10:02): we will ship on Tuesday
    [00:01:12] Sara: we will ship on Tuesday
    10:02 Sara: we will ship on Tuesday

Lines with no speaker at all are treated as unattributed narration and get
speaker ``None``. Blank lines are dropped.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_TIMESTAMP = re.compile(r"^\s*(?:\[\d{1,2}:\d{2}(?::\d{2})?\]|\d{1,2}:\d{2}(?::\d{2})?)\s*")
_SPEAKER = re.compile(r"^\s*([A-Z][A-Za-z'’-]{1,30})(?:\s*\(\d{1,2}:\d{2}(?::\d{2})?\))?\s*:\s*(.*)$")


@dataclass
class Utterance:
    speaker: str | None
    text: str
    index: int


def _strip_timestamp(line: str) -> str:
    return _TIMESTAMP.sub("", line).strip()


def parse_transcript(raw: str) -> list[Utterance]:
    """Split raw transcript text into a list of utterances."""
    utterances: list[Utterance] = []
    for line in raw.splitlines():
        line = _strip_timestamp(line)
        if not line.strip():
            continue
        match = _SPEAKER.match(line)
        if match:
            utterances.append(
                Utterance(
                    speaker=match.group(1),
                    text=match.group(2).strip(),
                    index=len(utterances),
                )
            )
        elif utterances:
            # Continuation of the previous utterance.
            prev = utterances[-1]
            utterances[-1] = Utterance(
                speaker=prev.speaker,
                text=f"{prev.text} {line.strip()}",
                index=prev.index,
            )
        else:
            utterances.append(
                Utterance(speaker=None, text=line.strip(), index=len(utterances))
            )
    return utterances


def speakers_in(utterances: list[Utterance]) -> list[str]:
    """Speaker names in first-appearance order."""
    seen: list[str] = []
    for u in utterances:
        if u.speaker and u.speaker not in seen:
            seen.append(u.speaker)
    return seen
