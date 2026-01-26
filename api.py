import os
import uuid
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

from app import run_pipeline  # your existing pipeline

app = FastAPI()

# Allow frontend (React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def sanitize_results(results: dict):
    """
    Ensure everything returned is JSON-serializable.
    Plots are already base64 strings.
    """
    safe = {}

    for key, value in results.items():
        if isinstance(value, (int, float, str, bool)) or value is None:
            safe[key] = value
        elif isinstance(value, dict):
            safe[key] = value
        elif isinstance(value, list):
            safe[key] = value
        else:
            # fallback (should rarely happen now)
            safe[key] = str(value)

    return safe


@app.post("/run-pipeline")
async def run_pipeline_api(
    file: UploadFile = File(...),
    target_col: str = Form(...),
    problem_type: str = Form(...),
    objective: str = Form(...),
    cost_fn: float = Form(None),
    cost_fp: float = Form(None),
    ignore_cols: str = Form(None),
    time_col: str = Form(None),
):
    # ---------- Save uploaded CSV ----------
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)

    file_name = f"{uuid.uuid4()}.csv"
    csv_path = os.path.join(upload_dir, file_name)

    with open(csv_path, "wb") as f:
        f.write(await file.read())

    # ---------- Parse optional lists ----------
    ignore_cols_list = ignore_cols.split(",") if ignore_cols else None
    time_col_list = time_col.split(",") if time_col else None

    # ---------- Run pipeline ONCE ----------
    raw_results = run_pipeline(
        csv_path=csv_path,
        target_col=target_col,
        problem_type=problem_type,
        objective=objective,
        cost_fn=cost_fn,
        cost_fp=cost_fp,
        ignore_cols=ignore_cols_list,
        time_col=time_col_list,
    )

    # ---------- Return JSON-safe response ----------
    return sanitize_results(raw_results)
