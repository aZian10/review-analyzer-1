from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import tempfile
import shutil
from collections import Counter
from typing import Optional

from config.logging import logger
from readers import ExcelReader, FolderReader
from services import ReviewAnalyzer, CostCalculator, Exporter
from utils.validation import validate_folder_path

app = FastAPI(
    title="AI Review Analyzer",
    description="Analyze customer reviews with AI and translation.",
    version="1.0.0"
)

STATIC_DIR = Path(__file__).parent / "static"
OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

analyzer = ReviewAnalyzer()


def build_response(all_rows: list, cost_report: dict, output_path: Path) -> dict:
    severity_counter = Counter(row["severity"] for row in all_rows)
    error_type_counter = Counter(row["error_type"] for row in all_rows)
    component_counter = Counter(row["component"] for row in all_rows)

    return {
        "reviews": [
            {
                "source_file": row["source_file"],
                "original_review": row["original_review"],
                "english_review": row["english_review"],
                "error_type": row["error_type"],
                "component": row["component"],
                "severity": row["severity"],
                "summary": row["summary"],
                "original_tokens": row["original_tokens"],
                "english_tokens": row["english_tokens"],
                "token_savings": row["token_savings"],
            }
            for row in all_rows
        ],
        "cost_report": {
            "total_original_tokens": cost_report["total_original_tokens"],
            "total_translated_tokens": cost_report["total_translated_tokens"],
            "saved_tokens": cost_report["saved_tokens"],
            "estimated_cost_without_translation": round(cost_report["estimated_cost_without_translation"], 4),
            "estimated_cost_with_translation": round(cost_report["estimated_cost_with_translation"], 4),
            "total_savings": round(cost_report["total_savings"], 4),
        },
        "summary": {
            "total_reviews": len(all_rows),
            "high_severity": severity_counter.get("High", 0),
            "medium_severity": severity_counter.get("Medium", 0),
            "low_severity": severity_counter.get("Low", 0),
            "error_types": dict(error_type_counter),
            "components": dict(component_counter),
        },
        "output_file": output_path.name,
    }


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    index_path = STATIC_DIR / "index.html"
    return HTMLResponse(content=index_path.read_text(encoding="utf-8"))


@app.post("/analyze-file/")
async def analyze_file(
    file: UploadFile = File(...),
    translate: bool = Form(True)
):
    """
    Upload a single Excel file for analysis.
    Returns JSON with results and saves the Excel report server-side.
    """
    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = Path(tmp.name)

    try:
        reviews = ExcelReader.read_reviews(tmp_path)
        reviews_dict = {file.filename: reviews}

        all_rows = analyzer.process_reviews(reviews_dict, translate=translate)
        cost_report = CostCalculator.calculate_costs(all_rows)
        output_path = Exporter.export_to_excel(all_rows, cost_report)

        return JSONResponse(content=build_response(all_rows, cost_report, output_path))

    except Exception as e:
        logger.error(f"Error processing file: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        tmp_path.unlink(missing_ok=True)


@app.post("/analyze-folder/")
async def analyze_folder(
    folder_path: str = Form(...),
    translate: bool = Form(True)
):
    """
    Analyze all Excel files in a given folder (absolute path).
    Returns JSON with results and saves the Excel report server-side.
    """
    try:
        folder = validate_folder_path(folder_path)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        reviews_dict = FolderReader.read_all_reviews(folder)
        if not reviews_dict:
            raise HTTPException(status_code=400, detail="No reviews found in any Excel files.")

        all_rows = analyzer.process_reviews(reviews_dict, translate=translate)
        cost_report = CostCalculator.calculate_costs(all_rows)
        output_path = Exporter.export_to_excel(all_rows, cost_report)

        return JSONResponse(content=build_response(all_rows, cost_report, output_path))

    except Exception as e:
        logger.error(f"Error processing folder: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download/{filename:path}")
async def download_file(filename: str):
    """
    Download a generated Excel report by filename.
    """
    filepath = OUTPUTS_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="File not found.")
    return FileResponse(filepath, filename=filename)

