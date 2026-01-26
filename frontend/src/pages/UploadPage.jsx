import { useStore } from "../store";
import { extractColumns } from "../utils/fileParser";
import { useNavigate } from "react-router-dom";

export default function UploadPage() {
  const navigate = useNavigate();
  const { setFile, setColumns, setForm, form, columns } = useStore();

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    setFile(file);
    const cols = await extractColumns(file);
    setColumns(cols);
  };

  const startPipeline = () => {
    navigate("/progress");
  };

  return (
    <div className="min-h-screen bg-gray-100 p-10">
      <div className="max-w-3xl mx-auto bg-white p-6 rounded shadow">
        <h1 className="text-2xl font-bold mb-6">
          Business Risk Analytics Pipeline
        </h1>

        <input
          type="file"
          accept=".csv,.xlsx"
          onChange={handleFileUpload}
          className="mb-4"
        />

        {columns.length > 0 && (
          <>
            {/* Target Column */}
            <label className="block mt-4 font-semibold">Target Column</label>
            <select
              className="w-full border p-2"
              onChange={(e) => setForm({ targetCol: e.target.value })}
            >
              <option value="">Select</option>
              {columns.map((c) => (
                <option key={c}>{c}</option>
              ))}
            </select>

            {/* Problem Type */}
            <label className="block mt-4 font-semibold">Problem Type</label>
            <select
              className="w-full border p-2"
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
              rows={4}
              onChange={(e) => setForm({ objective: e.target.value })}
            />

            {/* Costs (Binary only) */}
            {form.problemType === "binary" && (
              <>
                <label className="block mt-4 font-semibold">
                  Cost of False Negative
                </label>
                <input
                  type="number"
                  className="w-full border p-2"
                  onChange={(e) => setForm({ costFn: e.target.value })}
                />

                <label className="block mt-4 font-semibold">
                  Cost of False Positive
                </label>
                <input
                  type="number"
                  className="w-full border p-2"
                  onChange={(e) => setForm({ costFp: e.target.value })}
                />
              </>
            )}

            {/* Ignore Columns */}
            <label className="block mt-4 font-semibold">
                Ignore Columns <span className="text-gray-400">(Optional)</span>
            </label>

            <div className="border p-3 rounded max-h-40 overflow-y-auto">
                {columns
                    .filter((c) => c !== form.targetCol)
                    .map((col) => (
                        <label key={col} className="flex items-center gap-2 mb-1">
                            <input
                                type="checkbox"
                                checked={form.ignoreCols.includes(col)}
                                onChange={(e) => {
                                    if (e.target.checked) {
                                        setForm({ ignoreCols: [...form.ignoreCols, col] });
                                    } else {
                                    setForm({
                                        ignoreCols: form.ignoreCols.filter((c) => c !== col),
                                    });
                                }
                            }}
                        />
                        <span>{col}</span>
                    </label>
                ))}
            </div>

            {/* Time Column */}
            <label className="block mt-4 font-semibold">
            Time Columns <span className="text-gray-400">(Optional)</span>
            </label>

            <div className="border p-3 rounded max-h-32 overflow-y-auto">
            {columns.map((col) => (
                <label key={col} className="flex items-center gap-2 mb-1">
                <input
                    type="checkbox"
                    checked={form.timeCol.includes(col)}
                    onChange={(e) => {
                    if (e.target.checked) {
                        setForm({ timeCol: [...form.timeCol, col] });
                    } else {
                        setForm({
                        timeCol: form.timeCol.filter((c) => c !== col),
                        });
                    }
                    }}
                />
                <span>{col}</span>
                </label>
            ))}
            </div>


            <button
              onClick={startPipeline}
              className="mt-6 bg-black text-white px-6 py-2 rounded"
            >
              Start Pipeline
            </button>
          </>
        )}
      </div>
    </div>
  );
}
