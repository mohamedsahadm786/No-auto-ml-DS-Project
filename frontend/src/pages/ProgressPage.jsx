import { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useStore } from "../store";

export default function ProgressPage() {
  const navigate = useNavigate();
  const { file, form, setResults } = useStore();

  useEffect(() => {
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
        }

        // Optional lists
        if (form.ignoreCols.length > 0) {
          formData.append("ignore_cols", form.ignoreCols.join(","));
        }

        if (form.timeCol.length > 0) {
          formData.append("time_col", form.timeCol.join(","));
        }

        // Call backend API
        const response = await fetch(
          "http://127.0.0.1:8000/run-pipeline",
          {
            method: "POST",
            body: formData,
          }
        );

        if (!response.ok) {
          throw new Error("Backend error");
        }

        const data = await response.json();
        setResults(data);

        navigate("/result");
      } catch (err) {
        alert("Pipeline failed. Check backend logs.");
        console.error(err);
      }
    };

    runPipeline();
  }, []);

  return (
    <div className="h-screen flex flex-col items-center justify-center">
      <p className="mb-4 font-semibold">Running pipeline...</p>
      <div className="w-64 h-2 bg-gray-300">
        <div className="h-2 bg-green-500 animate-pulse w-full" />
      </div>
    </div>
  );
}
