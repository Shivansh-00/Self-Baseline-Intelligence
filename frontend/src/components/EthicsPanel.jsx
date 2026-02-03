import React from "react";

const EthicsPanel = () => {
  return (
    <div className="card space-y-3">
      <h3 className="section-title">Ethics & Privacy</h3>
      <ul className="space-y-2 text-sm text-slate-600">
        <li>• No content is stored; only temporary numeric metrics are kept in memory.</li>
        <li>• Each user is compared only against their own baseline language profile.</li>
        <li>• This tool is not a medical diagnosis and should not be used for clinical decisions.</li>
      </ul>
    </div>
  );
};

export default EthicsPanel;
