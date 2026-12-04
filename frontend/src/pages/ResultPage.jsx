import { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { useStore } from "../store";

const num = (v, digits = 0) =>
  v === null || v === undefined || Number.isNaN(v)
    ? "–"
    : Number(v).toLocaleString(undefined, { minimumFractionDigits: digits, maximumFractionDigits: digits });
const pct = (v) => (v === null || v === undefined ? "–" : `${(v * 100).toFixed(1)}%`);

/* ---------- Small helper to render base64 plots ---------- */
function PlotImage({ title, base64 }) {
  if (!base64) return null;

  return (
    <div className="bg-white border rounded p-3">
      <h3 className="font-semibold mb-2">{title}</h3>
      <img src={`data:image/png;base64,${base64}`} alt={title} className="max-w-full mx-auto" />
    </div>
  );
}

function Card({ label, value, note, tone }) {
  const color = tone === "good" ? "text-green-700" : tone === "bad" ? "text-red-700" : "text-gray-900";
  return (
    <div className="bg-white border rounded p-4">
      <p className="text-sm text-gray-500">{label}</p>
      <p className={`text-2xl font-bold ${color}`}>{value}</p>
      {note && <p className="text-xs text-gray-500 mt-1">{note}</p>}
    </div>
  );
}

/* ---------- Business summary (Markdown from the LLM, or the rule-based summary) ---------- */
function SummaryBlock({ text, source }) {
  if (!text) return null;
  return (
    <div className="mt-8 bg-gray-50 border p-5 rounded">
      <h2 className="text-lg font-semibold mb-1">Business Summary</h2>
      <p className="text-xs text-gray-500 mb-3">
        {source === "llm" ? "Written by GPT-4o-mini from the results above" : "Generated from the results (no LLM key configured)"}
      </p>
      <div className="leading-relaxed [&_h1]:text-lg [&_h2]:text-base [&_h3]:text-base [&_h1]:font-semibold [&_h2]:font-semibold [&_h3]:font-semibold [&_h1]:mt-4 [&_h2]:mt-4 [&_h3]:mt-4 [&_h3]:mb-1 [&_p]:mb-2 [&_ul]:list-disc [&_ul]:pl-6 [&_ul]:mb-2 [&_ol]:list-decimal [&_ol]:pl-6 [&_ol]:mb-2 [&_li]:mb-1 [&_strong]:font-semibold">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{text}</ReactMarkdown>
      </div>
    </div>
  );
}

function MetricsTable({ rows }) {
  return (
    <table className="w-full text-sm bg-white border rounded">
      <thead className="bg-gray-50">
        <tr>
          <th className="text-left p-2 border-b">Metric</th>
          <th className="text-right p-2 border-b">Baseline (linear)</th>
          <th className="text-right p-2 border-b">Gradient Boosting</th>
        </tr>
      </thead>
      <tbody>
        {rows.map(([name, base, model]) => (
          <tr key={name}>
            <td className="p-2 border-b">{name}</td>
            <td className="p-2 border-b text-right">{base}</td>
            <td className="p-2 border-b text-right font-semibold">{model}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function BinaryResults({ r }) {
  const best = r.metrics.model.at_optimal_threshold;
  const m = r.metrics.model;
  const b = r.metrics.baseline;
  return (
    <>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card label="Optimal Threshold" value={r.threshold.toFixed(2)} note={`Flag "${r.positive_class}" at or above this probability`} />
        <Card label="Expected Cost" value={num(r.expected_cost)} note="On the test rows, at the optimal threshold" tone="good" />
        <Card label="Cost at default 0.5" value={num(r.default_cost)} note={r.savings_vs_default > 0 ? `Saves ${num(r.savings_vs_default)}` : "Same as the optimum"} />
        <Card label="ROC-AUC" value={m.roc_auc.toFixed(3)} note={`Baseline ${b.roc_auc.toFixed(3)}`} />
      </div>
      <div className="grid grid-cols-3 gap-4 mt-4">
        <Card label={`"${r.positive_class}" caught`} value={num(best.true_positives)} tone="good" />
        <Card label={`"${r.positive_class}" missed`} value={num(best.false_negatives)} tone={best.false_negatives ? "bad" : undefined} />
        <Card label="False alarms" value={num(best.false_positives)} tone={best.false_positives ? "bad" : undefined} />
      </div>
      <div className="grid md:grid-cols-2 gap-4 mt-6">
        <PlotImage title="Cost Curve" base64={r.cost_curve} />
        <PlotImage title="ROC Curve" base64={r.roc_plot} />
        <PlotImage title="Confusion Matrix" base64={r.confusion_plot} />
        <PlotImage title="Top Drivers" base64={r.feature_plot} />
      </div>
      <h2 className="text-lg font-semibold mt-8 mb-2">Baseline vs main model (threshold 0.5)</h2>
      <MetricsTable
        rows={[
          ["ROC-AUC", b.roc_auc.toFixed(3), m.roc_auc.toFixed(3)],
          ["Accuracy", pct(b.accuracy), pct(m.accuracy)],
          ["F1 score", b.f1.toFixed(3), m.f1.toFixed(3)],
        ]}
      />
    </>
  );
}

function MulticlassResults({ r }) {
  const m = r.metrics.model;
  const b = r.metrics.baseline;
  const classes = Object.values(r.class_mapping);
  return (
    <>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card label="Macro F1" value={m.macro_f1.toFixed(3)} note={`Baseline ${b.macro_f1.toFixed(3)}`} tone="good" />
        <Card label="Accuracy" value={pct(m.accuracy)} note={`Baseline ${pct(b.accuracy)}`} />
        <Card label="Classes" value={classes.length} note={classes.join(", ")} />
        <Card label="Test rows" value={num(r.test_rows)} />
      </div>
      <div className="grid md:grid-cols-2 gap-4 mt-6">
        <PlotImage title="Confusion Matrix" base64={r.confusion_plot} />
        <PlotImage title="Top Drivers" base64={r.feature_plot} />
      </div>
      <h2 className="text-lg font-semibold mt-8 mb-2">Per class (test set)</h2>
      <table className="w-full text-sm bg-white border rounded">
        <thead className="bg-gray-50">
          <tr>
            {["Class", "Actual", "Predicted", "Precision", "Recall", "F1"].map((h) => (
              <th key={h} className={`p-2 border-b ${h === "Class" ? "text-left" : "text-right"}`}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {classes.map((c) => {
            const rep = m.classification_report[c] || {};
            return (
              <tr key={c}>
                <td className="p-2 border-b">{c}</td>
                <td className="p-2 border-b text-right">{num(r.actual_distribution[c] || 0)}</td>
                <td className="p-2 border-b text-right">{num(r.class_distribution[c] || 0)}</td>
                <td className="p-2 border-b text-right">{pct(rep.precision)}</td>
                <td className="p-2 border-b text-right">{pct(rep.recall)}</td>
                <td className="p-2 border-b text-right">{(rep["f1-score"] ?? 0).toFixed(3)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </>
  );
}

function RegressionResults({ r }) {
  const m = r.metrics.model;
  const b = r.metrics.baseline;
  const cols = r.top_ranked?.length ? Object.keys(r.top_ranked[0]) : [];
  return (
    <>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card label="MAE" value={num(m.mae, 2)} note={`Baseline ${num(b.mae, 2)}`} tone="good" />
        <Card label="RMSE" value={num(m.rmse, 2)} note={`Baseline ${num(b.rmse, 2)}`} />
        <Card label="R²" value={m.r2.toFixed(3)} note={`Baseline ${b.r2.toFixed(3)}`} />
        <Card label="Test rows" value={num(r.test_rows)} />
      </div>
      <div className="grid md:grid-cols-2 gap-4 mt-6">
        <PlotImage title="Regression Fit" base64={r.fit_plot} />
        <PlotImage title="Top Drivers" base64={r.feature_plot} />
      </div>
      {cols.length > 0 && (
        <>
          <h2 className="text-lg font-semibold mt-8 mb-2">Risk ranking: highest predicted {r.target} (test rows)</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm bg-white border rounded">
              <thead className="bg-gray-50">
                <tr>{cols.map((c) => <th key={c} className="p-2 border-b text-left whitespace-nowrap">{c}</th>)}</tr>
              </thead>
              <tbody>
                {r.top_ranked.map((row) => (
                  <tr key={row.rank}>
                    {cols.map((c) => (
                      <td key={c} className="p-2 border-b whitespace-nowrap">
                        {typeof row[c] === "number" && !Number.isInteger(row[c]) ? num(row[c], 2) : String(row[c])}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </>
  );
}

export default function ResultPage() {
  const navigate = useNavigate();
  const { results, form } = useStore();

  useEffect(() => {
    if (!results) navigate("/", { replace: true });
  }, [results, navigate]);

  if (!results) return null;
  const r = results;

  return (
    <div className="min-h-screen bg-gray-100">
      <div className="p-8 max-w-6xl mx-auto">
        <div className="flex flex-wrap items-start justify-between gap-4 mb-6">
          <div>
            <h1 className="text-2xl font-bold">Results</h1>
            <p className="text-gray-600">
              {r.problem_type} · target <b>{r.target}</b> · {num(r.rows_used)} rows used ({num(r.train_rows)} train /{" "}
              {num(r.test_rows)} test{r.time_split ? ", most recent rows as test" : ""})
            </p>
            {form.objective && <p className="text-gray-600 mt-1">Objective: {form.objective}</p>}
            {r.dropped_columns?.length > 0 && (
              <p className="text-sm text-gray-500 mt-1">Not used as features: {r.dropped_columns.join(", ")}</p>
            )}
          </div>
          <button onClick={() => navigate("/")} className="bg-black text-white px-5 py-2 rounded">
            Run another analysis
          </button>
        </div>

        {r.problem_type === "binary" && <BinaryResults r={r} />}
        {r.problem_type === "multiclass" && <MulticlassResults r={r} />}
        {r.problem_type === "regression" && <RegressionResults r={r} />}

        {/* ---------- Business summary ---------- */}
        <SummaryBlock text={r.summary} source={r.summary_source} />
      </div>
    </div>
  );
}
