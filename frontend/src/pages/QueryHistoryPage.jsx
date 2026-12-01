import React, { useEffect, useState } from "react";
import { Search, Eye, RefreshCw, Trash2, X } from "lucide-react";
import { api } from "../services/api";
import {
  PriorityBadge,
  SentimentBadge,
  SolutionBadge,
  StatusBadge,
} from "../components/Badges";
import { CATEGORIES, SOLUTIONS, formatDateTime } from "../utils/formatters";

export default function QueryHistoryPage({ initialSearch = "", onDataChanged }) {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState(initialSearch);
  const [category, setCategory] = useState("");
  const [solution, setSolution] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [loading, setLoading] = useState(true);
  const [selectedDetail, setSelectedDetail] = useState(null);
  const [confirmDelete, setConfirmDelete] = useState(null);
  const [actionBusy, setActionBusy] = useState(false);

  useEffect(() => {
    setSearch(initialSearch);
  }, [initialSearch]);

  const loadHistory = async () => {
    setLoading(true);
    try {
      const data = await api.getQueries({
        search,
        category,
        solution,
        date_from: dateFrom,
        page,
        page_size: 12,
      });
      setItems(data.items);
      setTotal(data.total);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, [search, category, solution, dateFrom, page]);

  const handleViewDetail = async (id) => {
    const detail = await api.getQueryDetail(id);
    setSelectedDetail(detail);
  };

  const handleReanalyze = async (id) => {
    setActionBusy(true);
    try {
      const updated = await api.reanalyzeQuery(id);
      if (selectedDetail?.query_id === id) setSelectedDetail(updated);
      await loadHistory();
      if (onDataChanged) onDataChanged();
    } finally {
      setActionBusy(false);
    }
  };

  const handleDelete = async (id) => {
    setActionBusy(true);
    try {
      await api.deleteQuery(id);
      setConfirmDelete(null);
      if (selectedDetail?.query_id === id) setSelectedDetail(null);
      await loadHistory();
      if (onDataChanged) onDataChanged();
    } finally {
      setActionBusy(false);
    }
  };

  const totalPages = Math.max(1, Math.ceil(total / 12));

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">Query History</h1>
        <p className="text-sm text-slate-500">
          Complete audit log of analysed customer queries, recommendations, and responses.
        </p>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-xs grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => {
              setPage(1);
              setSearch(e.target.value);
            }}
            placeholder="Search query, ID, intent..."
            className="w-full pl-9 pr-3 py-2 text-xs border border-slate-200 rounded-lg bg-slate-50 focus:outline-none"
          />
        </div>
        <select
          value={category}
          onChange={(e) => {
            setPage(1);
            setCategory(e.target.value);
          }}
          className="text-xs border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
        >
          <option value="">All Categories</option>
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
        <select
          value={solution}
          onChange={(e) => {
            setPage(1);
            setSolution(e.target.value);
          }}
          className="text-xs border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
        >
          <option value="">All Recommendations</option>
          {SOLUTIONS.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <input
          type="date"
          value={dateFrom}
          onChange={(e) => {
            setPage(1);
            setDateFrom(e.target.value);
          }}
          className="text-xs border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
        />
      </div>

      {/* Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wider text-slate-500 border-b border-slate-200">
                <th className="py-3 px-4">Query ID</th>
                <th className="py-3 px-4">Customer Query</th>
                <th className="py-3 px-4">Category</th>
                <th className="py-3 px-4">Sentiment</th>
                <th className="py-3 px-4">Priority</th>
                <th className="py-3 px-4">Recommendation</th>
                <th className="py-3 px-4">Confidence</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-xs">
              {loading ? (
                <tr>
                  <td colSpan={9} className="py-10 text-center text-slate-400">
                    Loading query history...
                  </td>
                </tr>
              ) : items.length === 0 ? (
                <tr>
                  <td colSpan={9} className="py-10 text-center text-slate-500">
                    No queries match your filters.
                  </td>
                </tr>
              ) : (
                items.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50/70 transition">
                    <td className="py-3 px-4 font-mono font-medium text-slate-700 whitespace-nowrap">
                      {item.query_code}
                    </td>
                    <td className="py-3 px-4 text-slate-700 max-w-xs truncate" title={item.query_text}>
                      {item.query_text}
                    </td>
                    <td className="py-3 px-4 text-slate-600 whitespace-nowrap">{item.category}</td>
                    <td className="py-3 px-4 whitespace-nowrap">
                      <SentimentBadge sentiment={item.sentiment} />
                    </td>
                    <td className="py-3 px-4 whitespace-nowrap">
                      <PriorityBadge priority={item.priority} />
                    </td>
                    <td className="py-3 px-4 whitespace-nowrap">
                      <SolutionBadge solution={item.recommended_solution} />
                    </td>
                    <td className="py-3 px-4 text-slate-600 whitespace-nowrap">
                      {Math.round(item.confidence * 100)}%
                    </td>
                    <td className="py-3 px-4 whitespace-nowrap">
                      <StatusBadge status={item.escalation_status || "Automated"} />
                    </td>
                    <td className="py-3 px-4 text-right whitespace-nowrap">
                      <div className="inline-flex items-center gap-1">
                        <button
                          onClick={() => handleViewDetail(item.id)}
                          className="p-1.5 rounded-md text-slate-500 hover:text-indigo-600 hover:bg-indigo-50"
                          title="View Full Analysis"
                        >
                          <Eye className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => handleReanalyze(item.id)}
                          disabled={actionBusy}
                          className="p-1.5 rounded-md text-slate-500 hover:text-emerald-600 hover:bg-emerald-50"
                          title="Reanalyze Query"
                        >
                          <RefreshCw className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => setConfirmDelete(item)}
                          className="p-1.5 rounded-md text-slate-500 hover:text-red-600 hover:bg-red-50"
                          title="Delete Record"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        <div className="px-4 py-3 border-t border-slate-200 flex items-center justify-between text-xs text-slate-500">
          <span>
            Showing {items.length} of {total} records
          </span>
          <div className="flex items-center gap-2">
            <button
              disabled={page <= 1}
              onClick={() => setPage((p) => p - 1)}
              className="px-2.5 py-1 rounded border border-slate-200 disabled:opacity-40 hover:bg-slate-50"
            >
              Previous
            </button>
            <span>
              Page {page} of {totalPages}
            </span>
            <button
              disabled={page >= totalPages}
              onClick={() => setPage((p) => p + 1)}
              className="px-2.5 py-1 rounded border border-slate-200 disabled:opacity-40 hover:bg-slate-50"
            >
              Next
            </button>
          </div>
        </div>
      </div>

      {/* Full Analysis Modal */}
      {selectedDetail && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto p-6 space-y-4 shadow-xl">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <h3 className="text-base font-semibold text-slate-900">
                  Analysis Details · {selectedDetail.query_code}
                </h3>
                <p className="text-xs text-slate-500">{formatDateTime(selectedDetail.created_at)}</p>
              </div>
              <button
                onClick={() => setSelectedDetail(null)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-sm text-slate-800">
              {selectedDetail.query_text}
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
              <div>
                <span className="text-slate-400">Category:</span>{" "}
                <span className="font-semibold">{selectedDetail.category}</span>
              </div>
              <div>
                <span className="text-slate-400">Intent:</span>{" "}
                <span className="font-semibold">{selectedDetail.intent}</span>
              </div>
              <div>
                <span className="text-slate-400">Method:</span>{" "}
                <span className="font-semibold">{selectedDetail.analysis_method}</span>
              </div>
              <div>
                <span className="text-slate-400">Sentiment:</span>{" "}
                <SentimentBadge sentiment={selectedDetail.sentiment} />
              </div>
              <div>
                <span className="text-slate-400">Priority:</span>{" "}
                <PriorityBadge priority={selectedDetail.priority} />
              </div>
              <div>
                <span className="text-slate-400">Solution:</span>{" "}
                <SolutionBadge solution={selectedDetail.recommended_solution} />
              </div>
            </div>

            <div className="text-xs space-y-2">
              <div className="font-semibold text-slate-700">Explanation</div>
              <p className="text-slate-600">{selectedDetail.explanation}</p>
            </div>

            <div className="text-xs space-y-1.5">
              <div className="font-semibold text-slate-700">Generated Customer Response</div>
              <div className="p-3 rounded-lg bg-indigo-50/50 border border-indigo-100 text-slate-700">
                {selectedDetail.customer_response}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {confirmDelete && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl max-w-sm w-full p-5 space-y-4 shadow-xl">
            <h3 className="text-sm font-semibold text-slate-900">Delete Query Record?</h3>
            <p className="text-xs text-slate-600">
              This will permanently remove <span className="font-mono font-semibold">{confirmDelete.query_code}</span>{" "}
              and any linked escalation case.
            </p>
            <div className="flex justify-end gap-2">
              <button
                onClick={() => setConfirmDelete(null)}
                className="px-3 py-1.5 text-xs rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                disabled={actionBusy}
                onClick={() => handleDelete(confirmDelete.id)}
                className="px-3 py-1.5 text-xs rounded-lg bg-red-600 text-white hover:bg-red-700"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
