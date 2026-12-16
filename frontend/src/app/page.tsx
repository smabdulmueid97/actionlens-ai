"use client";

import { useEffect, useState } from "react";
import {
  analyzeTranscript,
  loadDemo,
  type AnalysisItem,
  type AnalysisResult,
} from "../lib/api";
import {
  INCIDENT_TRANSCRIPT,
  KICKOFF_TRANSCRIPT,
  SPRINT_TRANSCRIPT,
} from "../lib/samples";

const LABEL_STYLES: Record<string, string> = {
  decision: "bg-emerald-100 text-emerald-800",
  action: "bg-amber-100 text-amber-800",
  question: "bg-sky-100 text-sky-800",
  info: "bg-stone-200 text-stone-700",
};

function pct(conf: number) {
  return `${Math.round(conf * 100)}%`;
}

function ItemRow({ item }: { item: AnalysisItem }) {
  return (
    <li className="border-b border-stone-200 py-3 last:border-0">
      <div className="flex items-start justify-between gap-3">
        <p className="text-sm leading-relaxed">
          {item.speaker ? (
            <span className="font-semibold">{item.speaker}: </span>
          ) : null}
          {item.text}
        </p>
        <span
          className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-medium ${LABEL_STYLES[item.label]}`}
        >
          {item.label} · {pct(item.confidence)}
        </span>
      </div>
      {item.confidence < 0.5 && (
        <p className="mt-1 text-xs text-stone-500">
          Low confidence — check this one before acting on it.
        </p>
      )}
    </li>
  );
}

export default function Home() {
  const [transcript, setTranscript] = useState("");
  const [meetingDate, setMeetingDate] = useState("2026-12-09");
  const [backend, setBackend] = useState("sklearn");
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [demoMode, setDemoMode] = useState(false);

  async function run(text: string) {
    if (!text.trim()) {
      setError("Paste a transcript first, or load one of the samples.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const data = await analyzeTranscript(text, meetingDate, backend);
      setResult(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get("demo") === "1") {
      setDemoMode(true);
      setTranscript(SPRINT_TRANSCRIPT);
      setLoading(true);
      loadDemo("sklearn")
        .then((data) => setResult(data))
        .catch((e) =>
          setError(e instanceof Error ? e.message : "Demo failed.")
        )
        .finally(() => setLoading(false));
    }
  }, []);

  const stats = result?.stats;

  return (
    <main className="mx-auto max-w-4xl px-4 py-10">
      <header className="border-b-2 border-stone-900 pb-5">
        <h1 className="text-3xl font-bold tracking-tight">ActionLens AI</h1>
        <p className="mt-2 text-stone-600">
          Paste a meeting transcript. Get the decisions, the action items with
          owners and deadlines, the open questions, and a short summary — in
          seconds, with no account and no data leaving your machine.
        </p>
        <p className="mt-2 text-sm text-stone-500">
          Classifier: TF-IDF + Logistic Regression on 160 labelled utterances
          (5-fold CV accuracy 0.7375). Optional PyTorch MLP backend.{" "}
          <a
            className="underline"
            href="https://github.com/smabdulmueid97/actionlens-ai"
          >
            Source on GitHub
          </a>
        </p>
      </header>

      <section className="mt-6">
        <label
          htmlFor="transcript"
          className="block text-sm font-semibold"
        >
          Meeting transcript
        </label>
        <textarea
          id="transcript"
          value={transcript}
          onChange={(e) => setTranscript(e.target.value)}
          rows={12}
          placeholder="Sara: We will ship the new checkout flow on Tuesday.&#10;James: Sara, can you send the contract by Friday?"
          className="mt-2 w-full rounded-md border border-stone-300 bg-white p-3 font-mono text-sm leading-relaxed focus:border-stone-900 focus:outline-none"
        />
        <div className="mt-3 flex flex-wrap items-center gap-3">
          <label className="text-sm">
            Meeting date{" "}
            <input
              type="date"
              value={meetingDate}
              onChange={(e) => setMeetingDate(e.target.value)}
              className="rounded-md border border-stone-300 bg-white px-2 py-1 text-sm"
            />
          </label>
          <label className="text-sm">
            Backend{" "}
            <select
              value={backend}
              onChange={(e) => setBackend(e.target.value)}
              className="rounded-md border border-stone-300 bg-white px-2 py-1 text-sm"
            >
              <option value="sklearn">scikit-learn</option>
              <option value="torch">PyTorch MLP</option>
            </select>
          </label>
          <button
            onClick={() => run(transcript)}
            disabled={loading}
            className="rounded-md bg-stone-900 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
          >
            {loading ? "Analysing…" : "Analyse transcript"}
          </button>
        </div>
        <div className="mt-3 flex flex-wrap gap-2 text-sm">
          <span className="text-stone-500">Try a sample:</span>
          <button
            className="underline"
            onClick={() => {
              setTranscript(SPRINT_TRANSCRIPT);
              setDemoMode(false);
              run(SPRINT_TRANSCRIPT);
            }}
          >
            Sprint planning
          </button>
          <button
            className="underline"
            onClick={() => {
              setTranscript(INCIDENT_TRANSCRIPT);
              setDemoMode(false);
              run(INCIDENT_TRANSCRIPT);
            }}
          >
            Incident review
          </button>
          <button
            className="underline"
            onClick={() => {
              setTranscript(KICKOFF_TRANSCRIPT);
              setDemoMode(false);
              run(KICKOFF_TRANSCRIPT);
            }}
          >
            Product kickoff
          </button>
        </div>
        {error && (
          <p className="mt-3 rounded-md bg-red-50 px-3 py-2 text-sm text-red-800">
            {error}
          </p>
        )}
      </section>

      {result && stats && (
        <section className="mt-8">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[
              ["Decisions", stats.decisions],
              ["Action items", stats.actions],
              ["Open questions", stats.questions],
              ["Info", stats.info],
            ].map(([label, value]) => (
              <div
                key={label as string}
                className="rounded-md border border-stone-300 bg-white px-4 py-3"
              >
                <p className="text-2xl font-bold">{value}</p>
                <p className="text-sm text-stone-500">{label}</p>
              </div>
            ))}
          </div>
          <p className="mt-3 text-sm text-stone-500">
            {result.utterances} utterances from {result.speakers.join(", ")} ·{" "}
            {stats.actions_with_owner} of {stats.actions} actions have an
            owner, {stats.actions_with_deadline} have a deadline · backend:{" "}
            {result.backend_note}
            {demoMode ? " · demo transcript" : ""}
          </p>

          <h2 className="mt-8 text-xl font-bold">Summary</h2>
          <ul className="mt-2 list-disc pl-5 text-sm leading-relaxed">
            {result.summary.map((item) => (
              <li key={item.index} className="py-1">
                {item.speaker ? (
                  <span className="font-semibold">{item.speaker}: </span>
                ) : null}
                {item.text}
              </li>
            ))}
          </ul>

          <h2 className="mt-8 text-xl font-bold">
            Action items ({stats.actions})
          </h2>
          <div className="mt-2 overflow-x-auto rounded-md border border-stone-300 bg-white">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-stone-300 bg-stone-100">
                  <th className="px-3 py-2 font-semibold">Owner</th>
                  <th className="px-3 py-2 font-semibold">Deadline</th>
                  <th className="px-3 py-2 font-semibold">Task</th>
                  <th className="px-3 py-2 font-semibold">Confidence</th>
                </tr>
              </thead>
              <tbody>
                {result.actions.map((a) => (
                  <tr
                    key={a.index}
                    className="border-b border-stone-200 last:border-0"
                  >
                    <td className="px-3 py-2 font-medium">
                      {a.owner || "Unassigned"}
                    </td>
                    <td className="px-3 py-2">
                      {a.deadline || "No deadline"}
                      {a.deadline_phrase ? (
                        <span className="block text-xs text-stone-500">
                          “{a.deadline_phrase}”
                        </span>
                      ) : null}
                    </td>
                    <td className="px-3 py-2">{a.text}</td>
                    <td className="px-3 py-2">{pct(a.confidence)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <h2 className="mt-8 text-xl font-bold">
            Decisions ({stats.decisions})
          </h2>
          <ul className="mt-2 rounded-md border border-stone-300 bg-white px-4">
            {result.decisions.map((item) => (
              <ItemRow key={item.index} item={item} />
            ))}
          </ul>

          <h2 className="mt-8 text-xl font-bold">
            Open questions ({stats.questions})
          </h2>
          <ul className="mt-2 rounded-md border border-stone-300 bg-white px-4">
            {result.questions.map((item) => (
              <ItemRow key={item.index} item={item} />
            ))}
          </ul>

          <details className="mt-8">
            <summary className="cursor-pointer text-sm font-semibold">
              All {result.utterances} utterances with labels
            </summary>
            <ul className="mt-2 rounded-md border border-stone-300 bg-white px-4">
              {result.items.map((item) => (
                <ItemRow key={item.index} item={item} />
              ))}
            </ul>
          </details>
        </section>
      )}

      <footer className="mt-12 border-t border-stone-300 pt-4 text-sm text-stone-500">
        ActionLens AI by S M Abdul Mueid. The classifier was trained on 160
        hand-written synthetic utterances, so expect mistakes on real
        meetings — items below 50% confidence are flagged. No transcript is
        stored or sent anywhere except the API on this machine.
      </footer>
    </main>
  );
}
