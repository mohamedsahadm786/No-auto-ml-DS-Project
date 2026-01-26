import { useStore } from "../store";

/* ---------- Small helper to render base64 plots ---------- */
function PlotImage({ title, base64 }) {
  if (!base64) return null;

  return (
    <div className="mt-6">
      <h3 className="font-semibold mb-2">{title}</h3>
      <img
        src={`data:image/png;base64,${base64}`}
        alt={title}
        className="border rounded shadow max-w-full"
      />
    </div>
  );
}

/* ---------- Clean & format summary text ---------- */
function SummaryBlock({ text }) {
  if (!text) return null;

  // Split into readable paragraphs
  const lines = text
    .replace(/\*+/g, "")   // remove **
    .replace(/#+/g, "")    // remove ###
    .split(". ")
    .map((l) => l.trim())
    .filter(Boolean);

  return (
    <div className="mt-6 bg-gray-100 p-4 rounded">
      <h2 className="font-semibold mb-3">Business Summary</h2>
      {lines.map((line, idx) => (
        <p key={idx} className="mb-2">
          {line.endsWith(".") ? line : `${line}.`}
        </p>
      ))}
    </div>
  );
}

export default function ResultPage() {
  const { results, form } = useStore();

  if (!results) return null;

  return (
    <div className="p-10 max-w-5xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">Results</h1>

      {/* ---------- Numeric results ---------- */}
      <div className="space-y-2">
        {results.threshold !== undefined && (
          <p>
            <b>Optimal Threshold:</b> {results.threshold}
          </p>
        )}

        {results.expected_cost !== undefined && (
          <p>
            <b>Expected Cost:</b> {results.expected_cost}
          </p>
        )}

        {results.mae !== undefined && (
          <p>
            <b>MAE:</b> {results.mae}
          </p>
        )}

        {results.rmse !== undefined && (
          <p>
            <b>RMSE:</b> {results.rmse}
          </p>
        )}
      </div>

      {/* ---------- Plots (auto by problem type) ---------- */}
      {form.problemType === "binary" && (
        <>
          <PlotImage title="ROC Curve" base64={results.roc_plot} />
          <PlotImage title="Cost Curve" base64={results.cost_curve} />
        </>
      )}

      {form.problemType === "multiclass" && (
        <PlotImage
          title="Confusion Matrix"
          base64={results.confusion_plot}
        />
      )}

      {form.problemType === "regression" && (
        <PlotImage
          title="Regression Fit"
          base64={results.fit_plot}
        />
      )}

      {/* ---------- Business summary ---------- */}
      <SummaryBlock text={results.summary} />
    </div>
  );
}
