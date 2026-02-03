import React from "react";

const StatusBadge = ({ status }) => {
  const label = status === "baseline" ? "Baseline Ready" : "Analysis Ready";
  return <span className="badge">{label}</span>;
};

export default StatusBadge;
