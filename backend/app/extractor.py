"""Owner and deadline extraction for action utterances.

Owner: an explicit name beats the speaker. Patterns, in order:

* ``Sara, can you ...`` — a name at the start followed by a comma
* ``ask Sara to ...`` / ``I'll ask Sara to ...``
* ``Sara will ...`` / ``Sara is going to ...`` — a known speaker name
  followed by a future verb
* otherwise the speaker of the utterance

Deadline: date expressions resolved against the meeting date:

* ``tomorrow`` -> meeting date + 1 day
* ``today`` / ``end of day`` / ``EOD`` -> meeting date
* ``by Friday`` / ``before Monday`` -> the next occurrence of that weekday
  (the same weekday means today)
* ``next Tuesday`` -> the next occurrence of that weekday (7 days out when
  today is a Tuesday)
* ``this week`` / ``by end of the week`` -> Friday of the meeting week
* ``next week`` -> Monday of the following week
* ``by 12 Dec`` / ``12 December`` -> that calendar date in the meeting year
* ``in two weeks`` / ``in 3 days`` -> meeting date + that offset

Only names that appear as speakers in the transcript, or in the small
built-in name list, are accepted as owners, so ordinary words are never
mistaken for a person.
"""

from __future__ import annotations

import re
from datetime import date, timedelta

WEEKDAYS = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}

MONTHS = {
    "jan": 1,
    "january": 1,
    "feb": 2,
    "february": 2,
    "mar": 3,
    "march": 3,
    "apr": 4,
    "april": 4,
    "may": 5,
    "jun": 6,
    "june": 6,
    "jul": 7,
    "july": 7,
    "aug": 8,
    "august": 8,
    "sep": 9,
    "september": 9,
    "oct": 10,
    "october": 10,
    "nov": 11,
    "november": 11,
    "dec": 12,
    "december": 12,
}

# Common first names, used only to spot "Name, can you..." openings when the
# name is not a speaker in this transcript.
KNOWN_NAMES = {
    "Sara", "James", "Mei", "Tom", "Priya", "Aisha", "Liam", "Nadia", "Omar",
    "Zara", "Ben", "Hana", "Alex", "Emma", "Lucas", "Mia", "Noah", "Ella",
    "Jack", "Grace", "Leo", "Ruby", "Harry", "Sophie", "Oliver", "Chloe",
    "Daniel", "Lily", "Sam", "Anna", "Max", "Eva", "Ryan", "Nina", "Chris",
    "Katie", "David", "Laura", "Peter", "Julia", "Mark", "Rachel", "Paul",
    "Sarah", "John", "Emily", "Michael", "Jessica", "Andrew", "Hannah",
}

_NAME_AT_START = re.compile(r"^([A-Z][a-z]{1,29}),\s+(?:can|could|will|would|please)\b")
_ASK_NAME = re.compile(r"\bask\s+([A-Z][a-z]{1,29})\s+to\b")
_NAME_WILL = re.compile(r"\b([A-Z][a-z]{1,29})\s+(?:will|is going to|is to)\b")
_I_WILL = re.compile(r"^\s*I(?:'ll| will)\b")


def extract_owner(
    text: str, speaker: str | None, speakers: list[str]
) -> tuple[str | None, str | None]:
    """Return (owner, how) where how names the pattern that matched."""
    names = set(speakers) | KNOWN_NAMES

    m = _NAME_AT_START.match(text.strip())
    if m and m.group(1) in names:
        return m.group(1), "named at start"

    m = _ASK_NAME.search(text)
    if m and m.group(1) in names:
        return m.group(1), "asked by name"

    m = _NAME_WILL.search(text)
    if m and m.group(1) in names and m.group(1) != speaker:
        return m.group(1), "named with future verb"

    if _I_WILL.search(text) and speaker:
        return speaker, "speaker committed"

    if speaker:
        return speaker, "speaker"
    return None, None


def _next_weekday(meeting: date, target: int, following_week: bool = False) -> date:
    days = (target - meeting.weekday()) % 7
    if following_week and days == 0:
        # "next Tuesday" said on a Tuesday means the Tuesday after this one.
        days = 7
    return meeting + timedelta(days=days)


_WORD_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4}


def extract_deadline(text: str, meeting: date) -> tuple[date | None, str | None]:
    """Return (deadline date, matched phrase) or (None, None)."""
    m = re.search(r"\bin\s+(\d+|one|two|three|four)\s+(weeks?|days?)\b", text, re.IGNORECASE)
    if m:
        raw_n = m.group(1).lower()
        n = int(raw_n) if raw_n.isdigit() else _WORD_NUMBERS[raw_n]
        delta = timedelta(weeks=n) if m.group(2).lower().startswith("week") else timedelta(days=n)
        return meeting + delta, m.group(0)

    m = re.search(
        r"\b(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b",
        text,
        re.IGNORECASE,
    )
    if m:
        day = int(m.group(1))
        month = MONTHS[m.group(2).lower()]
        try:
            return date(meeting.year, month, day), m.group(0)
        except ValueError:
            pass

    m = re.search(
        r"\bnext\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
        text,
        re.IGNORECASE,
    )
    if m:
        return _next_weekday(meeting, WEEKDAYS[m.group(1).lower()], following_week=True), m.group(0)

    m = re.search(
        r"\b(?:by|before|on)\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
        text,
        re.IGNORECASE,
    )
    if m:
        return _next_weekday(meeting, WEEKDAYS[m.group(1).lower()]), m.group(0)

    if re.search(r"\btomorrow\b", text, re.IGNORECASE):
        return meeting + timedelta(days=1), "tomorrow"
    if re.search(r"\bnext week\b", text, re.IGNORECASE):
        monday = meeting - timedelta(days=meeting.weekday()) + timedelta(days=7)
        return monday, "next week"
    if re.search(r"\b(?:this week|by end of the week|end of the week)\b", text, re.IGNORECASE):
        friday = meeting + timedelta(days=(4 - meeting.weekday()) % 7)
        return friday, "this week"
    if re.search(r"\b(?:today|end of day|\beod\b)\b", text, re.IGNORECASE):
        return meeting, "today"

    return None, None
