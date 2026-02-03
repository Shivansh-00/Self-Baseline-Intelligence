import React, { useState } from "react";
import Home from "./pages/Home.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import EthicsPanel from "./components/EthicsPanel.jsx";
import { getCci, getDrift, getExplain } from "./services/api.js";

const App = () => {
  const [cciScore, setCciScore] = useState(null);
  const [driftHistory, setDriftHistory] = useState([]);
  const [contributions, setContributions] = useState({});
  const [explanation, setExplanation] = useState("");

  const handleBaselineCreated = () => {
    setCciScore(null);
    setDriftHistory([]);
    setContributions({});
    setExplanation("");
  };

  const handleAnalysis = async (data, userId) => {
    setCciScore(Math.round(data.cci.score));
    setContributions(data.cci.contributions);
    setExplanation(data.explanation.narrative);

    const [cciData, driftData, explainData] = await Promise.all([
      getCci(userId),
      getDrift(userId),
      getExplain(userId),
    ]);

    setCciScore(Math.round(cciData.latest.score));
    const history = driftData.history.map((item, index) => ({
      index: item.index,
      cci: cciData.history[index]?.score ?? cciData.latest.score,
    }));
    setDriftHistory(history);
    setExplanation(explainData.explanation.narrative);
  };

  return (
    <div className="min-h-screen bg-mist text-ink">
      <header className="border-b border-slate/60 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
          <div>
            <h1 className="text-2xl font-semibold">Self-Baseline Intelligence</h1>
            <p className="text-sm text-slate-500">Detecting cognitive compression from personal language drift.</p>
          </div>
          <span className="badge">Research Preview</span>
        </div>
      </header>

      <main className="mx-auto max-w-6xl space-y-8 px-6 py-8">
        <Home onAnalysis={handleAnalysis} onBaselineCreated={handleBaselineCreated} />
        <Dashboard
          cciScore={cciScore}
          driftHistory={driftHistory}
          contributions={contributions}
          explanation={explanation}
        />
        <EthicsPanel />
      </main>
    </div>
  );
};

export default App;
