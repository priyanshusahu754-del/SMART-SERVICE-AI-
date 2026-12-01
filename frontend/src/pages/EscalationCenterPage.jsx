import React, { useEffect, useState } from "react";
import { ShieldAlert, Search, MessageSquarePlus, X, Clock } from "lucide-react";
import { api } from "../services/api";
import { PriorityBadge, SentimentBadge, StatusBadge } from "../components/Badges";
import { ESCALATION_STATUSES, PRIORITIES, formatDateTime, formatShortDate } from "../utils/formatters";

export default function EscalationCenterPage({ onEscalationUpdated }) {
  const [cases, setCases] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [priorityFilter, setPriorityFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [search, setSearch] = useState("");
  const [selectedCase, setSelectedCase] = useState(null);
  const [noteText, setNoteText] = useState("");
  const [saving, setSaving] = useState(false);

  const loadData = async () => {
    setLoading(true);
    try {
      const [escData, settingsData] = await Promise.all([
        api.getEscalations({ priority: priorityFilter, status: statusFilter, search }),
        api.getSettings(),
      ]);
      setCases(escData);
      setDepartments(settingsData.departments || []);
      if (selectedCase) {
        const refreshed = escData.find((c) => c.id === selectedCase.id);
        if (refreshed) setSelectedCase(refreshed);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [priorityFilter, statusFilter, search]);

  const handleUpdateField = async (patch) => {
    if (!selectedCase) return;
    setSaving(true);
    try {
      const updated = await api.updateEscalation(selectedCase.id, patch);
      setSelectedCase(updated);
      setCases((prev) => prev.map((c) => (c.id === updated.id ? updated : c)));
      if (onEscalationUpdated) onEscalationUpdated();
    } finally {
      setSaving(false);
    }
  };

  const handleAddNote = async (e) => {
    e.preventDefault();
    if (!selectedCase || !noteText.trim()) return;
    setSaving(true);
    try {
      await api.addEscalationNote(selectedCase.id, {
        author_name: "Sarah Mitchell",
        note_text: noteText.trim(),
      });
      setNoteText("");
      await loadData();
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">Smart Escalation Center</h1>
          <p className="text-sm text-slate-500">
            Manage sensitive, high-priority, and security-flagged cases requiring human intervention.
          </p>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search case ID, reason, or query..."
            className="w-full pl-9 pr-3 py-2 text-xs border border-slate-200 rounded-lg bg-slate-50 focus:outline-none"
          />
        </div>
        <select
          value={priorityFilter}
          onChange={(e) => setPriorityFilter(e.target.value)}
          className="text-xs border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
        >
          <option value="">All Urgencies</option>
          {PRIORITIES.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="text-xs border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
        >
          <option value="">All Statuses</option>
          {ESCALATION_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>

      {/* Escalations Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wider text-slate-500 border-b border-slate-200">
                <th className="py-3 px-4">Case ID</th>
                <th className="py-3 px-4">Customer Query</th>
                <th className="py-3 px-4">Category</th>
                <th className="py-3 px-4">Escalation Reason</th>
                <th className="py-3 px-4">Priority</th>
                <th className="py-3 px-4">Assigned Dept</th>
                <th className="py-3 px-4">Created</th>
                <th className="py-3 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-xs">
              {loading ? (
                <tr>
                  <td colSpan={8} className="py-10 text-center text-slate-400">
                    Loading escalation cases...
                  </td>
                </tr>
              ) : cases.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-10 text-center text-slate-500">
                    No escalation cases match your filter.
                  </td>
                </tr>
              ) : (
                cases.map((c) => {
                  const isCritical = c.priority === "Critical";
                  const isHigh = c.priority === "High";
                  return (
                    <tr
                      key={c.id}
                      onClick={() => setSelectedCase(c)}
                      className={`cursor-pointer transition ${
                        isCritical
                          ? "bg-red-50/50 hover:bg-red-50"
                          : isHigh
                          ? "bg-orange-50/30 hover:bg-orange-50/60"
                          : "hover:bg-slate-50"
                      }`}
                    >
                      <td className="py-3 px-4 font-mono font-semibold text-slate-800 whitespace-nowrap">
                        <div className="flex items-center gap-1.5">
                          {(isCritical || isHigh) && (
                            <ShieldAlert
                              className={`w-3.5 h-3.5 ${
                                isCritical ? "text-red-600" : "text-orange-500"
                              }`}
                            />
                          )}
                          {c.case_code}
                        </div>
                      </td>
                      <td className="py-3 px-4 text-slate-700 max-w-xs truncate">{c.query_text}</td>
                      <td className="py-3 px-4 text-slate-600 whitespace-nowrap">{c.category}</td>
                      <td className="py-3 px-4 text-slate-600 max-w-xs truncate">
                        {c.escalation_reason}
                      </td>
                      <td className="py-3 px-4 whitespace-nowrap">
                        <PriorityBadge priority={c.priority} />
                      </td>
                      <td className="py-3 px-4 text-slate-700 whitespace-nowrap">
                        {c.assigned_department}
                      </td>
                      <td className="py-3 px-4 text-slate-500 whitespace-nowrap">
                        {formatShortDate(c.created_at)}
                      </td>
                      <td className="py-3 px-4 whitespace-nowrap">
                        <StatusBadge status={c.status} />
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Case Detail Drawer / Modal */}
      {selectedCase && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex justify-end">
          <div className="bg-white w-full max-w-xl h-full overflow-y-auto p-6 space-y-5 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-200 pb-3">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-sm font-semibold text-slate-900">
                    {selectedCase.case_code}
                  </span>
                  <PriorityBadge priority={selectedCase.priority} />
                  <StatusBadge status={selectedCase.status} />
                </div>
                <p className="text-xs text-slate-500 mt-0.5">
                  Linked Query: {selectedCase.query_code} · {formatDateTime(selectedCase.created_at)}
                </p>
              </div>
              <button
                onClick={() => setSelectedCase(null)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-2">
              <div className="text-xs font-semibold text-slate-700">Customer Query</div>
              <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-sm text-slate-800">
                {selectedCase.query_text}
              </div>
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <span>Source: {selectedCase.source}</span>
                <span>·</span>
                <span>Sentiment:</span>
                <SentimentBadge sentiment={selectedCase.sentiment} />
              </div>
            </div>

            <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-xs text-red-800">
              <span className="font-semibold">Escalation Trigger: </span>
              {selectedCase.escalation_reason}
            </div>

            {selectedCase.suggested_employee_action && (
              <div className="p-3 rounded-lg bg-indigo-50 border border-indigo-200 text-xs text-indigo-900">
                <span className="font-semibold">Suggested Employee Action: </span>
                {selectedCase.suggested_employee_action}
              </div>
            )}

            {/* Controls */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-1">
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">Status</label>
                <select
                  disabled={saving}
                  value={selectedCase.status}
                  onChange={(e) => handleUpdateField({ status: e.target.value })}
                  className="w-full text-xs border border-slate-200 rounded-lg px-2.5 py-2 bg-white"
                >
                  {ESCALATION_STATUSES.map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Priority
                </label>
                <select
                  disabled={saving}
                  value={selectedCase.priority}
                  onChange={(e) => handleUpdateField({ priority: e.target.value })}
                  className="w-full text-xs border border-slate-200 rounded-lg px-2.5 py-2 bg-white"
                >
                  {PRIORITIES.map((p) => (
                    <option key={p} value={p}>
                      {p}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Department
                </label>
                <select
                  disabled={saving}
                  value={selectedCase.assigned_department}
                  onChange={(e) => handleUpdateField({ assigned_department: e.target.value })}
                  className="w-full text-xs border border-slate-200 rounded-lg px-2.5 py-2 bg-white"
                >
                  {departments.map((d) => (
                    <option key={d.id} value={d.name}>
                      {d.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Internal Notes */}
            <div className="space-y-3 pt-2 border-t border-slate-200">
              <div className="text-xs font-semibold text-slate-800">Internal Manager Notes</div>
              <form onSubmit={handleAddNote} className="flex gap-2">
                <input
                  type="text"
                  value={noteText}
                  onChange={(e) => setNoteText(e.target.value)}
                  placeholder="Add an internal investigation note..."
                  className="flex-1 text-xs border border-slate-200 rounded-lg px-3 py-2 bg-slate-50 focus:outline-none"
                />
                <button
                  type="submit"
                  disabled={saving || !noteText.trim()}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-indigo-600 text-white text-xs font-medium hover:bg-indigo-700 disabled:opacity-50"
                >
                  <MessageSquarePlus className="w-3.5 h-3.5" />
                  Add
                </button>
              </form>
              <div className="space-y-2">
                {selectedCase.notes.length === 0 ? (
                  <p className="text-xs text-slate-400">No internal notes yet.</p>
                ) : (
                  selectedCase.notes.map((n) => (
                    <div key={n.id} className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 text-xs">
                      <div className="flex justify-between text-[11px] text-slate-500">
                        <span className="font-semibold text-slate-700">{n.author_name}</span>
                        <span>{formatDateTime(n.created_at)}</span>
                      </div>
                      <p className="text-slate-700 mt-1">{n.note_text}</p>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* Escalation History */}
            <div className="space-y-2 pt-2 border-t border-slate-200">
              <div className="text-xs font-semibold text-slate-800 flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5 text-slate-400" />
                Escalation History
              </div>
              <div className="space-y-2">
                {selectedCase.history.map((h) => (
                  <div key={h.id} className="text-xs border-l-2 border-indigo-200 pl-3 py-0.5">
                    <div className="font-medium text-slate-800">{h.action}</div>
                    <div className="text-slate-500 text-[11px]">{h.details}</div>
                    <div className="text-slate-400 text-[10px]">
                      {h.actor} · {formatDateTime(h.created_at)}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
