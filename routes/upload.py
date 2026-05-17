# routes/upload.py

import os
import shutil
import uuid
import logging
from typing import Annotated, List, Optional
from fastapi import APIRouter, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import JSONResponse
from pipelines.research_pipeline import run_research_pipeline

logger = logging.getLogger("researchradar.upload")

router = APIRouter(prefix="/research", tags=["research"])

UPLOAD_DIR = "/tmp/researchradar_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


async def process_in_background(
    saved_paths: list[str],
    session_id: str,
    session_dir: str,
    research_question: Optional[str],
    email_to: Optional[str],
):
    logger.info(f"[{session_id}] Background task started — {len(saved_paths)} paper(s) queued")
    try:
        report = await run_research_pipeline(
            file_paths=saved_paths,
            research_question=research_question,
            email_to=email_to,
            session_id=session_id,
        )
        logger.info(f"[{session_id}] Pipeline complete — "
                    f"{len(report.contradictions)} contradiction(s), "
                    f"{len(report.knowledge_gaps)} gap(s) found")
        if email_to:
            logger.info(f"[{session_id}] Report emailed to {email_to}")
    except Exception as e:
        logger.error(f"[{session_id}] Pipeline failed — {e}", exc_info=True)
    finally:
        shutil.rmtree(session_dir, ignore_errors=True)
        logger.info(f"[{session_id}] Temp files cleaned up")


@router.post("/analyze")
async def analyze_papers(
    background_tasks: BackgroundTasks,
    files: Annotated[List[UploadFile], File(description="Upload 3-10 PDF research papers")],
    research_question: Annotated[Optional[str], Form(description="Optional research question")] = None,
    email_to: Annotated[Optional[str], Form(description="Optional email to receive the report")] = None,
):
    if not (3 <= len(files) <= 10):
        return JSONResponse(
            status_code=400,
            content={"error": "Please upload between 3 and 10 PDF papers."},
        )

    session_id = str(uuid.uuid4())[:8]
    session_dir = os.path.join(UPLOAD_DIR, session_id)
    os.makedirs(session_dir, exist_ok=True)

    saved_paths = []
    for file in files:
        dest = os.path.join(session_dir, file.filename)
        with open(dest, "wb") as f:
            shutil.copyfileobj(file.file, f)
        saved_paths.append(dest)
        logger.info(f"[{session_id}] Saved: {file.filename}")

    background_tasks.add_task(
        process_in_background,
        saved_paths=saved_paths,
        session_id=session_id,
        session_dir=session_dir,
        research_question=research_question,
        email_to=email_to,
    )

    logger.info(f"[{session_id}] Accepted {len(saved_paths)} file(s) — processing in background")

    return JSONResponse(
        status_code=202,
        content={
            "message": "Papers accepted. Processing in background.",
            "session_id": session_id,
            "files": [f.filename for f in files],
        },
    )