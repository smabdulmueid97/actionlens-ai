"""Tests for owner and deadline extraction.

Meeting date for every case: Wednesday 2026-12-09.
"""

from datetime import date

from backend.app.extractor import extract_deadline, extract_owner

MEETING = date(2026, 12, 9)  # Wednesday
SPEAKERS = ["Sara", "James", "Mei", "Tom", "Priya"]


def test_owner_named_at_start():
    owner, how = extract_owner("Sara, can you send the contract by Friday?", "James", SPEAKERS)
    assert owner == "Sara"
    assert how == "named at start"


def test_owner_asked_by_name():
    owner, how = extract_owner("I will ask Sara to review the designs.", "James", SPEAKERS)
    assert owner == "Sara"
    assert how == "asked by name"


def test_owner_named_with_future_verb():
    owner, how = extract_owner("James will book the venue and confirm the numbers.", "Sara", SPEAKERS)
    assert owner == "James"


def test_owner_speaker_commitment():
    owner, how = extract_owner("I will rewrite the onboarding emails before Monday.", "Mei", SPEAKERS)
    assert owner == "Mei"
    assert how == "speaker committed"


def test_owner_falls_back_to_speaker():
    owner, _ = extract_owner("Please review the pull request today.", "James", SPEAKERS)
    assert owner == "James"


def test_owner_none_without_speaker():
    owner, how = extract_owner("Please review the pull request today.", None, SPEAKERS)
    assert owner is None
    assert how is None


def test_deadline_by_weekday():
    deadline, phrase = extract_deadline("Sara, can you send the contract by Friday morning?", MEETING)
    assert deadline == date(2026, 12, 11)
    assert phrase == "by Friday"


def test_deadline_next_weekday():
    deadline, _ = extract_deadline("Liam will talk to legal and report back by next Tuesday.", MEETING)
    assert deadline == date(2026, 12, 15)


def test_deadline_tomorrow_and_today():
    deadline, _ = extract_deadline("I will report back tomorrow.", MEETING)
    assert deadline == date(2026, 12, 10)
    deadline, _ = extract_deadline("Please send me the numbers by end of day.", MEETING)
    assert deadline == date(2026, 12, 9)


def test_deadline_explicit_date():
    deadline, _ = extract_deadline("The grant application closes on 30 January.", MEETING)
    assert deadline == date(2026, 1, 30)


def test_deadline_in_two_weeks():
    deadline, _ = extract_deadline("Next review is in two weeks.", MEETING)
    assert deadline == date(2026, 12, 23)


def test_deadline_none_when_absent():
    deadline, phrase = extract_deadline("We had 340 new signups yesterday.", MEETING)
    assert deadline is None
    assert phrase is None


def test_deadline_this_week_is_friday():
    deadline, _ = extract_deadline("Tom, could you chase the vendor about the invoice this week?", MEETING)
    assert deadline == date(2026, 12, 11)
