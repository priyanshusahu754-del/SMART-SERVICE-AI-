import React, { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Legend,
} from "recharts";
import { Zap, Bot, Workflow, Users, Info } from "lucide-react";
import { api } from "../services/api";

export default function AutomationInsightsPage() {
  const [data, setData] = useState(null);
  const [includeDemo, setIncludeDemo] = useState(true);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .getAutomationInsights(includeDemo)
      .then(setData)
      .finally(() => setLoading(false));
  }, [includeDemo]);

  if (loading && !data) {
    return <div className="h-64 bg-white rounded-xl border border-slate-200 animate-pulse" />;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">Automation Insights</h1>
          <p className="text-sm text-slate-500">
            Identify which customer service categories can be safely automated vs. handled by specialists.
          </p>
        </div>
        <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-600 bg-white border border-slate-200 px-3 py-1.5 rounded-lg cursor-pointer">
          <input
            type="checkbox"
            checked={includeDemo}
            onChange={(e) => setIncludeDemo(e.target.checked)}
            className="rounded border-slate-300 text-indigo-600"
          />
          Include Demo Seed Data
        </label>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span>Suitable for Automation</span>
            <Zap className="w-4 h-4 text-indigo-600" />
          </div>
          <div className="mt-2 text-2xl font-semibold text-slate-900">
            {data.suitable_for_automation}{" "}
            <span className="text-sm font-medium text-indigo-600">
              ({data.automation_percentage}%)
            </span>
          </div>
          <div className="text-[11px] text-slate-400 mt-1">
            Out of {data.total_queries} total queries
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span>AI Chatbot Suitable</span>
            <Bot className="w-4 h-4 text-blue-600" />
          </div>
          <div className="mt-2 text-2xl font-semibold text-slate-900">{data.chatbot_suitable}</div>
          <div className="text-[11px] text-slate-400 mt-1">FAQs & general guidance</div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span>Rule-Based Automation</span>
            <Workflow className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="mt-2 text-2xl font-semibold text-slate-900">
            {data.rule_automation_suitable}
          </div>
          <div className="text-[11px] text-slate-400 mt-1">Predictable workflows</div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span>Human Intervention Required</span>
            <Users className="w-4 h-4 text-violet-600" />
          </div>
          <div className="mt-2 text-2xl font-semibold text-slate-900">{data.human_required}</div>
          <div className="text-[11px] text-slate-400 mt-1">Disputes, fraud & complex cases</div>
        </div>
      </div>

      {/* Explicit Assumption Banner */}
      <div className="bg-indigo-50/70 border border-indigo-200 rounded-xl p-4 flex items-start gap-3 text-xs text-indigo-900">
        <Info className="w-4 h-4 text-indigo-600 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold">Modeled Efficiency Estimate: </span>
          Based on your configured Settings assumptions (
          {data.assumptions.minutes_saved_per_automated_query} minutes saved per automated query at
          \${data.assumptions.hourly_support_cost_usd}/hour), automating {data.suitable_for_automation}{" "}
          eligible queries saves approximately{" "}
          <span className="font-semibold">{data.assumptions.estimated_hours_saved} agent hours</span>{" "}
          (\${data.assumptions.estimated_cost_savings_usd}).
        </div>
      </div>

      {/* Opportunity Chart */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
        <h2 className="text-sm font-semibold text-slate-800 mb-4">
          Automation Opportunity by Category
        </h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.category_opportunities} margin={{ left: 10, right: 10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="category" tick={{ fontSize: 10, fill: "#475569" }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#64748b" }} />
              <Tooltip />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              <Bar dataKey="chatbot" name="AI Chatbot" stackId="a" fill="#2563eb" />
              <Bar dataKey="rule_automation" name="Rule Automation" stackId="a" fill="#10b981" />
              <Bar dataKey="human" name="Human Support" stackId="a" fill="#7c3aed" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Category Breakdown with Rationale */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {data.category_opportunities.map((cat) => (
          <div key={cat.category} className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs">
            <div className="flex items-center justify-between gap-2">
              <h3 className="text-sm font-semibold text-slate-900">{cat.category}</h3>
              <span
                className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full ${
                  cat.automation_percentage >= 70
                    ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                    : cat.automation_percentage >= 30
                    ? "bg-amber-50 text-amber-700 border border-amber-200"
                    : "bg-red-50 text-red-700 border border-red-200"
                }`}
              >
                {cat.potential_level} ({cat.automation_percentage}%)
              </span>
            </div>
            <p className="text-xs text-slate-600 mt-2 leading-relaxed">{cat.rationale}</p>
            <div className="mt-3 pt-2 border-t border-slate-100 flex items-center gap-4 text-[11px] text-slate-500">
              <span>Total: {cat.total}</span>
              <span>Chatbot: {cat.chatbot}</span>
              <span>Rule Auto: {cat.rule_automation}</span>
              <span>Human: {cat.human}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
