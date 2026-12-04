import { useState } from "react";
import { useStore } from "../store";
import { extractColumns } from "../utils/fileParser";
import { useNavigate } from "react-router-dom";

const SAMPLES = [
  {
    label: "Fraud sample",
    url: "/samples/synthetic_fraud_dataset.csv",
    name: "synthetic_fraud_dataset.csv",
    form: {
      targetCol: "is_fraud",
      problemType: "binary",
      objective:
        "Minimize the total cost of fraud: block risky transactions while not blocking too many genuine customers.",
      costFn: "100000",
      costFp: "10000",
      positiveClass: "1",
      ignoreCols: ["transaction_id"],
      timeCol: [],
    },
  },
  {
    label: "Credit risk sample",
    url: "/samples/german_credit_data.csv",
    name: "german_credit_data.csv",
    form: {
      targetCol: "Risk",
      problemType: "binary",
      objective:
        "Minimize credit losses: approving a borrower who defaults costs 5 times more than turning away a good one.",
      costFn: "5000",
      costFp: "1000",
      positiveClass: "bad",
      ignoreCols: [],
      timeCol: [],
    },
  },
];

function CheckboxList({ items, selected, onChange }) {
  return (
    <div className="border p-3 rounded max-h-40 overflow-y-auto">
      {items.map((col) => (
        <label key={col} className="flex items-center gap-2 mb-1">
          <input
            type="checkbox"
            checked={selected.includes(col)}
            onChange={(e) =>
              onChange(e.target.checked ? [...selected, col] : selected.filter((c) => c !== col))
            }
          />
          <span>{col}</span>
        </label>
      ))}
    </div>
  );
}

export default function UploadPage() {
  const navigate = useNavigate();
  const { file, setFile, setDataset, setForm, form, columns, valueCounts, rowCount } = useStore();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const loadFile = async (f, presetForm) => {
    setError("");
    setLoading(true);
    try {
      const summary = await extractColumns(f);
      setFile(f);
      setDataset(summary);
      if (presetForm) setForm(presetForm);
    } catch (err) {
      setError(err?.message || String(err));
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = (e) => {
    const f = e.target.files[0];
    if (f) loadFile(f);
  };

  const loadSample = async (sample) => {
    setLoading(true);
    try {
      const res = await fetch(sample.url);
      const blob = await res.blob();
      await loadFile(new File([blob], sample.name, { type: "text/csv" }), sample.form);
    } catch {
      setError("Could not load the sample dataset");
      setLoading(false);
    }
  };

  const targetValues = valueCounts[form.targetCol] || [];
  const isBinary = form.problemType === "binary";
  // Default positive class: 1 for a 0/1 target, otherwise the rarer value
  const defaultPositive =
    targetValues.length === 2
      ? targetValues.some(([v]) => v === "1") && targetValues.some(([v]) => v === "0")
        ? "1"
        : targetValues[targetValues.length - 1][0]
      : "";
  const positiveClass = form.positiveClass || defaultPositive;
  const positiveLabel = positiveClass ? `"${positiveClass}"` : "positive";

  const missing = [];
  if (!form.targetCol) missing.push("target column");
  if (!form.problemType) missing.push("problem type");
  if (!form.objective.trim()) missing.push("objective");
  if (isBinary && (form.costFn === "" || form.costFp === "")) missing.push("both costs");

  const startPipeline = () => {
    if (missing.length) return;
    if (isBinary && !form.positiveClass && positiveClass) setForm({ positiveClass });
    navigate("/progress");
  };

  return (
    <div className="min-h-screen bg-gray-100 p-10">
      <div className="max-w-3xl mx-auto bg-white p-6 rounded shadow">
        <h1 className="text-2xl font-bold mb-1">Business Risk Analytics Pipeline</h1>
        <p className="text-gray-500 mb-6">
          Upload a dataset, say what to predict and what mistakes cost. The platform trains a baseline and a
          gradient-boosting model, picks the cheapest decision rule and explains it.
        </p>

        <input type="file" accept=".csv,.xlsx" onChange={handleFileUpload} className="mb-3" />
        <div className="flex flex-wrap items-center gap-3 mb-2">
          <span className="text-gray-500">Or try a sample:</span>
          {SAMPLES.map((sample) => (
            <button
              key={sample.name}
              type="button"
              onClick={() => loadSample(sample)}
              className="border border-black px-4 py-1.5 rounded hover:bg-gray-50"
            >
              {sample.label}
            </button>
          ))}
        </div>
        {loading && <p className="text-gray-500">Reading file…</p>}
        {file && columns.length > 0 && !loading && (
          <p className="text-sm text-gray-600">
            <b>{file.name}</b>: {rowCount.toLocaleString()} rows, {columns.length} columns
          </p>
        )}
        {error && <p className="mt-2 text-red-600">{error}</p>}

        {columns.length > 0 && (
          <>
            {/* Target Column */}
            <label className="block mt-4 font-semibold">Target Column</label>
            <select
              className="w-full border p-2"
              value={form.targetCol}
              onChange={(e) => setForm({ targetCol: e.target.value, positiveClass: "" })}
            >
              <option value="">Select</option>
              {columns.map((c) => (
                <option key={c}>{c}</option>
              ))}
            </select>
            {form.targetCol && targetValues.length > 0 && (
              <p className="text-sm text-gray-500 mt-1">
                {targetValues.length} distinct value{targetValues.length > 1 ? "s" : ""}:{" "}
                {targetValues.map(([v, n]) => `${v} (${n.toLocaleString()})`).join(", ")}
              </p>
            )}

            {/* Problem Type */}
            <label className="block mt-4 font-semibold">Problem Type</label>
            <select
              className="w-full border p-2"
              value={form.problemType}
              onChange={(e) => setForm({ problemType: e.target.value })}
            >
              <option value="">Select</option>
              <option value="binary">binary</option>
              <option value="multiclass">multiclass</option>
              <option value="regression">regression</option>
            </select>

            {/* Objective */}
            <label className="block mt-4 font-semibold">Objective</label>
            <textarea
              className="w-full border p-2"
              rows={3}
              value={form.objective}
              placeholder="e.g. Minimize fraud losses without blocking too many genuine customers"
              onChange={(e) => setForm({ objective: e.target.value })}
            />

            {/* Costs (Binary only) */}
            {isBinary && (
              <>
                {targetValues.length === 2 && (
                  <>
                    <label className="block mt-4 font-semibold">
                      Positive class <span className="text-gray-400">(the outcome to catch)</span>
                    </label>
                    <select
                      className="w-full border p-2"
                      value={positiveClass}
                      onChange={(e) => setForm({ positiveClass: e.target.value })}
                    >
                      {targetValues.map(([v]) => (
                        <option key={v}>{v}</option>
                      ))}
                    </select>
                  </>
                )}

                <label className="block mt-4 font-semibold">Cost of False Negative</label>
                <p className="text-sm text-gray-500">Cost of missing a {positiveLabel} case</p>
                <input
                  type="number"
                  min="0"
                  className="w-full border p-2"
                  value={form.costFn}
                  onChange={(e) => setForm({ costFn: e.target.value })}
                />

                <label className="block mt-4 font-semibold">Cost of False Positive</label>
                <p className="text-sm text-gray-500">Cost of wrongly flagging a case as {positiveLabel}</p>
                <input
                  type="number"
                  min="0"
                  className="w-full border p-2"
                  value={form.costFp}
                  onChange={(e) => setForm({ costFp: e.target.value })}
                />
              </>
            )}

            {/* Ignore Columns */}
            <label className="block mt-4 font-semibold">
              Ignore Columns <span className="text-gray-400">(Optional)</span>
            </label>
            <CheckboxList
              items={columns.filter((c) => c !== form.targetCol)}
              selected={form.ignoreCols}
              onChange={(ignoreCols) => setForm({ ignoreCols })}
            />

            {/* Time Column */}
            <label className="block mt-4 font-semibold">
              Time Columns <span className="text-gray-400">(Optional: test on the most recent 20% of rows)</span>
            </label>
            <CheckboxList
              items={columns.filter((c) => c !== form.targetCol)}
              selected={form.timeCol}
              onChange={(timeCol) => setForm({ timeCol })}
            />

            <button
              onClick={startPipeline}
              disabled={missing.length > 0}
              className="mt-6 bg-black text-white px-6 py-2 rounded disabled:opacity-40 disabled:cursor-not-allowed"
            >
              Start Pipeline
            </button>
            {missing.length > 0 && (
              <p className="text-sm text-gray-500 mt-2">To start, choose the {missing.join(", ")}.</p>
            )}
          </>
        )}
      </div>
    </div>
  );
}
