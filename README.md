<div align="center">

![ActionLens AI — meeting notes that write themselves](docs/banner.svg)

# ActionLens AI

**Paste a meeting transcript. Get the decisions, the action items with owners and deadlines, the open questions, and a short summary.**

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.166-009688.svg)](https://fastapi.tiangolo.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.15-ee4c2c.svg)](https://pytorch.org/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org/)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED.svg)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/smabdulmueid97/actionlens-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/smabdulmueid97/actionlens-ai/actions/workflows/ci.yml)

**Live demo:** run it locally in 2 minutes — `docker compose up --build`, then open http://localhost:3000?demo=1

![ActionLens AI demo — sprint planning transcript, 30 utterances, 6 decisions, 11 action items, 5 open questions](docs/screenshot.png)

</div>

## What it does

Paste a transcript, or load one of the 3 bundled samples (sprint planning, incident review, product kickoff). ActionLens reads every line and shows its work:

- **Classifier** — TF-IDF + Logistic Regression trained on 160 labelled utterances (40 per class: decision, action, question, info), with an optional PyTorch MLP backend over the same TF-IDF vectors.
- **Owner extraction** — an action gets its owner from the name at the start ("Sara, can you…"), from "ask Sara to…", from "Sara will…", from "I will…" (the speaker), or from the speaker as a fallback.
- **Deadline extraction** — date phrases resolve against the meeting date: "by Friday", "tomorrow", "next Tuesday", "in two weeks", "by 12 Dec", "end of day" and "this week" all become real dates.
- **Summary** — extractive, scored by TF-IDF weight with decisions and actions counted double, so the 5 bullets read as what was agreed and who does what.
- **Confidence on every line** — each utterance carries its classifier confidence, and anything below 50% is flagged as low confidence in the UI.

On the 30-line sprint-planning transcript from 9 Dec 2026, ActionLens finds **6 decisions, 11 action items (all 11 with an owner, 9 with a deadline), 5 open questions and 8 info lines** — the same class counts on both the scikit-learn and PyTorch backends.

## Why this exists

A 30-minute meeting produces about 30 utterances and nobody writes the minutes while the meeting is still going. The decisions scatter across the chat, the action items hide inside sentences that start with "I will", and the deadlines hide inside phrases like "by Friday" that mean nothing a week later. I built ActionLens to turn that pile into a list I can act on: who owns what, by when, and which questions are still open. No API key, no cloud, no transcript stored or sent anywhere except the API on the machine it runs on.

## Quick start

```bash
git clone https://github.com/smabdulmueid97/actionlens-ai.git
cd actionlens-ai
docker compose up --build
# API → http://localhost:8000/docs · UI → http://localhost:3000?demo=1
```

Without Docker:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt        # + requirements-torch.txt for the PyTorch backend
python -m backend.scripts.train --torch
python -m backend.scripts.analyze --file ../examples/sample-transcript-sprint.txt --meeting-date 2026-12-09
```

Frontend on its own:

```bash
cd frontend
npm install && npm run dev   # http://localhost:3000
```

## API

| Endpoint | What it does |
| --- | --- |
| `GET /health` | status, backends, dataset size, class list |
| `POST /api/analyze` | `{transcript, meeting_date?, backend?}` → decisions, actions with owner and deadline, questions, summary, stats |
| `GET /api/demo` | analyses the 30-line sprint-planning transcript from 9 Dec 2026 |

## How the analysis works

The parser strips timestamps (`[00:01:12]`, `10:02`, `Sara (10:02):`) and joins continuation lines onto the utterance above them. The classifier then labels each utterance as decision, action, question or info. Action utterances go through owner and deadline extraction, and the summary picks the 5 highest TF-IDF utterances with decisions and actions weighted double, kept in transcript order. The PyTorch backend is a 2-layer MLP (128 hidden units, dropout 0.2, 300 epochs) trained on the same TF-IDF vectors; when its `.pt` file is missing, the API falls back to scikit-learn and says so in `backend_note`.

## Honest limits

- The classifier was trained on **160 hand-written synthetic utterances**. Its 5-fold CV accuracy of 0.7375 (macro F1 0.7361) means four close classes separate fairly well in that small clean set — not that it scores 74% on real meetings. Short lines carry almost no signal: in the sprint demo the greeting "Morning everyone…" lands as an action at 0.28 confidence on scikit-learn (the PyTorch backend reads it as info), and the closing line "Anything else? No? Then we are done…" lands as a decision at 0.56.
- The two backends disagree on 2 of the 30 sprint utterances. The PyTorch backend reads "Not yet, the client review is on Thursday." as an action with a deadline of 10 Dec 2026, because the date phrase "on Thursday" matches even though the sentence states a fact. Date phrases inside non-action lines can still produce a deadline.
- Deadlines resolve inside the meeting year only: "30 January" in a December meeting becomes 30 January of the same year, which is in the past. A name is accepted as an owner only when it is a speaker in the transcript or on the small built-in first-name list, so an unfamiliar name falls back to the speaker.
- The summary is extractive. It repeats the strongest lines instead of writing new ones, and it keeps at most 5 bullets.

## Project layout

```
backend/
  app/            parser.py (speakers + timestamps) · model.py (TF-IDF + LogReg)
                  extractor.py (owner + deadline) · summariser.py (top-5 lines)
                  torch_model.py (PyTorch MLP) · pipeline.py (parse → report)
                  main.py (FastAPI)
  data/           labelled.jsonl — 160 synthetic utterances, 40 per class
  scripts/        train.py · analyze.py (CLI)
  tests/          41 pytest tests — parser, model, extractor, summariser, pipeline, torch, API
frontend/         Next.js 14 + React + Tailwind — paste a transcript, stat cards,
                  summary, action table with owner and deadline, decisions, questions
examples/         3 transcripts (sprint, incident, kickoff) · expected-output.txt
docs/             banner.svg · architecture.svg · screenshot.png
```

## How it was verified

- `python -m backend.scripts.train --torch`: 5-fold CV accuracy **0.7375** (folds 0.8438, 0.8125, 0.6250, 0.6875, 0.7188), macro F1 **0.7361**; PyTorch MLP train accuracy 1.0000 after 300 epochs.
- `pytest backend/tests`: **41/41 passed** (7 parser, 4 model, 13 extractor, 3 summariser, 7 pipeline, 2 torch, 5 API). Three fixes during the run: sklearn 1.10 dropped the `multi_class` argument, the "next Tuesday" rule added 7 days too many, and "in two weeks" needed word numbers as well as digits.
- Live CLI on the sprint transcript: 30 utterances, 5 speakers, 6 decisions, 11 actions (11 with owner, 9 with deadline on scikit-learn and 10 on PyTorch), 5 questions, 8 info. The same counts came back from `GET /api/demo` on both backends.
- Frontend `npm run build`: clean. UI verified live in headless Chrome (`?demo=1` analyses the sprint transcript on load): stat cards, 5 summary bullets, the 11-row action table with owners and deadlines, decisions and questions all render.

## Topics

`nlp` · `meeting-notes` · `action-items` · `fastapi` · `pytorch` · `scikit-learn` · `nextjs` · `transcript-analysis`
