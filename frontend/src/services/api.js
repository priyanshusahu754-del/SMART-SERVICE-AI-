const API_BASE = "/api";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (res.status === 204) return null;

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

export const api = {
  health: () => request("/health"),

  // Dashboard
  getDashboardStats: (includeDemo = true) =>
    request(`/dashboard/stats?include_demo=${includeDemo}`),

  // Query Analyzer
  analyzeQuery: (payload) =>
    request("/analyze", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  regenerateResponse: (queryId, responseStyle) =>
    request(`/queries/${queryId}/regenerate-response`, {
      method: "POST",
      body: JSON.stringify({ response_style: responseStyle }),
    }),

  // Query History
  getQueries: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") qs.append(k, String(v));
    });
    return request(`/queries?${qs.toString()}`);
  },
  getQueryDetail: (id) => request(`/queries/${id}`),
  reanalyzeQuery: (id) => request(`/queries/${id}/reanalyze`, { method: "POST" }),
  deleteQuery: (id) => request(`/queries/${id}`, { method: "DELETE" }),

  // Escalations
  getEscalations: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") qs.append(k, String(v));
    });
    return request(`/escalations?${qs.toString()}`);
  },
  updateEscalation: (id, payload) =>
    request(`/escalations/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  addEscalationNote: (id, payload) =>
    request(`/escalations/${id}/notes`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // Analytics & Insights
  getAnalytics: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") qs.append(k, String(v));
    });
    return request(`/analytics?${qs.toString()}`);
  },
  getAutomationInsights: (includeDemo = true) =>
    request(`/analytics/automation-insights?include_demo=${includeDemo}`),
  getExportCsvUrl: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") qs.append(k, String(v));
    });
    return `${API_BASE}/analytics/export?${qs.toString()}`;
  },

  // Scenarios
  getScenarios: (industry = "") =>
    request(`/scenarios${industry ? `?industry=${encodeURIComponent(industry)}` : ""}`),

  // Settings
  getSettings: () => request("/settings"),
  updateSettings: (payload) =>
    request("/settings", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  createDepartment: (payload) =>
    request("/settings/departments", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};
