import React from "react";
import DriftLineChart from "../charts/DriftLineChart.jsx";
import FeatureBarChart from "../charts/FeatureBarChart.jsx";

const featureLabels = {
  lexical_diversity: "Lexical richness",
  syntactic_depth: "Syntactic depth",
  semantic_richness: "Semantic richness",
  abstraction_ratio: "Abstraction",
  sentence_variance: "Sentence variability",
  lexical_sophistication: "Vocabulary sophistication",
};

const Dashboard = ({ cciScore, driftHistory, contributions, explanation }) => {
  const featureData = Object.entries(contributions || {}).map(([key, value]) => ({
    label: featureLabels[key] || key,
    value: Number(value.toFixed(3)),
  }));

  const driftData = (driftHistory || []).map((item) => ({
    index: item.index,
    cci: item.cci,
  }));

  const interpretation =
    cciScore === null ? "Awaiting data" : cciScore >= 60 ? "Sustained simplification" : "Monitoring";

  return (
    <div className="grid gap-6 lg:grid-cols-[2fr_1fr]">
      <div className="space-y-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="section-title">Cognitive Compression Index</h3>
              <p className="text-sm text-slate-500">Aggregated score (0–100) based on self-baseline drift.</p>
            </div>
            <div className="text-3xl font-semibold text-ink">{cciScore ?? "—"}</div>
          </div>
            <div className="mt-4 rounded-xl bg-slate/60 px-4 py-3 text-xs uppercase tracking-wide text-slate-600">
              Interpretation: {interpretation}
            </div>
        </div>

        <div className="card">
          <h3 className="section-title">Drift Over Time</h3>
          <p className="text-sm text-slate-500">Trend line uses the latest CCI score per sample.</p>
          <DriftLineChart data={driftData} />
        </div>

        <div className="card">
          <h3 className="section-title">Feature Degradation</h3>
          <p className="text-sm text-slate-500">Weighted contribution from each signal.</p>
          <FeatureBarChart data={featureData} />
        </div>
      </div>

      <div className="space-y-6">
        <div className="card">
          <h3 className="section-title">Explainability</h3>
          <p className="text-sm text-slate-500">Plain-language summary of the strongest shifts.</p>
          <p className="mt-4 text-sm text-slate-700">{explanation || "No explanation available yet."}</p>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
