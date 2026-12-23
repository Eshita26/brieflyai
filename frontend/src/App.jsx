import { useState } from "react";
import {
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  Download,
  Sparkles,
  Send,
  Quote,
  ArrowLeft,
  Loader2,
} from "lucide-react";
import { analyzeRequest, submitAnswer, getExportPdfUrl } from "./api";

const SAMPLES = [
  {
    label: "E-Commerce (Home Bakery)",
    text: "I want an online store for my home bakery where customers can browse cakes, customize flavors and messages on the cake, and place orders for weekend delivery. It would be nice if they could pay online and track their order, and I need a simple way to pause orders when I'm fully booked.",
  },
  {
    label: "College Management (Events)",
    text: "We need a system for our college where student clubs can post upcoming events and students can RSVP with their college ID. Faculty should be able to approve events before they go live, and we want a way to mark attendance at the venue and export lists for certificates.",
  },
  {
    label: "Healthcare (Dental Clinic)",
    text: "I run a small dental clinic with 3 doctors and want patients to book appointments online instead of calling the front desk. Patients should pick a doctor, see open slots, and get a reminder before their visit. Reception staff should be able to reschedule or cancel bookings.",
  },
];

const STATUS_META = {
  confirmed: {
    label: "Confirmed",
    badge: "bg-emerald-50 text-emerald-700 border-emerald-200",
    icon: CheckCircle2,
  },
  needs_confirmation: {
    label: "Needs Confirmation",
    badge: "bg-amber-50 text-amber-700 border-amber-200",
    icon: AlertTriangle,
  },
  missing: {
    label: "Missing",
    badge: "bg-rose-50 text-rose-700 border-rose-200",
    icon: HelpCircle,
  },
};

const PRIORITY_BADGE = {
  critical: "bg-rose-100 text-rose-800 border-rose-200",
  important: "bg-amber-100 text-amber-800 border-amber-200",
  optional: "bg-slate-100 text-slate-700 border-slate-200",
};

export default function App() {
  const [rawRequest, setRawRequest] = useState("");
  const [brief, setBrief] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [answers, setAnswers] = useState({});
  const [submittingQ, setSubmittingQ] = useState(null);

  const handleAnalyze = async (textOverride) => {
    const input = (textOverride ?? rawRequest).trim();
    if (!input) return;
    setError("");
    setLoading(true);
    try {
      const data = await analyzeRequest(input);
      setBrief(data);
    } catch (err) {
      setError("Could not reach the backend server. Make sure FastAPI is running on port 8000.");
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerSubmit = async (questionId) => {
  const text = (answers[questionId] || "").trim();
  if (!text || !brief) return;
  setSubmittingQ(questionId);
  try {
    const res = await submitAnswer(brief.brief_id, questionId, text);
    const updatedReq = res.updated_requirement;

    setBrief((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        requirements: updatedReq
          ? prev.requirements.map((r) =>
              r.id === updatedReq.id ? updatedReq : r
            )
          : prev.requirements,
        questions: prev.questions.map((q) =>
          q.id === questionId
            ? { ...q, answered: true, answer_text: text }
            : q
        ),
      };
    });
    setAnswers((prev) => ({ ...prev, [questionId]: "" }));
  } catch (err) {
    setError("Failed to save answer. Please try again.");
  } finally {
    setSubmittingQ(null);
  }
};

  const counts = brief
    ? brief.requirements.reduce(
        (acc, r) => {
          acc[r.status] = (acc[r.status] || 0) + 1;
          return acc;
        },
        { confirmed: 0, needs_confirmation: 0, missing: 0 }
      )
    : null;

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-5 py-3 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-slate-900 text-teal-400 flex items-center justify-center">
              <Sparkles className="w-4 h-4" />
            </div>
            <div>
              <h1 className="text-lg font-bold leading-tight">BrieflyAI</h1>
              <p className="text-[11px] text-slate-500">Evidence-Backed Requirement Analyzer</p>
            </div>
          </div>

          {brief && (
            <div className="flex items-center gap-2">
              <button
                onClick={() => {
                  setBrief(null);
                  setError("");
                }}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-sm font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50"
              >
                <ArrowLeft className="w-4 h-4" />
                New Request
              </button>
              <a
                href={getExportPdfUrl(brief.brief_id)}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 px-3.5 py-1.5 text-sm font-semibold text-white bg-teal-600 rounded-lg hover:bg-teal-700"
              >
                <Download className="w-4 h-4" />
                Export PDF
              </a>
            </div>
          )}
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-5 py-8">
        {error && (
          <div className="mb-4 p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-700 text-sm">
            {error}
          </div>
        )}

        {/* INTAKE VIEW */}
        {!brief && (
          <div className="max-w-3xl mx-auto bg-white border border-slate-200 rounded-xl shadow-sm p-6 md:p-8">
            <h2 className="text-2xl font-bold text-slate-900">
              Turn vague client ideas into verified project briefs
            </h2>
            <p className="text-sm text-slate-600 mt-1">
              Paste an unstructured project request below. BrieflyAI extracts confirmed requirements
              with verbatim client quotes, flags gaps, and generates priority-ranked questions.
            </p>

            {/* Sample Buttons */}
            <div className="mt-5">
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
                Try a sample scenario
              </p>
              <div className="flex flex-wrap gap-2">
                {SAMPLES.map((s) => (
                  <button
                    key={s.label}
                    onClick={() => setRawRequest(s.text)}
                    className="px-3 py-1.5 text-xs font-medium bg-slate-100 hover:bg-teal-50 hover:text-teal-800 border border-slate-200 rounded-lg transition"
                  >
                    {s.label}
                  </button>
                ))}
              </div>
            </div>

            <textarea
              value={rawRequest}
              onChange={(e) => setRawRequest(e.target.value)}
              rows={6}
              placeholder="Paste the client's raw message, email, or project idea here..."
              className="mt-4 w-full p-3.5 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-500"
            />

            <button
              onClick={() => handleAnalyze()}
              disabled={loading || !rawRequest.trim()}
              className="mt-4 w-full py-2.5 px-4 bg-slate-900 hover:bg-slate-800 disabled:bg-slate-300 text-white font-semibold rounded-lg inline-flex items-center justify-center gap-2 transition"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Analyzing & Verifying Evidence...
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4 text-teal-400" />
                  Analyze Requirements
                </>
              )}
            </button>
          </div>
        )}

        {/* DASHBOARD VIEW */}
        {brief && (
          <div className="space-y-6">
            {/* Summary Strip */}
            <div className="bg-white border border-slate-200 rounded-xl p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <span className="inline-block px-2.5 py-0.5 text-xs font-semibold bg-slate-900 text-white rounded-full mb-1.5">
                  {brief.domain}
                </span>
                <h2 className="text-xl font-bold text-slate-900">{brief.objective}</h2>
                <p className="text-xs text-slate-500 mt-1 italic">
                  &ldquo;{brief.raw_request}&rdquo;
                </p>
              </div>
              <div className="flex gap-3 shrink-0">
                <div className="px-3.5 py-2 rounded-lg bg-emerald-50 border border-emerald-200 text-center">
                  <div className="text-lg font-bold text-emerald-700">{counts.confirmed}</div>
                  <div className="text-[11px] font-medium text-emerald-800">Confirmed</div>
                </div>
                <div className="px-3.5 py-2 rounded-lg bg-amber-50 border border-amber-200 text-center">
                  <div className="text-lg font-bold text-amber-700">{counts.needs_confirmation}</div>
                  <div className="text-[11px] font-medium text-amber-800">Needs Check</div>
                </div>
                <div className="px-3.5 py-2 rounded-lg bg-rose-50 border border-rose-200 text-center">
                  <div className="text-lg font-bold text-rose-700">{counts.missing}</div>
                  <div className="text-[11px] font-medium text-rose-800">Missing</div>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              {/* Left: Requirements Breakdown */}
              <div className="lg:col-span-7 space-y-3">
                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-600">
                  Requirements Breakdown ({brief.requirements.length})
                </h3>
                {brief.requirements.map((req) => {
                  const meta = STATUS_META[req.status] || STATUS_META.needs_confirmation;
                  const Icon = meta.icon;
                  return (
                    <div
                      key={req.id}
                      className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <span className="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                            {req.category}
                          </span>
                          <h4 className="text-sm font-bold text-slate-900">{req.title}</h4>
                        </div>
                        <span
                          className={`inline-flex items-center gap-1 px-2 py-0.5 text-xs font-semibold border rounded-full shrink-0 ${meta.badge}`}
                        >
                          <Icon className="w-3.5 h-3.5" />
                          {meta.label}
                        </span>
                      </div>

                      {req.evidence && (
                        <div className="mt-2.5 p-2.5 rounded-lg bg-emerald-50/70 border border-emerald-100 flex items-start gap-2 text-xs text-emerald-900">
                          <Quote className="w-3.5 h-3.5 mt-0.5 shrink-0 text-emerald-600" />
                          <span>{req.evidence}</span>
                        </div>
                      )}

                      {req.reason && (
                        <p className="mt-2 text-xs text-slate-600">{req.reason}</p>
                      )}
                    </div>
                  );
                })}
              </div>

              {/* Right: Priority-Ranked Client Q&A */}
              <div className="lg:col-span-5 space-y-3">
                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-600">
                  Client Clarification Questions ({brief.questions.length})
                </h3>
                {brief.questions.map((q) => (
                  <div
                    key={q.id}
                    className={`bg-white border rounded-xl p-4 shadow-sm ${
                      q.answered ? "border-emerald-200 bg-emerald-50/30" : "border-slate-200"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2 mb-1.5">
                      <span
                        className={`px-2 py-0.5 text-[10px] font-bold uppercase border rounded ${
                          PRIORITY_BADGE[q.priority] || PRIORITY_BADGE.optional
                        }`}
                      >
                        {q.priority}
                      </span>
                      {q.answered && (
                        <span className="text-xs font-semibold text-emerald-700 inline-flex items-center gap-1">
                          <CheckCircle2 className="w-3.5 h-3.5" /> Answered
                        </span>
                      )}
                    </div>
                    <p className="text-sm font-semibold text-slate-900">{q.question}</p>
                    <p className="text-xs text-slate-500 mt-1">{q.why_it_matters}</p>

                    {q.answered ? (
                      <div className="mt-2.5 p-2 rounded-lg bg-white border border-emerald-200 text-xs text-slate-800">
                        <span className="font-semibold text-emerald-700">Answer:</span>{" "}
                        {q.answer_text}
                      </div>
                    ) : (
                      <div className="mt-3 flex gap-2">
                        <input
                          type="text"
                          value={answers[q.id] || ""}
                          onChange={(e) =>
                            setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))
                          }
                          placeholder="Type client answer..."
                          className="flex-1 px-2.5 py-1.5 text-xs border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-500"
                        />
                        <button
                          onClick={() => handleAnswerSubmit(q.id)}
                          disabled={submittingQ === q.id || !(answers[q.id] || "").trim()}
                          className="px-3 py-1.5 bg-slate-900 hover:bg-teal-600 disabled:bg-slate-300 text-white text-xs font-semibold rounded-lg inline-flex items-center gap-1"
                        >
                          {submittingQ === q.id ? (
                            <Loader2 className="w-3.5 h-3.5 animate-spin" />
                          ) : (
                            <Send className="w-3.5 h-3.5" />
                          )}
                          Save
                        </button>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}