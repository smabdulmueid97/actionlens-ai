export interface AnalysisItem {
  index: number;
  speaker: string | null;
  text: string;
  label: "decision" | "action" | "question" | "info";
  confidence: number;
  owner?: string | null;
  owner_how?: string | null;
  deadline?: string | null;
  deadline_phrase?: string | null;
}

export interface AnalysisResult {
  meeting_date: string;
  backend: string;
  backend_note: string;
  utterances: number;
  speakers: string[];
  stats: {
    decisions: number;
    actions: number;
    questions: number;
    info: number;
    actions_with_owner: number;
    actions_with_deadline: number;
  };
  decisions: AnalysisItem[];
  actions: AnalysisItem[];
  questions: AnalysisItem[];
  info: AnalysisItem[];
  summary: AnalysisItem[];
  items: AnalysisItem[];
}

export async function analyzeTranscript(
  transcript: string,
  meetingDate: string,
  backend: string
): Promise<AnalysisResult> {
  const res = await fetch("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ transcript, meeting_date: meetingDate || undefined, backend }),
  });
  if (!res.ok) {
    throw new Error(`Analysis failed (${res.status})`);
  }
  return res.json();
}

export async function loadDemo(backend: string): Promise<AnalysisResult> {
  const res = await fetch(`/api/demo?backend=${backend}`);
  if (!res.ok) {
    throw new Error(`Demo failed (${res.status})`);
  }
  return res.json();
}
