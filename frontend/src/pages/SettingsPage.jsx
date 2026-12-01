import React, { useEffect, useState } from "react";
import { Save, Plus, ShieldCheck, KeyRound } from "lucide-react";
import { api } from "../services/api";
import { RESPONSE_STYLES } from "../utils/formatters";

export default function SettingsPage({ onSettingsUpdated }) {
  const [form, setForm] = useState(null);
  const [saving, setSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState("");
  const [newDeptName, setNewDeptName] = useState("");
  const [newDeptSla, setNewDeptSla] = useState(12);
  const [error, setError] = useState("");

  const loadSettings = async () => {
    const data = await api.getSettings();
    setForm(data);
  };

  useEffect(() => {
    loadSettings();
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSavedMsg("");
    setError("");
    try {
      const updated = await api.updateSettings({
        ai_provider: form.ai_provider,
        ai_model: form.ai_model,
        confidence_threshold: Number(form.confidence_threshold),
        escalation_sensitivity: form.escalation_sensitivity,
        auto_escalate_negative_high: form.auto_escalate_negative_high,
        default_response_style: form.default_response_style,
        estimated_minutes_saved_per_auto: Number(form.estimated_minutes_saved_per_auto),
        hourly_support_cost_usd: Number(form.hourly_support_cost_usd),
        user_name: form.user_name,
        user_email: form.user_email,
        user_role: form.user_role,
      });
      setForm(updated);
      setSavedMsg("Settings saved successfully.");
      if (onSettingsUpdated) onSettingsUpdated(updated);
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleAddDepartment = async (e) => {
    e.preventDefault();
    if (!newDeptName.trim()) return;
    setError("");
    try {
      await api.createDepartment({
        name: newDeptName.trim(),
        sla_hours: Number(newDeptSla),
      });
      setNewDeptName("");
      await loadSettings();
    } catch (err) {
      setError(err.message);
    }
  };

  if (!form) {
    return <div className="h-64 bg-white rounded-xl border border-slate-200 animate-pulse" />;
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">Settings & Governance</h1>
        <p className="text-sm text-slate-500">
          Configure AI engine thresholds, escalation sensitivity, departments, and manager profile.
        </p>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-xs text-red-700">
          {error}
        </div>
      )}
      {savedMsg && (
        <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-700">
          {savedMsg}
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-6">
        {/* AI Provider Configuration */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-800">AI Provider & Engine</h2>
            <span
              className={`inline-flex items-center gap-1.5 text-xs px-2.5 py-1 rounded-full font-medium ${
                form.ai_key_configured
                  ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                  : "bg-amber-50 text-amber-700 border border-amber-200"
              }`}
            >
              <KeyRound className="w-3.5 h-3.5" />
              {form.ai_key_configured
                ? "API Key Configured via Environment"
                : "No API Key (Using Rule-Based Fallback)"}
            </span>
          </div>

          <p className="text-xs text-slate-500">
            API keys are managed securely on the server via environment variables (<code>GEMINI_API_KEY</code>)
            and are never exposed in the browser.
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div>
              <label className="block font-medium text-slate-700 mb-1">AI Provider</label>
              <select
                value={form.ai_provider}
                onChange={(e) => setForm({ ...form, ai_provider: e.target.value })}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
              >
                <option value="gemini">Google Gemini</option>
                <option value="rule_engine">Rule-Based Engine Only</option>
              </select>
            </div>
            <div>
              <label className="block font-medium text-slate-700 mb-1">Model Identifier</label>
              <input
                type="text"
                value={form.ai_model}
                onChange={(e) => setForm({ ...form, ai_model: e.target.value })}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
              />
            </div>
          </div>
        </div>

        {/* Business Rules & Escalation Sensitivity */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-indigo-600" />
            <h2 className="text-sm font-semibold text-slate-800">
              Classification & Escalation Rules
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div>
              <label className="block font-medium text-slate-700 mb-1">
                Confidence Threshold ({Math.round(form.confidence_threshold * 100)}%)
              </label>
              <input
                type="range"
                min="0.4"
                max="0.95"
                step="0.01"
                value={form.confidence_threshold}
                onChange={(e) => setForm({ ...form, confidence_threshold: parseFloat(e.target.value) })}
                className="w-full accent-indigo-600"
              />
              <p className="text-[11px] text-slate-400 mt-1">
                Queries below this threshold automatically route to Human Support.
              </p>
            </div>

            <div>
              <label className="block font-medium text-slate-700 mb-1">
                Escalation Sensitivity
              </label>
              <select
                value={form.escalation_sensitivity}
                onChange={(e) => setForm({ ...form, escalation_sensitivity: e.target.value })}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
              >
                <option value="Conservative">Conservative</option>
                <option value="Balanced">Balanced</option>
                <option value="Strict">Strict (Escalate all negative queries)</option>
              </select>
            </div>

            <div>
              <label className="block font-medium text-slate-700 mb-1">
                Default Response Style
              </label>
              <select
                value={form.default_response_style}
                onChange={(e) => setForm({ ...form, default_response_style: e.target.value })}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
              >
                {RESPONSE_STYLES.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex items-center pt-5">
              <label className="inline-flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={form.auto_escalate_negative_high}
                  onChange={(e) =>
                    setForm({ ...form, auto_escalate_negative_high: e.target.checked })
                  }
                  className="rounded border-slate-300 text-indigo-600"
                />
                <span className="text-xs text-slate-700 font-medium">
                  Always escalate Very Negative sentiment
                </span>
              </label>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs pt-2 border-t border-slate-100">
            <div>
              <label className="block font-medium text-slate-700 mb-1">
                Assumed Minutes Saved / Automated Query
              </label>
              <input
                type="number"
                step="0.5"
                min="1"
                max="60"
                value={form.estimated_minutes_saved_per_auto}
                onChange={(e) =>
                  setForm({ ...form, estimated_minutes_saved_per_auto: e.target.value })
                }
                className="w-full border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
              />
            </div>
            <div>
              <label className="block font-medium text-slate-700 mb-1">
                Assumed Agent Hourly Cost (USD)
              </label>
              <input
                type="number"
                step="1"
                min="5"
                max="500"
                value={form.hourly_support_cost_usd}
                onChange={(e) => setForm({ ...form, hourly_support_cost_usd: e.target.value })}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
              />
            </div>
          </div>
        </div>

        {/* User Profile */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4">
          <h2 className="text-sm font-semibold text-slate-800">Manager Profile</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
            <div>
              <label className="block font-medium text-slate-700 mb-1">Full Name</label>
              <input
                type="text"
                value={form.user_name}
                onChange={(e) => setForm({ ...form, user_name: e.target.value })}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
              />
            </div>
            <div>
              <label className="block font-medium text-slate-700 mb-1">Email</label>
              <input
                type="email"
                value={form.user_email}
                onChange={(e) => setForm({ ...form, user_email: e.target.value })}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
              />
            </div>
            <div>
              <label className="block font-medium text-slate-700 mb-1">Role</label>
              <input
                type="text"
                value={form.user_role}
                onChange={(e) => setForm({ ...form, user_role: e.target.value })}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
              />
            </div>
          </div>
        </div>

        <button
          type="submit"
          disabled={saving}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-50 transition shadow-sm"
        >
          <Save className="w-4 h-4" />
          {saving ? "Saving..." : "Save Configuration"}
        </button>
      </form>

      {/* Department Configuration */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4">
        <h2 className="text-sm font-semibold text-slate-800">Department Routing Configuration</h2>
        <form onSubmit={handleAddDepartment} className="flex flex-wrap gap-2 text-xs">
          <input
            type="text"
            value={newDeptName}
            onChange={(e) => setNewDeptName(e.target.value)}
            placeholder="New department name..."
            className="flex-1 min-w-[200px] border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
          />
          <input
            type="number"
            min="1"
            max="720"
            value={newDeptSla}
            onChange={(e) => setNewDeptSla(e.target.value)}
            className="w-24 border border-slate-200 rounded-lg px-3 py-2 bg-slate-50"
            title="SLA Hours"
          />
          <button
            type="submit"
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-slate-900 text-white font-medium hover:bg-slate-800"
          >
            <Plus className="w-3.5 h-3.5" />
            Add Dept
          </button>
        </form>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5 text-xs">
          {form.departments.map((d) => (
            <div key={d.id} className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <div className="font-semibold text-slate-800">{d.name}</div>
              <div className="text-[11px] text-slate-500 mt-0.5">SLA Target: {d.sla_hours}h</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
