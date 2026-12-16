"""Tests for the transcript parser."""

from backend.app.parser import parse_transcript, speakers_in


def test_speaker_lines():
    raw = "Sara: hello team\nJames: hi Sara\nMei: morning"
    out = parse_transcript(raw)
    assert len(out) == 3
    assert out[0].speaker == "Sara"
    assert out[0].text == "hello team"
    assert out[2].speaker == "Mei"


def test_timestamp_prefixes_stripped():
    raw = "[00:01:12] Sara: we ship on Tuesday\n10:02 James: agreed"
    out = parse_transcript(raw)
    assert out[0].speaker == "Sara"
    assert out[0].text == "we ship on Tuesday"
    assert out[1].speaker == "James"
    assert out[1].text == "agreed"


def test_speaker_with_timestamp_in_parens():
    raw = "Sara (10:02): we ship on Tuesday"
    out = parse_transcript(raw)
    assert out[0].speaker == "Sara"
    assert out[0].text == "we ship on Tuesday"


def test_continuation_lines_join_previous():
    raw = "Sara: we will ship on Tuesday\nand hold the redesign until next sprint.\nJames: agreed"
    out = parse_transcript(raw)
    assert len(out) == 2
    assert out[0].text == "we will ship on Tuesday and hold the redesign until next sprint."


def test_blank_lines_dropped_and_unattributed_first_line():
    raw = "\nMeeting notes\n\nSara: hello\n"
    out = parse_transcript(raw)
    assert out[0].speaker is None
    assert out[0].text == "Meeting notes"
    assert out[1].speaker == "Sara"


def test_speakers_in_order():
    raw = "Sara: a\nJames: b\nSara: c\nMei: d"
    assert speakers_in(parse_transcript(raw)) == ["Sara", "James", "Mei"]


def test_empty_transcript():
    assert parse_transcript("") == []
    assert parse_transcript("\n\n") == []
