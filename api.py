import logging
import math
import os
import tempfile
import threading
from pathlib import Path

import numpy as np
from fastapi import APIRouter, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import run_pipeline  # your existing pipeline
from config import MAX_UPLOAD_MB
from llm.client import llm_available

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("api")

app = FastAPI(title="Decision Intelligence Platform")

# Allow the Vite dev server (in production the React app is served from this same server)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# One pipeline at a time: keeps memory predictable on a small server and
# matplotlib (not thread-safe) safe
_pipeline_lock = threading.Lock()


def to_jsonable(value):
    """Recursively turn numpy / pandas values into plain JSON types (NaN/inf -> None)."""
    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [to_jsonable(v) for v in value]
    if isinstance(value, np.ndarray):
        return to_jsonable(value.tolist())
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    return str(value)


def _run_locked(**kwargs):
    with _pipeline_lock:
        return run_pipeline(**kwargs)


api = APIRouter()


@api.get("/health")
def health():
    return {"status": "ok", "llm": llm_available()}


@api.post("/run-pipeline")
async def run_pipeline_api(
    file: UploadFile = File(...),
    target_col: str = Form(...),
    problem_type: str = Form(...),
    objective: str = Form(...),
    cost_fn: float = Form(None),
    cost_fp: float = Form(None),
    ignore_cols: str = Form(None),
    time_col: str = Form(None),
    positive_class: str = Form(None),
):
    name = (file.filename or "upload.csv").lower()
    suffix = ".xlsx" if name.endswith((".xlsx", ".xls")) else ".csv"

    content = await file.read()
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"File is larger than {MAX_UPLOAD_MB} MB")
    if not content:
        raise HTTPException(400, "The uploaded file is empty")

    # ---------- Save the upload to a temporary file (deleted after the run) ----------
    fd, csv_path = tempfile.mkstemp(suffix=suffix, prefix="upload-")
    with os.fdopen(fd, "wb") as f:
        f.write(content)

    # ---------- Parse optional lists ----------
    ignore_cols_list = [c for c in ignore_cols.split(",") if c] if ignore_cols else None
    time_col_list = [c for c in time_col.split(",") if c] if time_col else None

    try:
        raw_results = await run_in_threadpool(
            _run_locked,
            csv_path=csv_path,
            target_col=target_col,
            problem_type=problem_type,
            objective=objective,
            cost_fn=cost_fn,
            cost_fp=cost_fp,
            ignore_cols=ignore_cols_list,
            time_col=time_col_list,
            positive_class=positive_class,
        )
    except ValueError as exc:
        # Problems with the data or the choices: tell the user what to change
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        logger.exception("Pipeline failed")
        raise HTTPException(500, f"Pipeline failed: {type(exc).__name__}: {exc}") from exc
    finally:
        os.unlink(csv_path)

    # ---------- Return JSON-safe response ----------
    return to_jsonable(raw_results)


app.include_router(api, prefix="/api")
# Original path, for clients that call the backend directly
app.add_api_route("/run-pipeline", run_pipeline_api, methods=["POST"], include_in_schema=False)


# ---------- React app (built into frontend/dist) ----------
DIST = Path(__file__).resolve().parent / "frontend" / "dist"
if DIST.is_dir():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        # Real files (favicon, sample data) as-is; every other path is a page of the React app
        candidate = (DIST / path).resolve()
        if path and candidate.is_file() and DIST in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(DIST / "index.html", headers={"Cache-Control": "no-cache"})
