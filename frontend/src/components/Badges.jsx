import React from "react";

export function SolutionBadge({ solution }) {
  const styles = {
    "AI Chatbot": "bg-blue-50 text-blue-700 border-blue-200",
    "Rule-Based Automation": "bg-emerald-50 text-emerald-700 border-emerald-200",
    "Human Support": "bg-violet-50 text-violet-700 border-violet-200",
  };
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${
        styles[solution] || "bg-slate-100 text-slate-700 border-slate-200"
      }`}
    >
      {solution}
    </span>
  );
}

export function PriorityBadge({ priority }) {
  const styles = {
    Low: "bg-slate-100 text-slate-700 border-slate-200",
    Medium: "bg-amber-50 text-amber-700 border-amber-200",
    High: "bg-orange-50 text-orange-700 border-orange-200",
    Critical: "bg-red-50 text-red-700 border-red-200 font-semibold",
  };
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${
        styles[priority] || styles.Low
      }`}
    >
      {priority}
    </span>
  );
}

export function SentimentBadge({ sentiment }) {
  const styles = {
    Positive: "bg-emerald-50 text-emerald-700 border-emerald-200",
    Neutral: "bg-slate-100 text-slate-700 border-slate-200",
    Negative: "bg-orange-50 text-orange-700 border-orange-200",
    "Very Negative": "bg-red-50 text-red-700 border-red-200",
  };
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${
        styles[sentiment] || styles.Neutral
      }`}
    >
      {sentiment}
    </span>
  );
}

export function StatusBadge({ status }) {
  const styles = {
    Pending: "bg-amber-50 text-amber-700 border-amber-200",
    "In Review": "bg-blue-50 text-blue-700 border-blue-200",
    Assigned: "bg-indigo-50 text-indigo-700 border-indigo-200",
    Resolved: "bg-emerald-50 text-emerald-700 border-emerald-200",
    Closed: "bg-slate-100 text-slate-600 border-slate-200",
    Automated: "bg-emerald-50 text-emerald-700 border-emerald-200",
  };
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${
        styles[status] || "bg-slate-100 text-slate-700 border-slate-200"
      }`}
    >
      {status}
    </span>
  );
}
