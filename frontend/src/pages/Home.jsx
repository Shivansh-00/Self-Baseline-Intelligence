import React, { useState } from "react";
import StatusBadge from "../components/StatusBadge.jsx";
import { analyzeText, createBaseline } from "../services/api.js";

const Home = ({ onAnalysis, onBaselineCreated }) => {
  const [userId, setUserId] = useState("user-123");
  const [baselineText, setBaselineText] = useState("");
  const [analysisText, setAnalysisText] = useState("");
  const [status, setStatus] = useState("baseline");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const handleBaseline = async () => {
    setLoading(true);
    setMessage("");
    try {
      const samples = baselineText
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean);
      const data = await createBaseline({ user_id: userId, texts: samples });
      onBaselineCreated(data);
      setStatus("analysis");
      setMessage("Baseline created successfully.");
    } catch (error) {
      setMessage(error?.response?.data?.detail || "Unable to create baseline.");
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyze = async () => {
    setLoading(true);
    setMessage("");
    try {
      const data = await analyzeText({ user_id: userId, text: analysisText });
      onAnalysis(data, userId);
      setMessage("Analysis completed.");
    } catch (error) {
      setMessage(error?.response?.data?.detail || "Unable to analyze text.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-semibold">Baseline & Input</h2>
          <p className="text-sm text-slate-500">Start by creating a self-baseline, then analyze new text.</p>
        </div>
        <StatusBadge status={status} />
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <label className="text-sm font-medium text-slate-600">
          User ID
          <input
            value={userId}
            onChange={(event) => setUserId(event.target.value)}
            className="mt-2 w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
            placeholder="user-123"
          />
        </label>
        <div className="text-sm text-slate-500">
          Provide a consistent identifier to keep baselines separate per user.
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="space-y-3">
          <label className="text-sm font-medium text-slate-600">Baseline samples (one per line)</label>
          <textarea
            value={baselineText}
            onChange={(event) => setBaselineText(event.target.value)}
            rows={6}
            className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
            placeholder="Paste early writing samples here, each on a new line."
          />
          <button
            type="button"
            onClick={handleBaseline}
            disabled={loading}
            className="w-full rounded-lg bg-ink px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800 disabled:opacity-60"
          >
            Create Baseline
          </button>
        </div>
        <div className="space-y-3">
          <label className="text-sm font-medium text-slate-600">Current text sample</label>
          <textarea
            value={analysisText}
            onChange={(event) => setAnalysisText(event.target.value)}
            rows={6}
            className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
            placeholder="Paste current writing sample to analyze drift."
          />
          <button
            type="button"
            onClick={handleAnalyze}
            disabled={loading}
            className="w-full rounded-lg bg-calm px-4 py-2 text-sm font-semibold text-white hover:bg-blue-500 disabled:opacity-60"
          >
            Analyze Text
          </button>
        </div>
      </div>

      {message && <div className="rounded-lg bg-slate px-3 py-2 text-sm text-slate-700">{message}</div>}
    </div>
  );
};

export default Home;
