"""CLI: analyse a transcript file and print the decisions, action items,
open questions and summary.

    python -m backend.scripts.analyze --file examples/sample-transcript-sprint.txt
    python -m backend.scripts.analyze --file notes.txt --backend torch --meeting-date 2026-12-09
"""

from __future__ import annotations

import argparse
import json
from datetime import date

from backend.app.pipeline import analyse


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="transcript file to analyse")
    parser.add_argument("--backend", default="sklearn", choices=["sklearn", "torch"])
    parser.add_argument("--meeting-date", default=None, help="YYYY-MM-DD, default today")
    parser.add_argument("--json", action="store_true", help="print the full JSON result")
    args = parser.parse_args()

    meeting = date.fromisoformat(args.meeting_date) if args.meeting_date else None
    raw = open(args.file, encoding="utf-8").read()
    result = analyse(raw, meeting_date=meeting, backend=args.backend)

    if args.json:
        print(json.dumps(result, indent=2))
        return

    s = result["stats"]
    print(f"Meeting date: {result['meeting_date']}  |  backend: {result['backend_note']}")
    print(
        f"Utterances: {result['utterances']}  |  speakers: {', '.join(result['speakers'])}"
    )
    print(
        f"Decisions: {s['decisions']}  |  actions: {s['actions']} "
        f"({s['actions_with_owner']} with owner, {s['actions_with_deadline']} with deadline)  "
        f"|  questions: {s['questions']}  |  info: {s['info']}"
    )
    print("\nDecisions:")
    for d in result["decisions"]:
        print(f"  - [{d['speaker']}] {d['text']} ({d['confidence']:.2f})")
    print("\nAction items:")
    for a in result["actions"]:
        owner = a.get("owner") or "unassigned"
        deadline = a.get("deadline") or "no deadline"
        print(f"  - {owner} | {deadline} | {a['text']} ({a['confidence']:.2f})")
    print("\nOpen questions:")
    for q in result["questions"]:
        print(f"  - [{q['speaker']}] {q['text']} ({q['confidence']:.2f})")
    print("\nSummary:")
    for item in result["summary"]:
        print(f"  - [{item['speaker']}] {item['text']}")


if __name__ == "__main__":
    main()
