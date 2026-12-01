import React, { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  AreaChart,
  Area,
  CartesianGrid,
  Legend,
} from "recharts";
import {
  MessageSquareText,
  Bot,
  Workflow,
  Users,
  AlertTriangle,
  Percent,
  Search,
  RefreshCw,
} from "lucide-react";
import { api } from "../services/api";
import { PriorityBadge, SolutionBadge, StatusBadge } from "../components/Badges";
import { CATEGORIES, formatShortDate } from "../utils/formatters";

const SOLUTION_COLORS = {
  "AI Chatbot": "#2563eb",
  "Rule-Based Automation": "#10b981",
  "Human Support": "#7c3aed",
};

const PRIORITY_COLORS = {
  Low: "#64748b",
  Medium: "#f59e0b",
  High: "#f97316",
  Critical: "#ef4444",
};

const SENTIMENT_COLORS = {
  Positive: "#10b981",
  Neutral: "#64748b",
  Negative: "#f97316",
  "Very Negative": "#ef4444",
};

export default function OverviewPage({ onOpenAnalyzer, onOpenEscalations }) {
  const [stats, setStats] = useState(null);
  const [includeDemo, setIncludeDemo] = useState(true);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [tableSearch, setTableSearch] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");

  const loadStats = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await api.getDashboardStats(includeDemo);
      setStats(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadStats();
  }, [includeDemo]);

  const filteredRecent = (stats?.recent_analyses || []).filter((item) => {
    const matchesSearch =
      !tableSearch ||
      item.query_text.toLowerCase().includes(tableSearch.toLowerCase()) ||
      item.query_code.toLowerCase().includes(tableSearch.toLowerCase()) ||
      item.intent.toLowerCase().includes(tableSearch.toLowerCase());
    const matchesCat = !categoryFilter || item.category === categoryFilter;
    return matchesSearch && matchesCat;
  });

  if (loading && !stats) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
          {[...Array(6)].map((_, idx) => (
            <div key={idx} className="h-28 bg-white rounded-xl border border-slate-200 animate-pulse" />
          ))}
        </div>
        <div className="h-72 bg-white rounded-xl border border-slate-200 animate-pulse" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-700 rounded-xl p-4 text-sm">
        Failed to load dashboard statistics: {error}
      </div>
    );
  }

  const kpis = [
    {
      label: "Total Queries Analysed",
      value: stats.total_queries,
      sub: `${stats.real_queries} live · ${stats.demo_queries} demo`,
      icon: MessageSquareText,
      accent: "text-slate-700 bg-slate-100",
    },
    {
      label: "Chatbot Recommended",
      value: stats.chatbot_recommended,
      sub: "FAQ & instant info",
      icon: Bot,
      accent: "text-blue-600 bg-blue-50",
    },
    {
      label: "Automation Recommended",
      value: stats.automation_recommended,
      sub: "Rule-based workflows",
      icon: Workflow,
      accent: "text-emerald-600 bg-emerald-50",
    },
    {
      label: "Human Support Required",
      value: stats.human_support_required,
      sub: "Specialist review",
      icon: Users,
      accent: "text-violet-600 bg-violet-50",
    },
    {
      label: "High-Priority Cases",
      value: stats.high_priority_cases,
      sub: "High & Critical",
      icon: AlertTriangle,
      accent: "text-red-600 bg-red-50",
    },
    {
      label: "Automation Potential",
      value: `${stats.estimated_automation_potential_pct}%`,
      sub: "Chatbot + Rule-Based",
      icon: Percent,
      accent: "text-indigo-600 bg-indigo-50",
    },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">Executive Dashboard</h1>
          <p className="text-sm text-slate-500">
            Real-time customer service classification, automation opportunities, and escalations.
          </p>
        </div>
        <div className="flex items-center gap-2.5 flex-wrap">
          <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-600 bg-white border border-slate-200 px-3 py-1.5 rounded-lg cursor-pointer">
            <input
              type="checkbox"
              checked={includeDemo}
              onChange={(e) => setIncludeDemo(e.target.checked)}
              className="rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
            />
            Include Demo Seed Data
          </label>
          <button
            onClick={loadStats}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white border border-slate-200 rounded-lg text-slate-700 hover:bg-slate-50 transition"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            Refresh
          </button>
          <button
            onClick={onOpenAnalyzer}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-medium bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition shadow-sm"
          >
            Analyze New Query
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {kpis.map((kpi) => {
          const Icon = kpi.icon;
          return (
            <div
              key={kpi.label}
              className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs hover:shadow-sm transition"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-slate-500">{kpi.label}</span>
                <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${kpi.accent}`}>
                  <Icon className="w-4 h-4" />
                </div>
              </div>
              <div className="mt-2.5 text-2xl font-semibold text-slate-900">{kpi.value}</div>
              <div className="mt-1 text-[11px] text-slate-400">{kpi.sub}</div>
            </div>
          );
        })}
      </div>

      {stats.total_queries === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-10 text-center">
          <p className="text-sm font-medium text-slate-700">No query records match the current filter.</p>
          <p className="text-xs text-slate-500 mt-1">
            Enable Demo Seed Data or analyze a new customer query to populate dashboard metrics.
          </p>
        </div>
      ) : (
        <>
          {/* Charts Row 1 */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            {/* A. Query Distribution by Category */}
            <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
              <h2 className="text-sm font-semibold text-slate-800 mb-4">
                Query Distribution by Category
              </h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={stats.category_distribution} layout="vertical" margin={{ left: 20, right: 16 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                    <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11, fill: "#64748b" }} />
                    <YAxis
                      dataKey="name"
                      type="category"
                      width={130}
                      tick={{ fontSize: 11, fill: "#334155" }}
                    />
                    <Tooltip />
                    <Bar dataKey="value" name="Queries" fill="#4f46e5" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* B. Solution Recommendation Distribution */}
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
              <h2 className="text-sm font-semibold text-slate-800 mb-4">
                Solution Recommendation Split
              </h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={stats.solution_distribution}
                      dataKey="value"
                      nameKey="name"
                      innerRadius={52}
                      outerRadius={80}
                      paddingAngle={3}
                    >
                      {stats.solution_distribution.map((entry) => (
                        <Cell
                          key={entry.name}
                          fill={SOLUTION_COLORS[entry.name] || "#64748b"}
                        />
                      ))}
                    </Pie>
                    <Tooltip />
                    <Legend wrapperStyle={{ fontSize: "12px" }} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Charts Row 2 */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            {/* C. Priority Distribution */}
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
              <h2 className="text-sm font-semibold text-slate-800 mb-4">Priority Distribution</h2>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={stats.priority_distribution}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                    <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#475569" }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip />
                    <Bar dataKey="value" name="Cases" radius={[4, 4, 0, 0]}>
                      {stats.priority_distribution.map((entry) => (
                        <Cell key={entry.name} fill={PRIORITY_COLORS[entry.name] || "#64748b"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* D. Sentiment Analysis */}
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
              <h2 className="text-sm font-semibold text-slate-800 mb-4">Sentiment Analysis</h2>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={stats.sentiment_distribution}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                    <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#475569" }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip />
                    <Bar dataKey="value" name="Queries" radius={[4, 4, 0, 0]}>
                      {stats.sentiment_distribution.map((entry) => (
                        <Cell key={entry.name} fill={SENTIMENT_COLORS[entry.name] || "#64748b"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* E. Recent Query Activity */}
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
              <h2 className="text-sm font-semibold text-slate-800 mb-4">Recent Query Activity</h2>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={stats.recent_activity}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                    <XAxis dataKey="date" tick={{ fontSize: 10, fill: "#64748b" }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#64748b" }} />
                    <Tooltip />
                    <Area
                      type="monotone"
                      dataKey="total"
                      name="Total"
                      stroke="#4f46e5"
                      fill="#e0e7ff"
                    />
                    <Area
                      type="monotone"
                      dataKey="automated"
                      name="Automated"
                      stroke="#10b981"
                      fill="#d1fae5"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </>
      )}

      {/* Recent Analyses Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-xs overflow-hidden">
        <div className="p-4 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-sm font-semibold text-slate-800">Recent Analyses</h2>
            <p className="text-xs text-slate-500">Latest customer queries evaluated by SmartService AI</p>
          </div>
          <div className="flex items-center gap-2 flex-wrap">
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={tableSearch}
                onChange={(e) => setTableSearch(e.target.value)}
                placeholder="Filter recent..."
                className="pl-8 pr-3 py-1.5 text-xs border border-slate-200 rounded-lg bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
              />
            </div>
            <select
              value={categoryFilter}
              onChange={(e) => setCategoryFilter(e.target.value)}
              className="text-xs border border-slate-200 rounded-lg px-2.5 py-1.5 bg-slate-50 text-slate-700 focus:outline-none"
            >
              <option value="">All Categories</option>
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wider text-slate-500 border-b border-slate-200">
                <th className="py-3 px-4">Query ID</th>
                <th className="py-3 px-4">Customer Query</th>
                <th className="py-3 px-4">Category</th>
                <th className="py-3 px-4">Recommended Solution</th>
                <th className="py-3 px-4">Priority</th>
                <th className="py-3 px-4">Analysis Date</th>
                <th className="py-3 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-xs">
              {filteredRecent.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-slate-500">
                    No matching analyses found.
                  </td>
                </tr>
              ) : (
                filteredRecent.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50/70 transition">
                    <td className="py-3 px-4 font-mono font-medium text-slate-700 whitespace-nowrap">
                      {item.query_code}
                      {item.is_demo && (
                        <span className="ml-1.5 text-[10px] px-1.5 py-0.5 rounded bg-slate-100 text-slate-500 font-sans">
                          Demo
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-4 text-slate-700 max-w-xs truncate" title={item.query_text}>
                      {item.query_text}
                    </td>
                    <td className="py-3 px-4 text-slate-600 whitespace-nowrap">{item.category}</td>
                    <td className="py-3 px-4 whitespace-nowrap">
                      <SolutionBadge solution={item.recommended_solution} />
                    </td>
                    <td className="py-3 px-4 whitespace-nowrap">
                      <PriorityBadge priority={item.priority} />
                    </td>
                    <td className="py-3 px-4 text-slate-500 whitespace-nowrap">
                      {formatShortDate(item.created_at)}
                    </td>
                    <td className="py-3 px-4 whitespace-nowrap">
                      {item.escalation_status ? (
                        <button onClick={onOpenEscalations} title="View in Escalation Center">
                          <StatusBadge status={item.escalation_status} />
                        </button>
                      ) : (
                        <StatusBadge status="Automated" />
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
