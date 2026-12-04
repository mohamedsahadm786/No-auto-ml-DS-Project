import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useStore } from "../store";
import { API_BASE } from "../api";

export default function ProgressPage() {
  const navigate = useNavigate();
  const { file, form, setResults } = useStore();
  const [error, setError] = useState("");
  const [seconds, setSeconds] = useState(0);
  const started = useRef(false);

  useEffect(() => {
    // Page reloaded (the file lives only in memory): start again
    if (!file) {
      navigate("/", { replace: true });
      return;
    }
    if (started.current) return; // React StrictMode runs effects twice in development
    started.current = true;

    const timer = setInterval(() => setSeconds((s) => s + 1), 1000);

    const runPipeline = async () => {
      try {
        const formData = new FormData();

        // File
        formData.append("file", file);

        // Required fields
        formData.append("target_col", form.targetCol);
        formData.append("problem_type", form.problemType);
        formData.append("objective", form.objective);

        // Optional (binary only)
        if (form.problemType === "binary") {
          formData.append("cost_fn", form.costFn);
          formData.append("cost_fp", form.costFp);
          if (form.positiveClass) formData.append("positive_class", form.positiveClass);
        }

        // Optional lists
        if (form.ignoreCols.length > 0) {
          formData.append("ignore_cols", form.ignoreCols.join(","));
        }

        if (form.timeCol.length > 0) {
          formData.append("time_col", form.timeCol.join(","));
        }

        // Call backend API
        const response = await fetch(`${API_BASE}/run-pipeline`, {
          method: "POST",
          body: formData,
        });

        if (!response.ok) {
          let detail = `Server error (${response.status})`;
          try {
            const body = await response.json();
            if (body.detail) detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
          } catch {
            /* not JSON */
          }
          throw new Error(detail);
        }

        const data = await response.json();
        setResults(data);

        navigate("/result");
      } catch (err) {
        console.error(err);
        setError(err?.message || "Pipeline failed");
      } finally {
        clearInterval(timer);
      }
    };

    runPipeline();
    return () => clearInterval(timer);
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  if (error) {
    return (
      <div className="h-screen flex flex-col items-center justify-center p-6">
        <div className="max-w-xl bg-white border border-red-200 rounded shadow p-6">
          <h2 className="font-semibold text-red-700 mb-2">The pipeline couldn't run</h2>
          <p className="mb-4">{error}</p>
          <button onClick={() => navigate("/")} className="bg-black text-white px-5 py-2 rounded">
            Back to the form
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col items-center justify-center">
      <p className="mb-1 font-semibold">Running pipeline...</p>
      <p className="mb-4 text-sm text-gray-500">
        Cleaning data, training two models, optimising the decision and writing the summary ({seconds}s)
      </p>
      <div className="w-64 h-2 bg-gray-300">
        <div className="h-2 bg-green-500 animate-pulse w-full" />
      </div>
    </div>
  );
}
