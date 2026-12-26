"""Resume analysis endpoints: pasted text and file upload (PDF/DOCX/TXT)."""

from __future__ import annotations

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.models.schemas import AnalysisResponse, AnalyzeTextRequest
from app.services.parser_service import DocumentParseError, extract_text_from_bytes
from app.services.pipeline_service import run_analysis_pipeline
from app.utils.helpers import sanitize_filename

router = APIRouter(prefix="/api/v1", tags=["Analysis"])


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_text(request: AnalyzeTextRequest) -> AnalysisResponse:
    """Analyze pasted resume text against career roles and optional job description."""
    try:
        result = run_analysis_pipeline(
            resume_text=request.resume_text,
            job_description=request.job_description or "",
            target_role=request.target_role,
            candidate_label=request.candidate_label,
            source_type="text",
            filename=None,
        )
        return AnalysisResponse(**result)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis pipeline failed: {exc}",
        ) from exc


@router.post("/analyze-file", response_model=AnalysisResponse)
async def analyze_file(
    file: UploadFile = File(..., description="Resume file (.pdf, .docx, or .txt)"),
    job_description: str = Form(default=""),
    target_role: str = Form(default=""),
    candidate_label: str = Form(default=""),
) -> AnalysisResponse:
    """Extract text from an uploaded resume document and execute the AI pipeline."""
    safe_name = sanitize_filename(file.filename)
    try:
        raw_bytes = await file.read()
        resume_text, source_type = extract_text_from_bytes(safe_name, raw_bytes)
        result = run_analysis_pipeline(
            resume_text=resume_text,
            job_description=job_description,
            target_role=target_role or None,
            candidate_label=candidate_label or None,
            source_type=source_type,
            filename=safe_name,
        )
        return AnalysisResponse(**result)
    except DocumentParseError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not analyze uploaded file: {exc}",
        ) from exc
