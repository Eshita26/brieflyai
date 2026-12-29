const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "https://brieflyai-backend-mnnv.onrender.com";

function normalizeBrief(data, rawRequestFallback = "") {
  const inner = data.brief || data;
  return {
    brief_id: data.brief_id ?? inner.brief_id,
    raw_request: data.raw_request ?? inner.raw_request ?? rawRequestFallback,
    domain: inner.domain ?? "",
    objective: inner.objective ?? "",
    target_users: inner.target_users ?? [],
    requirements: inner.requirements ?? [],
    questions: inner.questions ?? [],
    assumptions: inner.assumptions ?? [],
    risks: inner.risks ?? [],
  };
}

export async function analyzeRequest(rawRequest) {
  const res = await fetch(`${API_BASE_URL}/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_description: rawRequest }),
  });
  if (!res.ok) throw new Error("Failed to analyze project request");
  const data = await res.json();
  return normalizeBrief(data, rawRequest);
}

export async function submitAnswer(briefId, questionId, answerText) {
  const res = await fetch(`${API_BASE_URL}/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      brief_id: briefId,
      question_id: questionId,
      answer: answerText,
    }),
  });
  if (!res.ok) throw new Error("Failed to submit answer");
  return res.json();
}

export function getExportPdfUrl(briefId) {
  return `${API_BASE_URL}/export/${briefId}`;
}
