import React, { useEffect, useState } from "react";
import {
  Sparkles,
  Eraser,
  Copy,
  Check,
  RefreshCw,
  ShieldAlert,
  Bot,
  Workflow,
  Users,
  BookOpen,
  Cpu,
} from "lucide-react";
import { api } from "../services/api";
import { PriorityBadge, SentimentBadge, SolutionBadge } from "../components/Badges";
import { RESPONSE_STYLES, SOURCES } from "../utils/formatters";

const QUICK_EXAMPLES = [
  "What are your business hours and weekend support availability?",
  "Where is my order #ORD-88219? It was scheduled to arrive yesterday.",
  "I was charged twice for my monthly subscription on my credit card!",
  "Urgent: Someone hacked my account and made an unauthorized purchase!",
];

export default function QueryAnalyzerPage({ onAnalysisCreated }) {
  const [queryText, setQueryText] = useState("");
  const [customerId, setCustomerId] = useState("");
  const [departmentHint, setDepartmentHint] = useState("");
  const [source, setSource] = useState("Website");
  const [responseStyle, setResponseStyle] = useState("Professional");

  const [analyzing, setAnalyzing] = useState(false);
  const [regenerating, setRegenerating] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [copied, setCopied] = useState(false);

  const [scenarios, setScenarios] = useState([]);
  const [industryFilter, setIndustryFilter] = useState("");
  const [departments, setDepartments] = useState([]);

  useEffect(() => {
    api.getScenarios().then(setScenarios).catch(() => {});
    api
      .getSettings()
      .then((s) => {
        setDepartments(s.departments || []);
        if (s.default_response_style) setResponseStyle(s.default_response_style);
      })
      .catch(() => {});
  }, []);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!queryText.trim()) return;
    setAnalyzing(true);
    setError("");
    try {
      const data = await api.analyzeQuery({
        query_text: queryText.trim(),
        customer_id: customerId.trim() || null,
        department_hint: departmentHint || null,
        source,
        response_style: responseStyle,
      });
      setResult(data);
      if (onAnalysisCreated) onAnalysisCreated();
    } catch (err) {
      setError(err.message);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleRegenerate = async (style) => {
    if (!result) return;
    setResponseStyle(style);
    setRegenerating(true);
    try {
      const updated = await api.regenerateResponse(result.query_id, style);
      setResult(updated);
    } catch (err) {
      setError(err.message);
    } finally {
      setRegenerating(false);
    }
  };

  const handleCopy = async () => {
    if (!result?.customer_response) return;
    await navigator.clipboard.writeText(result.customer_response);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const loadScenario = (sc) => {
    setQueryText(sc.query_text);
    setSource(sc.source || "Website");
    setError("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const industries = [...new Set(scenarios.map((s) => s.industry))];
  const visibleScenarios = industryFilter
    ? scenarios.filter((s) => s.industry === industryFilter)
    : scenarios;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900">Intelligent Query Analyzer</h1>
        <p className="text-sm text-slate-500">
          Classify customer inquiries, evaluate escalation risk, and select the optimal service solution.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Input Form */}
        <form
          onSubmit={handleAnalyze}
          className="lg:col-span-5 bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4 h-fit"
        >
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              Customer Query / Service Activity *
            </label>
            <textarea
              rows={5}
              value={queryText}
              onChange={(e) => setQueryText(e.target.value)}
              placeholder="Paste or type a customer message, complaint, or support request..."
              className="w-full rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500"
              required
            />
          </div>

          {/* Example Query Chips */}
          <div>
            <div className="text-[11px] font-medium text-slate-500 mb-1.5">Quick examples:</div>
            <div className="flex flex-wrap gap-1.5">
              {QUICK_EXAMPLES.map((ex, i) => (
                <button
                  key={i}
                  type="button"
                  onClick={() => setQueryText(ex)}
                  className="text-[11px] px-2.5 py-1 rounded-md bg-slate-100 hover:bg-indigo-50 hover:text-indigo-700 text-slate-600 transition text-left line-clamp-1 max-w-full"
                >
                  {ex}
                </button>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">
                Customer ID (Optional)
              </label>
              <input
                type="text"
                value={customerId}
                onChange={(e) => setCustomerId(e.target.value)}
                placeholder="e.g. CUST-4092"
                className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Query Source</label>
              <select
                value={source}
                onChange={(e) => setSource(e.target.value)}
                className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs bg-slate-50 focus:outline-none"
              >
                {SOURCES.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">
                Service Department (Optional)
              </label>
              <select
                value={departmentHint}
                onChange={(e) => setDepartmentHint(e.target.value)}
                className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs bg-slate-50 focus:outline-none"
              >
                <option value="">Auto-detect</option>
                {departments.map((d) => (
                  <option key={d.id} value={d.name}>
                    {d.name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">
                Response Style
              </label>
              <select
                value={responseStyle}
                onChange={(e) => setResponseStyle(e.target.value)}
                className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs bg-slate-50 focus:outline-none"
              >
                {RESPONSE_STYLES.map((st) => (
                  <option key={st} value={st}>
                    {st}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {error && (
            <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-xs text-red-700">
              {error}
            </div>
          )}

          <div className="flex items-center gap-2 pt-1">
            <button
              type="submit"
              disabled={analyzing || !queryText.trim()}
              className="flex-1 inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-50 transition shadow-sm"
            >
              <Sparkles className="w-4 h-4" />
              {analyzing ? "Analyzing Query..." : "Analyze Query"}
            </button>
            <button
              type="button"
              onClick={() => {
                setQueryText("");
                setCustomerId("");
                setDepartmentHint("");
                setResult(null);
                setError("");
              }}
              className="inline-flex items-center gap-1.5 px-3.5 py-2.5 rounded-lg border border-slate-200 text-slate-600 text-sm font-medium hover:bg-slate-50 transition"
            >
              <Eraser className="w-4 h-4" />
              Clear
            </button>
          </div>
        </form>

        {/* Analysis Output */}
        <div className="lg:col-span-7 space-y-4">
          {!result ? (
            <div className="bg-white rounded-xl border border-dashed border-slate-300 p-10 text-center">
              <Sparkles className="w-8 h-8 text-indigo-400 mx-auto mb-3" />
              <h3 className="text-sm font-semibold text-slate-800">Ready for Analysis</h3>
              <p className="text-xs text-slate-500 mt-1 max-w-md mx-auto">
                Enter a customer query on the left or click any scenario from the Sample Scenario Library
                below to see structured classification, solution recommendation, and response generation.
              </p>
            </div>
          ) : (
            <>
              {/* Classification Summary Card */}
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-100">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs font-semibold px-2 py-1 rounded bg-slate-100 text-slate-700">
                      {result.query_code}
                    </span>
                    <span className="inline-flex items-center gap-1 text-xs px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 font-medium">
                      <Cpu className="w-3.5 h-3.5" />
                      {result.analysis_method}
                    </span>
                  </div>
                  <div className="text-xs text-slate-500">
                    Confidence:{" "}
                    <span className="font-semibold text-slate-800">
                      {Math.round(result.confidence * 100)}%
                    </span>
                  </div>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-100">
                    <div className="text-slate-400">Category</div>
                    <div className="font-semibold text-slate-800 mt-0.5">{result.category}</div>
                  </div>
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-100">
                    <div className="text-slate-400">Detected Intent</div>
                    <div className="font-semibold text-slate-800 mt-0.5">{result.intent}</div>
                  </div>
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-100">
                    <div className="text-slate-400">Complexity</div>
                    <div className="font-semibold text-slate-800 mt-0.5">{result.complexity}</div>
                  </div>
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-100">
                    <div className="text-slate-400">Sentiment</div>
                    <div className="mt-1">
                      <SentimentBadge sentiment={result.sentiment} />
                    </div>
                  </div>
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-100">
                    <div className="text-slate-400">Priority</div>
                    <div className="mt-1">
                      <PriorityBadge priority={result.priority} />
                    </div>
                  </div>
                  <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-100">
                    <div className="text-slate-400">Department</div>
                    <div className="font-semibold text-slate-800 mt-0.5">
                      {result.recommended_department}
                    </div>
                  </div>
                </div>
              </div>

              {/* Solution Recommendation Engine Card */}
              <div
                className={`rounded-xl border p-5 shadow-xs space-y-3 ${
                  result.recommended_solution === "Human Support"
                    ? "bg-violet-50/40 border-violet-200"
                    : result.recommended_solution === "Rule-Based Automation"
                    ? "bg-emerald-50/40 border-emerald-200"
                    : "bg-blue-50/40 border-blue-200"
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    {result.recommended_solution === "AI Chatbot" && (
                      <Bot className="w-5 h-5 text-blue-600" />
                    )}
                    {result.recommended_solution === "Rule-Based Automation" && (
                      <Workflow className="w-5 h-5 text-emerald-600" />
                    )}
                    {result.recommended_solution === "Human Support" && (
                      <Users className="w-5 h-5 text-violet-600" />
                    )}
                    <h3 className="text-sm font-semibold text-slate-900">
                      Recommended Solution
                    </h3>
                  </div>
                  <SolutionBadge solution={result.recommended_solution} />
                </div>

                <p className="text-xs text-slate-700 leading-relaxed">{result.explanation}</p>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs pt-1">
                  <div className="bg-white/80 rounded-lg p-3 border border-slate-200/70">
                    <div className="text-slate-400">Automation Suitability</div>
                    <div className="font-semibold text-slate-800 mt-0.5">
                      {result.automation_suitability}
                    </div>
                  </div>
                  <div className="bg-white/80 rounded-lg p-3 border border-slate-200/70">
                    <div className="text-slate-400">Human Escalation</div>
                    <div className="font-semibold text-slate-800 mt-0.5">
                      {result.escalation_required
                        ? `Required (${result.escalation_case_code || "Created"})`
                        : "Not Required"}
                    </div>
                  </div>
                </div>

                {result.workflow && (
                  <div className="bg-white/80 rounded-lg p-3 border border-slate-200/70 text-xs">
                    <div className="font-semibold text-slate-700">Suggested Workflow / Action</div>
                    <div className="text-slate-600 mt-0.5">{result.workflow}</div>
                    {result.trigger_condition && (
                      <div className="mt-1.5 text-[11px] text-slate-500">
                        <span className="font-medium">Trigger:</span> {result.trigger_condition}
                      </div>
                    )}
                    {result.expected_action && (
                      <div className="text-[11px] text-slate-500">
                        <span className="font-medium">System Action:</span> {result.expected_action}
                      </div>
                    )}
                  </div>
                )}

                {result.escalation_required && result.escalation_reason && (
                  <div className="flex items-start gap-2 bg-red-50 border border-red-200 rounded-lg p-3 text-xs text-red-800">
                    <ShieldAlert className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
                    <div>
                      <span className="font-semibold">Escalation Reason: </span>
                      {result.escalation_reason}
                    </div>
                  </div>
                )}
              </div>

              {/* Response Generator Card */}
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h3 className="text-sm font-semibold text-slate-800">
                    Suggested Customer Response
                  </h3>
                  <div className="flex items-center gap-1.5 flex-wrap">
                    {RESPONSE_STYLES.map((st) => (
                      <button
                        key={st}
                        type="button"
                        disabled={regenerating}
                        onClick={() => handleRegenerate(st)}
                        className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition ${
                          result.response_style === st
                            ? "bg-indigo-600 text-white"
                            : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                        }`}
                      >
                        {st}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="bg-slate-50 border border-slate-200 rounded-lg p-3.5 text-sm text-slate-700 leading-relaxed">
                  {result.customer_response}
                </div>

                <div className="flex items-center justify-between pt-1">
                  <button
                    type="button"
                    disabled={regenerating}
                    onClick={() => handleRegenerate(result.response_style)}
                    className="inline-flex items-center gap-1.5 text-xs font-medium text-indigo-600 hover:text-indigo-700"
                  >
                    <RefreshCw className={`w-3.5 h-3.5 ${regenerating ? "animate-spin" : ""}`} />
                    Regenerate
                  </button>
                  <button
                    type="button"
                    onClick={handleCopy}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 text-white text-xs font-medium hover:bg-slate-800 transition"
                  >
                    {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                    {copied ? "Copied" : "Copy Response"}
                  </button>
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Module 7: Sample Scenario Library */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-indigo-600" />
            <div>
              <h2 className="text-sm font-semibold text-slate-800">
                Sample Scenario Library ({scenarios.length} Scenarios)
              </h2>
              <p className="text-xs text-slate-500">
                Click any real-world scenario to load it into the Query Analyzer for testing.
              </p>
            </div>
          </div>
          <select
            value={industryFilter}
            onChange={(e) => setIndustryFilter(e.target.value)}
            className="text-xs border border-slate-200 rounded-lg px-3 py-1.5 bg-slate-50 text-slate-700"
          >
            <option value="">All Industries</option>
            {industries.map((ind) => (
              <option key={ind} value={ind}>
                {ind}
              </option>
            ))}
          </select>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
          {visibleScenarios.map((sc) => (
            <button
              key={sc.id}
              type="button"
              onClick={() => loadScenario(sc)}
              className="text-left p-3.5 rounded-xl border border-slate-200 hover:border-indigo-300 hover:bg-indigo-50/30 transition group"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-semibold text-slate-800 group-hover:text-indigo-700">
                  {sc.title}
                </span>
                <span className="text-[10px] px-2 py-0.5 rounded-full bg-slate-100 text-slate-600">
                  {sc.industry}
                </span>
              </div>
              <p className="text-xs text-slate-600 mt-1.5 line-clamp-2">"{sc.query_text}"</p>
              <div className="mt-2.5 flex items-center gap-2 flex-wrap">
                <SolutionBadge solution={sc.expected_solution} />
                <PriorityBadge priority={sc.expected_priority} />
              </div>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
